#!/usr/bin/env python3
"""
Vedic Chart Generator — PyJHora Integration
===========================================
Generates structured Vedic chart data from birth information.

This is the local PyJHora-enhanced bridge for the vedic-reader workflow:
it outputs a reader-compatible `structured_data.md` by default, while also
supporting a simpler legacy chart view.

Usage:
  python chart_generator.py --date "1990-05-15" --time "14:30" --place "Beijing,CN"
  python chart_generator.py --date "1990-05-15" --time "14:30" --lat 39.9 --lon 116.4 --tz 8
  python chart_generator.py --date "1990-05-15" --time "14:30" --place "Beijing" --output structured_data.md --style structured

Requirements:
  pip install PyJHora==4.4.5 pyswisseph timezonefinder geopy pytz
"""

import argparse
import contextlib
import io
import os
import subprocess
import sys
import warnings
from datetime import datetime


def install_missing_dependencies():
    packages = ["PyJHora==4.4.5", "pyswisseph", "timezonefinder", "geopy", "pytz"]
    print("Missing PyJHora dependency stack. Installing automatically...", file=sys.stderr)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", *packages])


try:
    warnings.filterwarnings("ignore")
    with contextlib.redirect_stdout(io.StringIO()):
        from jhora import const, utils
        from jhora.horoscope.chart import ashtakavarga, charts, house, strength
        from jhora.horoscope.dhasa.graha import vimsottari
        from jhora.panchanga import drik
except ImportError:
    install_missing_dependencies()
    warnings.filterwarnings("ignore")
    with contextlib.redirect_stdout(io.StringIO()):
        from jhora import const, utils
        from jhora.horoscope.chart import ashtakavarga, charts, house, strength
        from jhora.horoscope.dhasa.graha import vimsottari
        from jhora.panchanga import drik

PLANET_NAMES = {
    0: "Sun",
    1: "Moon",
    2: "Mars",
    3: "Mercury",
    4: "Jupiter",
    5: "Venus",
    6: "Saturn",
    7: "Rahu",
    8: "Ketu",
    "L": "Lagna",
}

RASI_NAMES = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]
RASI_NAMES_CN = [
    "白羊", "金牛", "双子", "巨蟹", "狮子", "处女",
    "天秤", "天蝎", "射手", "摩羯", "水瓶", "双鱼",
]
RASI_NAMES_SHORT = ["Ar", "Ta", "Ge", "Cn", "Le", "Vi", "Li", "Sc", "Sg", "Cp", "Aq", "Pi"]
NAKSHATRA_NAMES = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]
KARAKA_NAMES = ["AK", "AmK", "BK", "MK", "PiK", "PK", "GK", "DK"]
COMBUSTION_LIMITS = {
    1: 12.0,
    2: 17.0,
    3: 14.0,
    4: 11.0,
    5: 10.0,
    6: 15.0,
}
BAV_CONSTANTS = {
    "Sun": 48,
    "Moon": 49,
    "Mars": 39,
    "Mercury": 54,
    "Jupiter": 56,
    "Venus": 52,
    "Saturn": 39,
    "Lagna": 49,
}


def format_longitude(sign_index, lon):
    degrees = int(lon)
    minutes = int((lon - degrees) * 60)
    return f"{degrees}°{minutes:02d}'"


def absolute_longitude(sign_index, lon):
    return sign_index * 30 + lon


def min_angle(a, b):
    diff = abs(a - b) % 360
    return min(diff, 360 - diff)


def sign_label(sign_index):
    return f"{RASI_NAMES_SHORT[sign_index]} / {RASI_NAMES_CN[sign_index]}"


def get_house(sign_index, asc_sign):
    return ((sign_index - asc_sign) % 12) + 1


def get_nakshatra(abs_long):
    nak_index = int(abs_long / 13.3333333333)
    pada = int((abs_long % 13.3333333333) / 3.3333333333) + 1
    nak_name = NAKSHATRA_NAMES[nak_index] if 0 <= nak_index < len(NAKSHATRA_NAMES) else "?"
    return nak_name, pada, nak_index


