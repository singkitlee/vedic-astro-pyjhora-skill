# 报告打包规则

使用脚本：
- `scripts/report_builder.py`

默认命令：
```bash
python scripts/report_builder.py [工作目录] --lang cn
```

支持按模块过滤：
```bash
python scripts/report_builder.py [工作目录] --include core
python scripts/report_builder.py [工作目录] --include core,career
python scripts/report_builder.py [工作目录] --include core,love,qa
```

脚本会自动扫描：
- `parts/` 子目录
- p2 / p3 / p4 / p5 的动态分段文件
- `rectification_report.md` / `rectification_scan.md`
- `qa_*.md`
