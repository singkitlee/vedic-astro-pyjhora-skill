# NOTICE / 致谢与上游说明

## 中文

本项目 `vedic-astro-pyjhora-skill` 基于以下开源项目和生态构建：

1. **CNWU16/vedic-astro-skills**
   - URL: https://github.com/CNWU16/vedic-astro-skills
   - 作用：提供 v5 五模块架构、reader/core/career/love/rectifier 工作流、数据校验优先的设计、P1-P12 审计思想、专项分析和报告组织方式。
   - 许可证：请以其仓库中的许可证为准。

2. **PyJHora**
   - URL: https://github.com/naturalstupid/pyjhora
   - 作用：提供吠陀占星计算能力，本项目的 `chart_generator.py` 使用 PyJHora 生成结构化星盘数据。
   - 许可证：AGPL-3.0。

本项目是一个独立改装版本，不是上述项目的官方版本。

## 特别致谢 CNWU16/vedic-astro-skills

感谢 CNWU16/vedic-astro-skills 将复杂的吠陀占星分析拆解成可执行、可审计、可复用的 agent 工作流。它的 v5 架构让 reader、core、career、love、rectifier 各司其职，也让数据校验、验前事、P1-P12 审计、D9 校准和专项分析有了清晰边界。

本项目在此基础上加入 PyJHora 自动排盘能力，希望降低使用门槛，减少手工导出和 OCR 误差。没有 CNWU16/vedic-astro-skills 的开源基础，这个改装版本不会这么快成型。

## English

This project, `vedic-astro-pyjhora-skill`, is built upon the following open-source projects and ecosystem:

1. **CNWU16/vedic-astro-skills**
   - URL: https://github.com/CNWU16/vedic-astro-skills
   - Role: provides the v5 five-module architecture, reader/core/career/love/rectifier workflow, validation-first design, P1-P12 audit concept, specialized analysis flow, and report organization.
   - License: please refer to the upstream repository.

2. **PyJHora**
   - URL: https://github.com/naturalstupid/pyjhora
   - Role: provides Vedic astrology calculation capabilities. This project's `chart_generator.py` uses PyJHora to generate structured chart data.
   - License: AGPL-3.0.

This project is an independent adaptation and is not an official release of either upstream project.

## Special Thanks to CNWU16/vedic-astro-skills

Thank you to CNWU16/vedic-astro-skills for turning complex Vedic astrology analysis into an executable, auditable, and reusable agent workflow. Its v5 architecture gives clear responsibilities to reader, core, career, love, and rectifier modules, and provides a strong foundation for validation, pre-reading verification, P1-P12 audit, D9 calibration, and specialized analysis.

This project extends that foundation with PyJHora-powered automatic chart generation, aiming to reduce manual export work and OCR errors. Without the open-source foundation from CNWU16/vedic-astro-skills, this adaptation would not have come together so naturally.
