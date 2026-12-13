# cheatsheet_dense

把课程资料压成 **A4 横向多栏的高密度速查表 / cheatpaper**。本仓库包含两个互补 skill：

| skill | 适用 | 输出 |
|---|---|---|
| **cheatsheet_dense** | 需要可编辑 Word、或把已有 docx 换版式 | .docx（Times/Cambria/SimSun，真上下标） |
| **cheatsheet_pdf_dense** | 需要高密度 PDF cheatpaper：连续 4 栏、题目+公式+电路图、表格/图片环绕、构建后逐栏验收 | 自包含 HTML → Chrome → PDF |

## cheatsheet_dense（Word 版）

- A4 横向、默认 4 栏、4 mm 边距；
- 记号：`@@...@@` 黄色底纹必背，`==...==` 红字易错；
- `scripts/build_sheet.py`：JSON → docx；
- `scripts/relayout_docx.py`：已有 docx 换版式，保留字体/上下标/颜色。

入口：`skills/cheatsheet_dense/SKILL.md`

## cheatsheet_pdf_dense（PDF 版，新增）

面向“2 张 A4 双面必须用满”的场景，把 EE6427 cheatpaper 的经验固化：

- 全局连续 4 栏（`body{column-count:4}`），不再硬编码 16 个 `.col`；
- 表格右浮动 58–66%、单色、表后空行；
- 图片右浮动/同栏并排、矢量内嵌；
- **内容宪法**：只放知识点/公式/结论/原题+完整解答，不放考试策略、口诀、考点分析；
- **验收脚本**：页数/尺寸/出血、Chrome DOM 栏高、PyMuPDF 预览；
- **多智能体审查**：内容审查 + 排版审查 prompt 与落地清单。

入口：`skills/cheatsheet_pdf_dense/SKILL.md`

## 目录

```text
skills/
├── cheatsheet_dense/          # Word 版
│   ├── SKILL.md
│   ├── references/
│   ├── scripts/
│   └── assets/
└── cheatsheet_pdf_dense/      # PDF 版
    ├── SKILL.md
    ├── references/
    │   ├── authoring.md
    │   ├── layout.md
    │   ├── verification.md
    │   └── multi-agent-audit.md
    ├── scripts/
    │   ├── print_pdf.sh
    │   ├── check_pdf.py
    │   ├── measure_layout.py
    │   └── render_preview.py
    └── assets/
        ├── cheatpaper.css
        ├── template.html
        ├── example.md
        └── figs/example.svg
```

## 安装

把 `skills/cheatsheet_dense` 或 `skills/cheatsheet_pdf_dense` 放进你的 skills 目录，例如：

```text
~/.codex/skills/cheatsheet_pdf_dense/SKILL.md
```

## 许可

MIT