def expected_d9_sign(sign_index, lon):
    navamsa_part = int(lon / (30 / 9))
    if sign_index in [0, 3, 6, 9]:
        start = sign_index
    elif sign_index in [1, 4, 7, 10]:
        start = (sign_index + 8) % 12
    else:
        start = (sign_index + 4) % 12
    return (start + navamsa_part) % 12


def resolve_place(args):
    lat = args.lat
    lon = args.lon
    tz = args.tz
    place_name = args.place or f"Location ({lat}, {lon})"

    if lat is None or lon is None:
        if not args.place:
            raise ValueError("Either --lat/--lon or --place is required")
        from geopy.geocoders import Nominatim

        geolocator = Nominatim(user_agent="vedic_astro")
        location = geolocator.geocode(args.place)
        if not location:
            raise ValueError(f"Could not find location '{args.place}'")
        lat = location.latitude
        lon = location.longitude
        place_name = args.place

    if tz is None:
        if not args.place:
            raise ValueError("--tz is required when --place is not provided")
        from timezonefinder import TimezoneFinder
        import pytz

        tf = TimezoneFinder()
        timezone_name = tf.timezone_at(lat=lat, lng=lon)
        if not timezone_name:
            raise ValueError("Could not detect timezone from place")
        tzinfo = pytz.timezone(timezone_name)
        tz = tzinfo.utcoffset(datetime.now()).total_seconds() / 3600

    return lat, lon, tz, place_name


def collect_chart_data(date_str, time_str, lat, lon, tz, place_name):
    year, month, day = map(int, date_str.split("-"))
    hour, minute = map(int, time_str.split(":"))
    date = drik.Date(year, month, day)
    jd = utils.julian_day_number(date, (hour, minute, 0))
    place = drik.Place(place_name, lat, lon, tz)

    rasi_chart = charts.rasi_chart(jd, place)
    asc_sign = rasi_chart[0][1][0]
    asc_lon = rasi_chart[0][1][1]

    retrograde = drik.planets_in_retrograde(jd, place)

    navamsa_chart = []
    navamsa_available = False
    try:
        navamsa_chart = charts.navamsa_chart(jd, place)
        navamsa_available = True
    except Exception:
        try:
            navamsa_chart = charts.divisional_chart(jd, place, divisional_chart_factor=9)
            navamsa_available = True
        except Exception:
            navamsa_chart = []

    house_planets = [""] * 12
    for item in rasi_chart:
        pid = item[0]
        sign_index = item[1][0]
        if pid == "L" or pid == const._ascendant_symbol:
            token = "L"
        else:
            token = str(pid)
        if house_planets[sign_index]:
            house_planets[sign_index] += "/" + token
        else:
            house_planets[sign_index] = token

    bav = sav = prastara = None
    try:
        bav, sav, prastara = ashtakavarga.get_ashtaka_varga(house_planets)
    except Exception:
        pass

    shadbala_values = None
    try:
        shadbala_result = strength.shad_bala(jd, place)
        shadbala_values = shadbala_result[7] if len(shadbala_result) > 7 else None
    except Exception:
        pass

    chara_karakas = None
    try:
        chara_karakas = house.chara_karakas(rasi_chart)
    except Exception:
        pass

    dasha_data = []
    try:
        dasha_result = vimsottari.get_vimsottari_dhasa_bhukthi(jd, place)
        dasha_data = dasha_result[1] if len(dasha_result) > 1 else []
    except Exception:
        pass

    planets = []
    abs_by_planet = {}
    d9_by_planet = {item[0]: item[1][0] for item in navamsa_chart} if navamsa_available else {}

    for item in rasi_chart:
        pid = item[0]
        sign_index = item[1][0]
        lon_in_sign = item[1][1]
        if pid == "L" or pid == const._ascendant_symbol:
            name = "Lagna"
        elif isinstance(pid, int):
            name = PLANET_NAMES[pid]
        else:
            continue

        abs_long = absolute_longitude(sign_index, lon_in_sign)
        nak_name, pada, _ = get_nakshatra(abs_long)
        record = {
            "id": pid,
            "name": name,
            "sign": sign_index,
            "house": get_house(sign_index, asc_sign),
            "lon": lon_in_sign,
            "abs_long": abs_long,
            "retro": isinstance(pid, int) and pid in retrograde and pid not in [0, 1],
            "nakshatra": nak_name,
            "pada": pada,
        }
        if pid in d9_by_planet:
            record["d9_sign"] = d9_by_planet[pid]
        planets.append(record)
        if isinstance(pid, int):
            abs_by_planet[pid] = abs_long

    return {
        "jd": jd,
        "lat": lat,
        "lon": lon,
        "tz": tz,
        "place_name": place_name,
        "asc_sign": asc_sign,
        "asc_lon": asc_lon,
        "rasi_chart": rasi_chart,
        "navamsa_chart": navamsa_chart,
        "navamsa_available": navamsa_available,
        "retrograde": retrograde,
        "bav": bav,
        "sav": sav,
        "prastara": prastara,
        "shadbala_values": shadbala_values,
        "chara_karakas": chara_karakas,
        "dasha_data": dasha_data,
        "planets": planets,
        "abs_by_planet": abs_by_planet,
    }


