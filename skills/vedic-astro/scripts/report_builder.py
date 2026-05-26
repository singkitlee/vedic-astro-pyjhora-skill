"""
Vedic Report Builder — Universal MD → HTML Pipeline
=====================================================
Supports ALL Vedic skill outputs: Core, Career, Love, Q&A

Usage:
  python report_builder.py <folder> [--name "Name"] [--lagna "Cancer"] [--lang cn]

The script auto-detects which MD files exist and builds accordingly.
It checks both the folder itself and a 'parts/' subfolder.

Supported file patterns:
  Core:    p2a_planets.md, p2b_planets.md, p2c_planets.md,
           p3_divisional.md, p4_houses.md, p5a_life.md, p5b_life.md,
           appendix.md
  Career:  career_part1.md, career_part2.md, career_part3.md
           OR 02_career.md, career_phase*.md, career.md
  Love:    love_part1.md, love_part2.md
           OR 03_love.md, love.md
  Q&A:     qa_*.md (any file starting with qa_)

Requirements:  pip install markdown
"""

import argparse
import glob
import os
import re
import subprocess
import sys

try:
    import markdown
except ImportError:
    print("Missing dependency: markdown. Installing automatically...", file=sys.stderr)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "markdown"])
    import markdown

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;500;600;700&family=Crimson+Pro:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Inter:wght@300;400;500;600&display=swap');

