"""
Vedic Rectifier — Time Scanner
==============================
Scans a birth time +/- N minutes and reports Lagna / D9 / D10 changes.

Usage:
  python time_scan.py --date 2000-01-01 --time 02:30 --lat 28.61 --lon 77.21
  python time_scan.py --date 2000-01-01 --time 02:30 --lat 28.61 --lon 77.21 --range 60 --save rectification_scan.md

Note:
  `--time` should be provided in UTC to keep the scanner deterministic.

Requirements:
  pip install ephem
"""

import argparse
import math
import subprocess
import sys

try:
    import ephem
except ImportError:
    print("Missing dependency: ephem. Installing automatically...", file=sys.stderr)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "ephem"])
    import ephem

SIGNS = ["Ar", "Ta", "Ge", "Cn", "Le", "Vi", "Li", "Sc", "Sg", "Cp", "Aq", "Pi"]
SIGNS_CN = ["白羊", "金牛", "双子", "巨蟹", "狮子", "处女", "天秤", "天蝎", "射手", "摩羯", "水瓶", "双鱼"]


def get_ayanamsa(year):
    return 23.86 + (year - 2000) * 0.0139


def calc_sidereal_asc(observer):
    lst = float(observer.sidereal_time())
    lat_r = float(observer.lat)
    obliquity = math.radians(23.4393)
    asc_rad = math.atan2(
        math.cos(lst),
        -(math.sin(lst) * math.cos(obliquity) + math.tan(lat_r) * math.sin(obliquity)),
    )
    asc_tropical = math.degrees(asc_rad) % 360
    year = ephem.Date(observer.date).tuple()[0]
    return (asc_tropical - get_ayanamsa(year)) % 360


def deg_to_sign(deg):
    sign_index = int(deg / 30) % 12
    return SIGNS[sign_index], SIGNS_CN[sign_index], deg % 30


def calc_d9(asc_deg):
    sign = int(asc_deg / 30) % 12
    deg_in_sign = asc_deg % 30
    nav_part = int(deg_in_sign / (30.0 / 9))
    start_signs = [0, 9, 6, 3]
    d9_sign = (start_signs[sign % 4] + nav_part) % 12
    return SIGNS[d9_sign], SIGNS_CN[d9_sign]


def calc_d10(asc_deg):
    sign = int(asc_deg / 30) % 12
    deg_in_sign = asc_deg % 30
    das_part = min(int(deg_in_sign / 3.0), 9)
    start = sign if sign % 2 == 0 else (sign + 9) % 12
    d10_sign = (start + das_part) % 12
    return SIGNS[d10_sign], SIGNS_CN[d10_sign]


def scan(date_str, time_str, lat, lon, range_min=30):
    date_ephem = date_str.replace("-", "/")
    observer = ephem.Observer()
    observer.lat = str(lat)
    observer.lon = str(lon)

    results = []
    prev_sign = None
    prev_d9 = None

    for delta in range(-range_min, range_min + 1):
        observer.date = f"{date_ephem} {time_str}:00"
        observer.date += delta * ephem.minute

        asc_deg = calc_sidereal_asc(observer)
        sign, sign_cn, deg_in_sign = deg_to_sign(asc_deg)
        d9, d9_cn = calc_d9(asc_deg)
        d10, d10_cn = calc_d10(asc_deg)

        markers = []
        if prev_sign and sign != prev_sign:
            markers.append(f"★ LAGNA换座→{sign_cn}")
        if prev_d9 and d9 != prev_d9:
            markers.append(f"◆ D9换座→{d9_cn}")

        results.append(
            {
                "delta": delta,
                "asc_deg": asc_deg,
                "sign": sign,
                "sign_cn": sign_cn,
                "deg_in_sign": deg_in_sign,
                "d9": d9,
                "d9_cn": d9_cn,
                "d10": d10,
                "d10_cn": d10_cn,
                "markers": " ".join(markers),
            }
        )
        prev_sign = sign
        prev_d9 = d9

    return results


def print_results(results, date_str, time_str, lat, lon):
    print("# 时间扫描结果")
    print(f"# 基准: {date_str} {time_str} UTC | 坐标: ({lat}, {lon})")
    print(f"# 范围: {results[0]['delta']:+d} ~ {results[-1]['delta']:+d} 分钟")
    print()
    print(f"{'偏移':>6} | {'Lagna度数':>10} | {'星座':>8} | {'座内度数':>8} | {'D9':>4} | {'D10':>4} | 标记")
    print("-" * 80)
    for row in results:
        marker = f"  {row['markers']}" if row["markers"] else ""
        base = " ← 原始" if row["delta"] == 0 else ""
        print(
            f"{row['delta']:+4d}min | {row['asc_deg']:8.2f}° | {row['sign']:>4}{row['sign_cn']} | "
            f"{row['deg_in_sign']:6.2f}° | {row['d9']:>4} | {row['d10']:>4} |{marker}{base}"
        )


def save_results(results, date_str, time_str, lat, lon, filepath):
    with open(filepath, "w", encoding="utf-8") as handle:
        handle.write("# 时间扫描结果\n\n")
        handle.write(f"> 基准: {date_str} {time_str} UTC\n")
        handle.write(f"> 坐标: ({lat}, {lon})\n\n")
        handle.write("| 偏移 | Lagna度数 | 星座 | D9 | D10 | 标记 |\n")
        handle.write("|------|----------|------|----|-----|------|\n")
        for row in results:
            base = " ← 原始" if row["delta"] == 0 else ""
            handle.write(
                f"| {row['delta']:+4d}min | {row['asc_deg']:.2f}° | {row['sign']} {row['deg_in_sign']:.1f}° | "
                f"{row['d9']} | {row['d10']} | {row['markers']}{base} |\n"
            )
    print(f"\n已保存: {filepath}")


def main():
    parser = argparse.ArgumentParser(description="Vedic Rectifier Time Scanner")
    parser.add_argument("--date", required=True, help="出生日期 YYYY-MM-DD")
    parser.add_argument("--time", required=True, help="预估出生时间 HH:MM (UTC)")
    parser.add_argument("--lat", required=True, type=float, help="出生地纬度")
    parser.add_argument("--lon", required=True, type=float, help="出生地经度")
    parser.add_argument("--range", type=int, default=30, help="扫描范围±分钟")
    parser.add_argument("--save", type=str, help="保存到 Markdown 文件")
    args = parser.parse_args()

    results = scan(args.date, args.time, args.lat, args.lon, args.range)
    print_results(results, args.date, args.time, args.lat, args.lon)
    if args.save:
        save_results(results, args.date, args.time, args.lat, args.lon, args.save)

    print("\n## 关键变化点")
    for row in results:
        if row["markers"]:
            print(f"  {row['delta']:+4d}min: {row['markers']}")


if __name__ == "__main__":
    main()