def compute_validations(chart):
    planets = chart["planets"]
    abs_by_planet = chart["abs_by_planet"]
    sav = chart["sav"]
    bav = chart["bav"]
    dasha_data = chart["dasha_data"]
    navamsa_available = chart["navamsa_available"]

    validations = []

    if sav:
        validations.append(("R1 SAV总分", sum(sav) == 337, f"{sum(sav)}/337"))

    if bav:
        row_notes = []
        row_ok = True
        bav_labels = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Lagna"]
        for index, name in enumerate(bav_labels):
            if index >= len(bav):
                continue
            total = sum(bav[index])
            expected = BAV_CONSTANTS[name]
            row_notes.append(f"{name}={total}/{expected}")
            if total != expected:
                row_ok = False
        validations.append(("R2 BAV行常量", row_ok, "; ".join(row_notes)))

        if sav:
            column_sums = [sum(bav[row][col] for row in range(7)) for col in range(12)]
            validations.append(("R3 BAV列->SAV", column_sums == sav, str(column_sums)))

    planetary = [p for p in planets if isinstance(p["id"], int)]
    validations.append(("R4 行星完整性", len(planetary) == 9, f"{len(planetary)}/9"))

    seen = {}
    duplicate_degrees = []
    for p in planetary:
        key = round(p["abs_long"], 4)
        if key in seen:
            duplicate_degrees.append((seen[key], p["name"]))
        else:
            seen[key] = p["name"]
    validations.append(("R5 度数唯一性", not duplicate_degrees, str(duplicate_degrees or "OK")))

    if 7 in abs_by_planet and 8 in abs_by_planet:
        rahu_ketu = min_angle(abs_by_planet[7], abs_by_planet[8])
        validations.append(("R6 Rahu-Ketu 对冲", abs(rahu_ketu - 180) <= 1, f"{rahu_ketu:.2f}°"))

    invalid_retro = [PLANET_NAMES[p] for p in chart["retrograde"] if p in [0, 1]]
    validations.append(("R7 逆行合法性", not invalid_retro, ", ".join(invalid_retro) if invalid_retro else "OK"))

    combustion = []
    if 0 in abs_by_planet:
        sun_abs = abs_by_planet[0]
        for pid, limit in COMBUSTION_LIMITS.items():
            if pid not in abs_by_planet:
                continue
            distance = min_angle(abs_by_planet[pid], sun_abs)
            if distance < limit:
                combustion.append(f"{PLANET_NAMES[pid]}距日{distance:.2f}°")
    validations.append(("R8 燃烧检测", True, ", ".join(combustion) if combustion else "无"))

    war_pairs = []
    check_ids = [2, 3, 4, 5, 6]
    for i, left in enumerate(check_ids):
        for right in check_ids[i + 1:]:
            if left in abs_by_planet and right in abs_by_planet:
                distance = min_angle(abs_by_planet[left], abs_by_planet[right])
                if distance < 1:
                    war_pairs.append(f"{PLANET_NAMES[left]}-{PLANET_NAMES[right]} {distance:.2f}°")
    validations.append(("R9 行星战争", True, ", ".join(war_pairs) if war_pairs else "无"))

    validations.append(("R10 Ayanamsa", True, "Lahiri (PyJHora default)"))

    asc_sign = chart["asc_sign"]
    asc_lon = chart["asc_lon"]
    sandhi = asc_lon <= 1 or asc_lon >= 29
    gandanta = (asc_sign == 3 and asc_lon >= 29) or (asc_sign == 4 and asc_lon <= 1) or (asc_sign == 7 and asc_lon >= 29) or (asc_sign == 8 and asc_lon <= 1) or (asc_sign == 11 and asc_lon >= 29) or (asc_sign == 0 and asc_lon <= 1)
    lagna_note = []
    if sandhi:
        lagna_note.append("Sandhi")
    if gandanta:
        lagna_note.append("Gandanta")
    validations.append(("R11 Lagna边界", True, ", ".join(lagna_note) if lagna_note else "无"))

    if 0 in abs_by_planet and 1 in abs_by_planet:
        moon_phase = (abs_by_planet[1] - abs_by_planet[0]) % 360
        phase_text = "盈月" if moon_phase <= 180 else "亏月"
        validations.append(("R12 盈月/亏月", True, f"{phase_text} {moon_phase:.2f}°"))

    nak_ok = all(1 <= p["pada"] <= 4 and p["nakshatra"] != "?" for p in planetary)
    validations.append(("R13 Nakshatra/Pada", nak_ok, "9/9 legal" if nak_ok else "存在异常"))

    if chart["chara_karakas"]:
        validations.append(("R14 Chara Karaka", True, "已生成"))

    if dasha_data:
        unique_md = []
        for entry in dasha_data:
            md_lord = entry[0]
            if not unique_md or unique_md[-1] != md_lord:
                unique_md.append(md_lord)
        expected_cycle = [0, 1, 2, 7, 4, 6, 3, 8, 5]
        try:
            start_index = expected_cycle.index(unique_md[0])
            expected = [expected_cycle[(start_index + i) % len(expected_cycle)] for i in range(len(unique_md))]
            validations.append(("R15 Dasha顺序", unique_md == expected, " -> ".join(PLANET_NAMES[i] for i in unique_md[:6])))
        except ValueError:
            validations.append(("R15 Dasha顺序", False, "invalid start"))

    if navamsa_available:
        ok = True
        for p in planetary:
            if "d9_sign" not in p:
                continue
            if expected_d9_sign(p["sign"], p["lon"]) != p["d9_sign"]:
                ok = False
                break
        validations.append(("R16 D9公式交叉", ok, "PASS" if ok else "FAIL"))

    return validations