:root {
  --parchment: #f8f4ec; --parchment-deep: #f0eadb;
  --brown: #5a4636; --brown-light: #7a6652; --brown-muted: #9c8b7a;
  --gold: #b59540; --gold-soft: #d4c07a; --gold-line: #c9a94e;
  --text: #3d352c; --text-light: #5a4e42; --text-muted: #8a7d70;
  --border: #ddd3c2; --border-light: #e8e0d2;
  --table-head-bg: #ede6d8; --table-stripe: #f4efe5;
}
@page { size: A4; margin: 22mm 20mm 24mm 20mm; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Hiragino Sans GB", "Noto Sans SC", sans-serif;
  font-size: 14px; line-height: 1.85; color: var(--text);
  background: #e8e0d0;
  max-width: 780px; margin: 0 auto; padding: 48px 56px;
  background: var(--parchment);
  box-shadow: 0 1px 30px rgba(74,55,40,0.1);
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
@media print {
  body { background: var(--parchment); box-shadow: none; padding: 0; max-width: none; font-size: 10.5pt; }
  .no-print { display: none; }
  .section-header, thead th { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  table { font-size: 8pt !important; }
}

.cover {
  page-break-after: always; min-height: 100vh;
  display: flex; flex-direction: column; justify-content: center; align-items: center;
  position: relative; padding: 80px 20px 60px; text-align: center;
}
.cover-top {
  color: var(--gold); font-family: 'Inter', sans-serif;
  font-size: 10px; font-weight: 600;
  letter-spacing: 4px; text-transform: uppercase; margin-bottom: 40px;
}
.cover h1 {
  font-family: "Noto Serif SC", "Songti SC", serif;
  font-size: 52px; font-weight: 700;
  color: var(--brown); line-height: 1.3; margin-bottom: 6px;
  border-bottom: none; padding-bottom: 0;
}
.cover .cover-accent {
  font-family: "Noto Serif SC", serif;
  font-size: 28px; font-weight: 400; color: var(--gold);
  letter-spacing: 6px; margin-bottom: 12px;
}
.cover .cover-ornament {
  width: 60px; height: 1px; background: var(--gold-line); margin: 28px auto;
}
.cover .subtitle {
  font-size: 14px; color: var(--text-muted); font-weight: 400;
  letter-spacing: 1px; margin-bottom: 0;
}
.cover-meta {
  margin-top: auto; width: 100%; text-align: left;
  border-top: 1px solid var(--border-light); padding-top: 24px;
}
.cover-meta-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 6px 40px;
  font-size: 12px; color: var(--text-muted);
}
.cover-meta-grid div { display: flex; gap: 8px; align-items: baseline; padding: 4px 0; }
.cover-meta-grid dt { font-weight: 500; color: var(--brown-muted); font-size: 11px; min-width: 55px; flex-shrink: 0; }
.cover-meta-grid dd { margin: 0; color: var(--text-light); }

.toc { page-break-after: always; padding: 40px 0; }
.toc h2 {
  font-family: "Noto Serif SC", serif; font-size: 22px; color: var(--brown);
  margin-bottom: 24px; padding-bottom: 10px; border-bottom: 1px solid var(--border);
  font-weight: 600;
}
.toc-list { list-style: none; }
.toc-list li {
  padding: 8px 0; border-bottom: 1px dashed var(--border-light);
  display: flex; justify-content: space-between; align-items: center;
  font-size: 14px;
}
.toc-list li.toc-part {
  background: var(--parchment-deep); color: var(--brown); padding: 10px 16px;
  margin: 4px -16px; border-radius: 3px; border: none;
  font-weight: 600; font-size: 14px;
}

.section { page-break-before: always; }
.section:first-of-type { page-break-before: auto; }
.section-header {
  border-left: 3px solid var(--gold-line);
  color: var(--brown); padding: 12px 22px; margin: 0 0 28px;
}
.section-header .section-number {
  color: var(--gold); font-family: 'Inter', sans-serif;
  font-size: 10px; font-weight: 600; letter-spacing: 3px; text-transform: uppercase;
}
.section-header h2 {
  font-family: "Noto Serif SC", serif; font-size: 21px; font-weight: 700;
  margin-top: 2px; border: none; color: var(--brown) !important; padding-bottom: 0;
}

h1 {
  font-family: "Noto Serif SC", "Crimson Pro", serif; font-size: 22px; color: var(--brown);
  margin: 32px 0 14px; font-weight: 600;
}
h2 {
  font-family: "Noto Serif SC", "Crimson Pro", serif; font-size: 18px; color: var(--brown);
  margin: 28px 0 12px; font-weight: 600;
}
h3 {
  font-size: 15px; font-weight: 600; color: var(--brown);
  margin: 22px 0 8px; padding-left: 10px;
  border-left: 2px solid var(--gold-line);
}
h4 { font-size: 14px; font-weight: 600; color: var(--brown-light); margin: 16px 0 6px; }
p { margin: 0 0 12px; text-align: justify; }

table {
  width: 100%; border-collapse: collapse; margin: 10px 0 20px;
  font-size: 12px; line-height: 1.5;
}
thead th {
  background: var(--table-head-bg); color: var(--brown);
  padding: 7px 10px; text-align: left;
  font-weight: 600; font-size: 11px;
  border-bottom: 1.5px solid var(--gold-line);
}
tbody td { padding: 6px 10px; border-bottom: 1px solid var(--border-light); vertical-align: top; }
tbody tr:nth-child(even) { background: var(--table-stripe); }

blockquote {
  border-left: 2px solid var(--gold-line);
  background: var(--parchment-deep);
  padding: 10px 16px; margin: 14px 0; border-radius: 0 3px 3px 0;
  color: var(--text-light); font-size: 13px;
}

ul, ol { margin: 6px 0 14px 22px; }
li { margin-bottom: 3px; }
strong { color: var(--brown); }
code {
  background: var(--parchment-deep); padding: 1px 4px; border-radius: 2px;
  font-size: 12px; color: var(--brown-light); font-family: 'Inter', monospace;
}
pre {
  background: #3d352c; color: #ede6d8; padding: 14px 18px; border-radius: 4px;
  margin: 14px 0; font-size: 11px; line-height: 1.6; overflow-x: auto; white-space: pre-wrap;
}
pre code { background: transparent; color: inherit; padding: 0; }
hr { border: none; border-top: 1px dashed var(--border-light); margin: 24px 0; }
.footer-note {
  margin-top: 30px; padding-top: 14px; border-top: 1px solid var(--border-light);
  font-size: 10px; color: var(--text-muted); text-align: center;
}
"""

SECTION_REGISTRY = [
    (10, "core", "Part I: Core Audit", "第一部分：核心审计",
     ["01_core.md", "p1_data.md", "p1_basics.md", "core.md", "structured_data.md"]),
    (15, "planets_a", "Part II-A: Planets (Sun/Moon/Mars)", "第二部分A：行星审计 (日/月/火)",
     ["p2a_planets.md"]),
    (17, "planets_b", "Part II-B: Planets (Me/Ju/Ve)", "第二部分B：行星审计 (水/木/金)",
     ["p2b_planets.md"]),
    (19, "planets_c", "Part II-C: Planets (Sa/Ra/Ke)", "第二部分C：行星审计 (土/罗/计)",
     ["p2c_planets.md"]),
    (19, "planets_d", "Part II-D: Planets (Summary)", "第二部分D：行星审计 (总结)",
     ["p2d_planets.md"]),
    (20, "planets", "Part II: Planetary Audit (P1-P12)", "第二部分：行星审计 (P1-P12)",
     ["02_planets.md", "p2_planets.md", "planets.md"]),
    (28, "d9", "Part III-A: D9 Navamsha Analysis", "第三部分A：D9盘分析",
     ["p3a_d9.md"]),
    (30, "divisional", "Part III-B: Divisional Cross-Analysis", "第三部分B：分盘交叉分析",
     ["p3b_divisional.md", "p3_divisional.md", "03_d9.md", "p3_d9.md", "d9.md"]),
    (38, "houses_a", "Part IV-A: House Diagnostics (1-6)", "第四部分A：宫位诊断 (1-6宫)",
     ["p4a_houses.md"]),
    (40, "houses", "Part IV-B: House Diagnostics (7-12)", "第四部分B：宫位诊断 (7-12宫)",
     ["p4b_houses.md", "04_houses.md", "p4_houses.md", "houses.md"]),
    (50, "life", "Part V: Life Architecture", "第五部分：人生架构总结",
     ["05_life.md", "p5a_life.md", "p5_life.md", "life.md"]),
    (55, "life2", "Part V (cont.): Life Architecture", "第五部分（续）：人生架构总结",
     ["05b_life.md", "p5b_life.md", "life2.md"]),
    (57, "appendix", "Technical Appendix", "技术附录", ["appendix.md"]),
    (60, "career1", "Part VI: Career — Portrait & Narrative", "第六部分：事业 — 画像与叙事",
     ["career_part1.md", "career_phase1_2.md"]),
    (65, "career2", "Part VI (cont.): Career — Strategy", "第六部分（续）：事业 — 战略决策",
     ["career_part2.md", "career_phase3.md"]),
    (68, "career3", "Part VI (cont.): Career — Risk & Advice", "第六部分（续）：事业 — 风险与箴言",
     ["career_part3.md", "career_phase4.md"]),
    (70, "career", "Part VI: Career Architecture", "第六部分：事业架构",
     ["02_career.md", "06_career.md", "career.md"]),
    (80, "love1", "Part VII: Love — System & Timeline", "第七部分：感情 — 体质报告与时间轴",
     ["love_part1.md"]),
    (85, "love2", "Part VII (cont.): Love — Advice & Risk", "第七部分（续）：感情 — 建议与风险",
     ["love_part2.md"]),
    (90, "love", "Part VII: Love & Marriage", "第七部分：感情与婚姻",
     ["03_love.md", "07_love.md", "love.md"]),
    (95, "rectifier", "Part VIII: Birth Time Rectification", "第八部分：出生时间校准",
     ["rectification_report.md", "rectification_scan.md"]),
    (100, "qa", "Appendix: Q&A", "附录：追问答疑", []),
]


def find_files(folder):
    found = {}
    matched_files = set()

    for priority, key, en_title, cn_title, patterns in SECTION_REGISTRY:
        if not patterns:
            continue
        for pat in patterns:
            path = os.path.join(folder, pat)
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as handle:
                    found[key] = (priority, en_title, cn_title, handle.read())
                matched_files.add(pat)
                print(f"  + {pat} -> {key}")
                break

    prefix_map = {
        "p2": (20, "planets", "Part II: Planetary Audit", "第二部分：行星审计"),
        "p3": (30, "divisional", "Part III: Divisional Analysis", "第三部分：分盘分析"),
        "p4": (40, "houses", "Part IV: House Diagnostics", "第四部分：宫位诊断"),
        "p5": (50, "life", "Part V: Life Architecture", "第五部分：人生架构总结"),
    }
    prefix_files = {}

    for path in sorted(glob.glob(os.path.join(folder, "p*_*.md"))):
        name = os.path.basename(path)
        if name in matched_files:
            continue
        match = re.match(r"(p\d)", name)
        if match and match.group(1) in prefix_map:
            prefix_files.setdefault(match.group(1), [])
            with open(path, "r", encoding="utf-8") as handle:
                prefix_files[match.group(1)].append((name, handle.read()))

    for prefix, files in prefix_files.items():
        priority, base_key, en_title, cn_title = prefix_map[prefix]
        if len(files) == 1:
            name, content = files[0]
            suffix = re.match(r"p\d(\w?)_", name)
            key = f"{base_key}_{suffix.group(1)}" if suffix and suffix.group(1) else base_key
            if key not in found:
                label = f" ({suffix.group(1).upper()})" if suffix and suffix.group(1) else ""
                found[key] = (priority, en_title + label, cn_title + label, content)
                print(f"  + {name} -> {key} (dynamic)")
        else:
            for index, (name, content) in enumerate(files):
                suffix = re.match(r"p\d(\w?)_", name)
                sub = suffix.group(1).upper() if suffix and suffix.group(1) else chr(65 + index)
                key = f"{base_key}_{sub.lower()}"
                if key not in found:
                    found[key] = (priority + index, f"{en_title} ({sub})", f"{cn_title} ({sub})", content)
                    print(f"  + {name} -> {key} (dynamic)")

    qa_files = sorted(glob.glob(os.path.join(folder, "qa_*.md")))
    if qa_files:
        blocks = []
        for path in qa_files:
            with open(path, "r", encoding="utf-8") as handle:
                blocks.append(f"<!-- {os.path.basename(path)} -->\n{handle.read()}")
            print(f"  + {os.path.basename(path)} -> qa")
        found["qa"] = (100, "Appendix: Q&A", "附录：追问答疑", "\n\n---\n\n".join(blocks))

    return found


def detect_package(found, lang="cn"):
    has_core = any(key in found for key in ["core", "planets", "planets_a", "d9", "houses", "houses_a", "life"])
    has_career = any(key in found for key in ["career", "career1", "career2", "career3"])
    has_love = any(key in found for key in ["love", "love1", "love2"])
    has_rectifier = "rectifier" in found
    has_qa = "qa" in found

    parts = []
    if has_core:
        parts.append("Core" if lang == "en" else "核心")
    if has_career:
        parts.append("Career" if lang == "en" else "事业")
    if has_love:
        parts.append("Love" if lang == "en" else "感情")
    if has_rectifier:
        parts.append("Rectifier" if lang == "en" else "校时")
    if has_qa:
        parts.append("Q&A" if lang == "en" else "答疑")

    if lang == "cn":
        return " + ".join(parts), " + ".join(parts) + " 完整报告"
    return " + ".join(parts), " + ".join(parts) + " Complete Reading"


def build_cover(name, lagna, gender, status, package, desc, lang="cn"):
    top = "DATA-DRIVEN VEDIC ASTROLOGY" if lang == "en" else "数据驱动吠陀占星"
    title = "吠陀占星" if lang == "cn" else "Vedic Astrology"
    accent = "完 整 解 读" if lang == "cn" else "Complete Reading"
    labels = {
        "cn": ["客户", "上升", "信息", "套餐", "体系", "软件", "大运", "量化"],
        "en": ["Client", "Lagna", "Profile", "Package", "System", "Software", "Dasha", "Metrics"],
    }[lang]
    return f"""
<div class="cover">
  <div class="cover-top">{top}</div>
  <h1>{title}</h1>
  <div class="cover-accent">{accent}</div>
  <div class="cover-ornament"></div>
  <div class="subtitle">{desc}</div>
  <div class="cover-meta"><div class="cover-meta-grid">
    <div><dt>{labels[0]}</dt><dd>{name}</dd></div>
    <div><dt>{labels[1]}</dt><dd>{lagna}</dd></div>
    <div><dt>{labels[2]}</dt><dd>{gender} | {status}</dd></div>
    <div><dt>{labels[3]}</dt><dd>{package}</dd></div>
    <div><dt>{labels[4]}</dt><dd>Parashari Jyotish | KN Rao School</dd></div>
    <div><dt>{labels[5]}</dt><dd>PyJHora / JHora Compatible | Lahiri</dd></div>
    <div><dt>{labels[6]}</dt><dd>Vimsottari (Mahadasha + Antardasha)</dd></div>
    <div><dt>{labels[7]}</dt><dd>Shadbala, SAV/BAV, D9 Navamsha</dd></div>
  </div></div>
</div>"""


def build_toc(sections, lang="cn"):
    title = "目录" if lang == "cn" else "Table of Contents"
    items = []
    for _, _, en_title, cn_title, _ in sections:
        items.append(f'<li class="toc-part">{cn_title if lang == "cn" else en_title}</li>')
    return f'<div class="toc"><h2>{title}</h2><ul class="toc-list">{"".join(items)}</ul></div>'


def build_section(number, title, md_text):
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code"])
    return f"""
<div class="section">
  <div class="section-header">
    <div class="section-number">Section {number}</div>
    <h2>{title}</h2>
  </div>
  {body}
</div>"""


def main():
    parser = argparse.ArgumentParser(description="Vedic Astrology Report Builder — MD → HTML")
    parser.add_argument("folder", help="Folder with MD files (checks 'parts/' subfolder too)")
    parser.add_argument("--name", default="Client", help="Client name")
    parser.add_argument("--lagna", default="—", help="Ascendant")
    parser.add_argument("--gender", default="—", help="Gender")
    parser.add_argument("--status", default="—", help="Current status")
    parser.add_argument("--lang", default="cn", choices=["cn", "en"], help="Language")
    parser.add_argument("--output", default=None, help="Output HTML path")
    parser.add_argument("--include", default=None, help="Comma-separated sections: core,career,love,qa")
    args = parser.parse_args()

    folder = args.folder.rstrip("/\\")
    if not os.path.isdir(folder):
        print(f"Error: {folder} is not a directory")
        sys.exit(1)

    parts_dir = os.path.join(folder, "parts")
    search_dir = parts_dir if os.path.isdir(parts_dir) else folder
    print(f"  Scanning: {search_dir}\n")

    found = find_files(search_dir)
    if not found:
        print(f"\nError: No MD files found in {search_dir}")
        sys.exit(1)

    if args.include:
        include_set = set(part.strip() for part in args.include.lower().split(","))
        group_map = {
            "core": {"core", "planets", "planets_a", "planets_b", "planets_c", "planets_d", "d9", "divisional", "houses", "houses_a", "life", "life2", "appendix"},
            "career": {"career", "career1", "career2", "career3"},
            "love": {"love", "love1", "love2"},
            "rectifier": {"rectifier"},
            "qa": {"qa"},
        }
        allowed = set()
        for group in include_set:
            allowed |= group_map.get(group, set())
        if allowed:
            found = {key: value for key, value in found.items() if key in allowed}

    package, desc = detect_package(found, args.lang)
    print(f"\n  Package: {package} | Language: {args.lang}")

    ordered = []
    section_no = 1
    for _, key, en_title, cn_title, _ in SECTION_REGISTRY:
        if key in found:
            _, _, _, content = found[key]
            ordered.append((f"{section_no:02d}", key, en_title, cn_title, content))
            section_no += 1

    cover = build_cover(args.name, args.lagna, args.gender, args.status, package, desc, args.lang)
    toc = build_toc(ordered, args.lang)

    sections = []
    for number, _, en_title, cn_title, content in ordered:
        sections.append(build_section(number, cn_title if args.lang == "cn" else en_title, content))

    footer = """<div class="footer-note">
  本报告基于传统吠陀占星方法（Parashari Jyotish | KN Rao School）。<br>
  每项结论均有量化行星指标支撑。仅供自我反思与战略思考参考。<br>
  &copy; Data-Driven Vedic Astrology</div>""" if args.lang == "cn" else """<div class="footer-note">
  Generated using traditional Vedic astrological methods (Parashari Jyotish | KN Rao School).<br>
  Every claim backed by quantified planetary metrics. For self-reflection purposes only.<br>
  &copy; Data-Driven Vedic Astrology</div>"""

    html_lang = "zh-CN" if args.lang == "cn" else "en"
    html = f"""<!DOCTYPE html>
<html lang="{html_lang}"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Vedic Astrology Reading — {args.name}</title>
<style>{CSS}</style></head>
<body>{cover}{toc}{"".join(sections)}{footer}</body></html>"""

    output_path = args.output or os.path.join(folder, "report.html")
    with open(output_path, "w", encoding="utf-8") as handle:
        handle.write(html)

    size_kb = os.path.getsize(output_path) / 1024
    print(f"\n  [OK] Output: {output_path} ({size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
