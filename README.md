# Vedic Astro PyJHora Skill

> 中文说明在前，English follows.

## 中文

`vedic-astro-pyjhora-skill` 是一个面向 Codex / agent 工作流的吠陀占星技能包。它基于 [CNWU16/vedic-astro-skills](https://github.com/CNWU16/vedic-astro-skills) 的 v5 五模块架构，并结合 [PyJHora](https://github.com/naturalstupid/pyjhora) 改装为自动排盘版本。

这个版本的目标是：用户只需要提供出生日期、时间和地点，系统即可通过 PyJHora 生成 `structured_data.md`，再进入 reader 校验、core P1-P12 审计、career/love 专项分析与 rectifier 校时流程。

### 核心特性

- PyJHora 自动排盘：无需手工导出 Jagannatha Hora PDF。
- 五模块架构：`reader / core / career / love / rectifier`。
- 结构化输出：生成可被后续分析模块复用的 `structured_data.md`。
- 16 条校验：SAV/BAV、Rahu-Ketu、D9 映射、Dasha 顺序等。
- 自动依赖安装：脚本发现缺少依赖时会尝试自动安装。
- 时间校准：内置 `time_scan.py`，支持上升与 D9 边界扫描。
- 报告打包：将 Markdown 分析文件自动打包为 HTML。

### 安装

```bash
git clone https://github.com/singkitlee/vedic-astro-pyjhora-skill.git
cd vedic-astro-pyjhora-skill

mkdir -p ~/.codex/skills
cp -a skills/vedic-astro ~/.codex/skills/vedic-astro
```

### 快速使用

```bash
python skills/vedic-astro/scripts/chart_generator.py \
  --date "1990-05-15" \
  --time "14:30" \
  --place "Ningbo, Zhejiang, China" \
  --output ./demo/parts/structured_data.md \
  --style structured \
  --time-accuracy "精确到分钟"
```

```bash
python skills/vedic-astro/scripts/time_scan.py \
  --date 1990-05-15 \
  --time 06:30 \
  --lat 29.8699867 \
  --lon 121.5427313 \
  --range 30 \
  --save ./demo/parts/rectification_scan.md
```

```bash
python skills/vedic-astro/scripts/report_builder.py ./demo --lang cn
```

### 与上游项目的关系

本项目明确关联并感谢两个开源项目：

- [CNWU16/vedic-astro-skills](https://github.com/CNWU16/vedic-astro-skills)：提供 v5 五模块架构、reader/core/career/love/rectifier 工作流思想、报告组织方式与校验体系基础。
- [naturalstupid/pyjhora](https://github.com/naturalstupid/pyjhora)：提供吠陀占星计算能力，本项目的自动排盘脚本以 PyJHora 为核心计算引擎。

本项目不是上述项目的官方版本，也不代表上游维护者背书。

### 给 CNWU16/vedic-astro-skills 的致谢

特别感谢 [CNWU16/vedic-astro-skills](https://github.com/CNWU16/vedic-astro-skills) 项目。它把吠陀占星分析拆成 reader、core、career、love、rectifier 五个清晰模块，并把数据校验、验前事、P1-P12 审计、专项分析和报告打包组织成可执行的 agent 工作流。本项目的结构化思路、模块边界和许多分析流程都受其启发。

在此基础上，本项目主要做了 PyJHora 自动排盘适配，让用户可以从出生信息直接生成结构化盘面，减少手工导出和 OCR 误差。感谢 CNWU16 对这个方向的开源探索，让后续改装有了清楚、扎实的起点。

### 许可证

本项目使用 **GNU Affero General Public License v3.0 or later (AGPL-3.0-or-later)**。

选择 AGPL 的原因是：本项目与 PyJHora 组合使用，而 PyJHora 使用 AGPL；同时 AGPL 能确保代码和网络服务修改保持开放，符合本项目“尽可能开放”的发布目标。

请查看 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。

---

## English

`vedic-astro-pyjhora-skill` is a Vedic astrology skill package for Codex / agent workflows. It is based on the v5 five-module architecture of [CNWU16/vedic-astro-skills](https://github.com/CNWU16/vedic-astro-skills), and adapts it with [PyJHora](https://github.com/naturalstupid/pyjhora) to support automatic chart generation from birth data.

The goal of this project is simple: users can provide birth date, time, and place; the system generates `structured_data.md` through PyJHora, then continues into reader validation, core P1-P12 audit, career/love deep dives, and rectifier-based birth-time calibration.

### Features

- PyJHora-powered chart generation: no manual Jagannatha Hora PDF export required.
- Five-module workflow: `reader / core / career / love / rectifier`.
- Structured output: reusable `structured_data.md` for downstream modules.
- Validation checks: SAV/BAV, Rahu-Ketu axis, D9 mapping, Dasha sequence, and more.
- Automatic dependency installation when script dependencies are missing.
- Birth-time rectification support through `time_scan.py`.
- Markdown-to-HTML report packaging.

### Installation

```bash
git clone https://github.com/singkitlee/vedic-astro-pyjhora-skill.git
cd vedic-astro-pyjhora-skill

mkdir -p ~/.codex/skills
cp -a skills/vedic-astro ~/.codex/skills/vedic-astro
```

### Quick Start

```bash
python skills/vedic-astro/scripts/chart_generator.py \
  --date "1990-05-15" \
  --time "14:30" \
  --place "Ningbo, Zhejiang, China" \
  --output ./demo/parts/structured_data.md \
  --style structured \
  --time-accuracy "exact to the minute"
```

```bash
python skills/vedic-astro/scripts/report_builder.py ./demo --lang en
```

### Relationship to Upstream Projects

This project explicitly acknowledges and builds upon two open-source projects:

- [CNWU16/vedic-astro-skills](https://github.com/CNWU16/vedic-astro-skills): the source of the v5 five-module workflow, validation-first design, P1-P12 audit structure, specialized career/love modules, and report organization ideas.
- [naturalstupid/pyjhora](https://github.com/naturalstupid/pyjhora): the Vedic astrology calculation engine used by this project's automatic chart generation scripts.

This project is not an official release of either upstream project and is not endorsed by their maintainers.

### Acknowledgement to CNWU16/vedic-astro-skills

Special thanks to [CNWU16/vedic-astro-skills](https://github.com/CNWU16/vedic-astro-skills). Its v5 architecture turns Vedic astrology analysis into a clear agent workflow: reader, core, career, love, and rectifier. Its work on validation, pre-reading verification, P1-P12 audit, specialized analysis, and report packaging provides the conceptual foundation for this project.

This repository extends that foundation by integrating PyJHora-based automatic chart generation, so users can start from birth data directly and reduce manual export or OCR errors. CNWU16's open-source work made this adaptation possible.

### License

This project is licensed under the **GNU Affero General Public License v3.0 or later (AGPL-3.0-or-later)**.

AGPL was chosen because this project integrates with PyJHora, which is AGPL-licensed, and because AGPL keeps both source-code modifications and network-service use open to the community.

See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