def render_structured(chart, date_str, time_str, time_accuracy):
    validations = compute_validations(chart)
    planets = chart["planets"]
    shadbala_values = chart["shadbala_values"]
    dasha_data = chart["dasha_data"]
    sav = chart["sav"]
    bav = chart["bav"]
    navamsa_available = chart["navamsa_available"]

    lines = []
    lines.append("# Structured Vedic Chart Data")
    lines.append("")
    lines.append("## Source")
    lines.append("- Mode: PyJHora auto-generated")
    lines.append("- Compatibility: vedic-reader / vedic-core / vedic-career / vedic-love")
    lines.append("- Ayanamsha: Lahiri")
    lines.append("")
    lines.append("## Birth Data")
    lines.append(f"- Date: {date_str}")
    lines.append(f"- Time: {time_str}")
    lines.append(f"- Place: {chart['place_name']}")
    lines.append(f"- Coordinates: {chart['lat']:.6f}, {chart['lon']:.6f}")
    lines.append(f"- Timezone: UTC{chart['tz']:+g}")
    lines.append(f"- Julian Day: {chart['jd']:.6f}")
    lines.append("")
    lines.append("## Time Accuracy")
    lines.append(f"- Source precision: {time_accuracy}")
    lines.append("- Recommended workflow: still run pre-validation reading before high-confidence life conclusions")
    if "approx" in time_accuracy.lower() or "around" in time_accuracy.lower() or "左右" in time_accuracy:
        lines.append("- High-sensitive divisional warning: birth time is approximate; downgrade D9/D10/D4/D5 confidence until rectification.")
    else:
        lines.append("- High-sensitive divisional warning: if the user later says the time is approximate, downgrade D9/D10/D4/D5 confidence")
    lines.append("")
    lines.append("## D1 Positions")
    lines.append("| Body | Sign | House | Degree | Retro | Nakshatra | Pada |")
    lines.append("|------|------|-------|--------|-------|------------|------|")
    for p in planets:
        lines.append(
            f"| {p['name']} | {sign_label(p['sign'])} | {p['house']} | {format_longitude(p['sign'], p['lon'])} | "
            f"{'R' if p['retro'] else '-'} | {p['nakshatra']} | {p['pada']} |"
        )
    lines.append("")

    if chart["chara_karakas"]:
        lines.append("## Chara Karakas")
        lines.append("| Karaka | Planet |")
        lines.append("|--------|--------|")
        for index, pid in enumerate(chart["chara_karakas"]):
            if index < len(KARAKA_NAMES):
                lines.append(f"| {KARAKA_NAMES[index]} | {PLANET_NAMES.get(pid, pid)} |")
        lines.append("")

    if shadbala_values:
        lines.append("## Shadbala")
        lines.append("| Planet | Value | Status |")
        lines.append("|--------|-------|--------|")
        for index, pid in enumerate([0, 1, 2, 3, 4, 5, 6]):
            if index < len(shadbala_values):
                value = shadbala_values[index]
                lines.append(f"| {PLANET_NAMES[pid]} | {value:.2f} | {'Strong' if value >= 1.0 else 'Weak'} |")
        lines.append("")

    if sav:
        lines.append("## SAV")
        lines.append("| H1 | H2 | H3 | H4 | H5 | H6 | H7 | H8 | H9 | H10 | H11 | H12 | Total |")
        lines.append("|----|----|----|----|----|----|----|----|----|-----|-----|-----|-------|")
        lines.append(f"| {' | '.join(str(v) for v in sav)} | {sum(sav)} |")
        lines.append("")

    if bav:
        lines.append("## BAV")
        lines.append("| Planet | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | Total |")
        lines.append("|--------|---|---|---|---|---|---|---|---|---|----|----|----|-------|")
        bav_labels = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Lagna"]
        for index, row in enumerate(bav[:8]):
            lines.append(f"| {bav_labels[index]} | {' | '.join(str(v) for v in row)} | {sum(row)} |")
        lines.append("")

    if navamsa_available:
        d9_lagna = chart["navamsa_chart"][0][1][0]
        lines.append("## D9")
        lines.append(f"- D9 Lagna: {sign_label(d9_lagna)}")
        lines.append("| Planet | D1 Sign | D9 Sign | D9 House | Vargottama |")
        lines.append("|--------|---------|---------|----------|------------|")
        for p in planets:
            if "d9_sign" not in p:
                continue
            d9_house = get_house(p["d9_sign"], d9_lagna)
            lines.append(
                f"| {p['name']} | {RASI_NAMES_SHORT[p['sign']]} | {RASI_NAMES_SHORT[p['d9_sign']]} | {d9_house} | "
                f"{'Yes' if p['sign'] == p['d9_sign'] else ''} |"
            )
        lines.append("")

    if dasha_data:
        lines.append("## Vimsottari Dasha")
        lines.append("| Mahadasha | Antardasha | Start Date |")
        lines.append("|-----------|------------|------------|")
        for entry in dasha_data[:36]:
            lines.append(f"| {PLANET_NAMES.get(entry[0], entry[0])} | {PLANET_NAMES.get(entry[1], entry[1])} | {entry[2]} |")
        lines.append("")

    lines.append("## Validation Report")
    lines.append("| Rule | Result | Note |")
    lines.append("|------|--------|------|")
    for name, ok, note in validations:
        lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | {note} |")
    lines.append("")

    lines.append("## Pre-analysis Signals")
    lines.append("- Moon phase, combustion, war, Lagna boundary and D9 consistency have been pre-computed for downstream interpretation.")
    lines.append("- Reader verdict should still be completed with user-side pre-validation questions before high-confidence life reading.")
    lines.append("")
    lines.append("## Pre-validation Reading")
    lines.append("- Pending user interaction. Ask for: gender, relationship status, career status, birth time confidence.")
    lines.append("- Then generate 3-5 time validation prompts based on Dasha transitions and high-signal houses.")
    lines.append("")
    lines.append("## Reader Verdict")
    lines.append("- Status: AUTO-GENERATED BASE DATA READY")
    if "approx" in time_accuracy.lower() or "around" in time_accuracy.lower() or "左右" in time_accuracy:
        lines.append("- Recommendation: run vedic-rectifier before full core/love/career conclusions because the Lagna or divisional charts may be sensitive.")
    else:
        lines.append("- Recommendation: proceed to vedic-reader phase 2/3 or vedic-core if the birth time is confirmed precise.")
    lines.append("")
    lines.append("---")
    lines.append("*Generated by PyJHora bridge for vedic-astro v5-local*")
    return "\n".join(lines)


def render_legacy(chart, date_str, time_str):
    lines = []
    lines.append("# Vedic Chart Data (PyJHora Generated)")
    lines.append("")
    lines.append("## Basic Information")
    lines.append(f"- Date of Birth: {date_str}")
    lines.append(f"- Time of Birth: {time_str}")
    lines.append(f"- Place: {chart['place_name']}")
    lines.append(f"- Coordinates: {chart['lat']:.6f}, {chart['lon']:.6f}")
    lines.append(f"- Timezone: UTC{chart['tz']:+g}")
    lines.append("")
    lines.append("## Ascendant")
    lines.append(f"- Sign: {sign_label(chart['asc_sign'])}")
    lines.append(f"- Degree: {format_longitude(chart['asc_sign'], chart['asc_lon'])}")
    lines.append("")
    lines.append("## Planetary Positions")
    lines.append("| Planet | Sign | House | Degree | Retrograde | Nakshatra | Pada |")
    lines.append("|--------|------|-------|--------|------------|-----------|------|")
    for p in chart["planets"]:
        lines.append(
            f"| {p['name']} | {RASI_NAMES_SHORT[p['sign']]} | {p['house']}H | {format_longitude(p['sign'], p['lon'])} | "
            f"{'R' if p['retro'] else '-'} | {p['nakshatra']} | {p['pada']} |"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate Vedic chart data using PyJHora")
    parser.add_argument("--date", required=True, help="Date of birth (YYYY-MM-DD)")
    parser.add_argument("--time", required=True, help="Time of birth (HH:MM)")
    parser.add_argument("--lat", type=float, help="Latitude")
    parser.add_argument("--lon", type=float, help="Longitude")
    parser.add_argument("--tz", type=float, help="Timezone offset from UTC")
    parser.add_argument("--place", help="Place name for geocoding")
    parser.add_argument("--output", help="Output file path (default: stdout)")
    parser.add_argument("--style", default="structured", choices=["structured", "legacy"], help="Output format")
    parser.add_argument("--time-accuracy", default="exact input by user (assumed)", help="Birth time confidence note")
    args = parser.parse_args()

    try:
        lat, lon, tz, place_name = resolve_place(args)
        chart = collect_chart_data(args.date, args.time, lat, lon, tz, place_name)
        result = render_structured(chart, args.date, args.time, args.time_accuracy) if args.style == "structured" else render_legacy(chart, args.date, args.time)

        if args.output:
            os.makedirs(os.path.dirname(args.output), exist_ok=True) if os.path.dirname(args.output) else None
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(result)
            print(f"Chart data written to: {args.output}")
        else:
            print(result)
    except Exception as exc:
        print(f"Error generating chart: {exc}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
