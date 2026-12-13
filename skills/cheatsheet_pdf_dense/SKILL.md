---
name: cheatsheet_pdf_dense
description: "把课程/复习资料做成高密度 A4 横版多栏 cheatpaper（HTML/CSS -> Chrome -> PDF）。适用于：需要双面 2 张 A4、题解+公式+电路图混排、连续流排版、表格/图片文字环绕、构建后用 PyMuPDF/Chrome 逐栏验收；也适用于把已有 Markdown 笔记快速变成可打印 PDF。不适用于：需要可编辑 Word 的场合（用 cheatsheet_dense）、单栏问答笔记。"
metadata:
  version: "1.0.0"
  language: "zh-CN / en"
---

# 高密度 PDF CheatPaper（横版多栏、连续流、可验收）

## 什么时候用

| 用户想要 | 做法 |
|---|---|
| 考试可带 2 张 A4 双面、要题目+公式+解答+电路图 | 用本 skill：HTML/CSS 连续 4 栏，Chrome 打印 PDF |
| 已有 Markdown/讲义，要压成 4 页满版 | 用本 skill：先做内容审计，再连续流排版 |
| 需要可编辑 .docx / Word 换版式 | 用同仓库的 `cheatsheet_dense` |
| 单栏问答式复习笔记 | 不要用本 skill |

## 十条硬规则（都是踩过坑换来的）

1. **内容宪法**：只放知识点、公式、必要结论、原题+完整解答、设计流程。不要考试策略、口诀、考点分析、答题技巧。
2. **每题必须完整**：原题数据 + 推导步骤 + 最终答案；有电路就必须有电路图；示意图要标注“示意”，不能冒充原图。
3. **不要一栏一专题**：用全局连续流（`body{column-count:4}`），内容自动续栏；硬编码 4 个 `.col` 会造成大量栏底空白。
4. **用满纸张**：页数固定时，先加有价值内容，再调字号；不要用空白或废话凑页。
5. **表格单色 + 环绕**：右浮动、限宽 58–66%，删彩色表头；表后必须空行，否则 GFM 会把正文吞进表格。
6. **图片要环绕、可并排**：右浮动 40–46%，单图 `max-height:16–20mm`；同栏多图用 grid/flex 并排，别让一张小图独占一条。
7. **公式不能裁**：超宽公式拆行；`.mathblock{clear:both}`；表格限宽不得小于含 `\dfrac` 单元格的 min-content（实测约 36–38mm）。
8. **连续流要控页**：内容超 4 栏会静默出第 5 页；每次构建必须校验页数，并把最后一页填到 ≥90%。
9. **验收比生成重要**：构建后 120dpi 全页看一遍 + 220dpi 局部看公式/表格；再用脚本量栏高、页数、文字边界。
10. **多智能体审查**：至少一个内容审查（对照讲义/题目）+ 一个排版审查（量空白/截断/表格）；审查意见必须逐条落地。

## 工作流（6 步）

### 1. 审计输入
- 列出讲义章节、Tutorial 题号、已有讲义/题集；
- 标记“必考/代表题”和“已有重复”；
- 先查**硬错误**：数值、单位、符号约定、公式适用条件。

### 2. 设计内容流
- 4 页 = 16 栏等价容量；
- P1 基础公式；P2 拓扑/磁件/设计；P3–P4 原题+解答；
- 后段代表题与已有母题用不同标题区分（如 M1–M7 vs T2 Q4/T4 Q2/T5 Q4）。

### 3. 写 Markdown
- 每题模板：`**原题** → **读图** → **解** → 公式 → 答案`；
- 公式用 `$...$`/`$$...$$`；图用 `![alt](figs/x.svg)`；
- 容器：`::: page`、`::: col`（连续流时 `.col{display:contents}`）、`::: must`、`::: trap`。

### 4. 套 CSS
- 默认 A4 横版、3mm 边距、4 栏、正文 6.3–7.4pt、题目页 6.8–7.6pt；
- 先小字号排满，再按可读性微调；不要为了填满放大字号。

### 5. 构建 + 验收
```bash
# 任选一种 HTML 生成方式（Quarto/Pandoc/本仓库 build.js）
bash scripts/print_pdf.sh build/sheet.html out/sheet.pdf
python scripts/check_pdf.py out/sheet.pdf --pages 4 --margin-mm 3
python scripts/render_preview.py out/sheet.pdf --dpi 120
```
检查：页数、A4 横版、文字不出血、图片不被裁、表格不合并、最后一页≥90% 满。

### 6. 多智能体审查
- 内容审查 prompt、排版审查 prompt 见 `references/multi-agent-audit.md`；
- 把审查发现分成“硬错误/重复/缺失/排版”四类，逐条改，再重跑验收。

## 默认排版参数

| 项 | 默认 | 备注 |
|---|---|---|
| 纸张 | A4 横向 297×210mm | `@page{size:A4 landscape;margin:3mm}` |
| 栏数 | 4 | 全局 `body{column-count:4;column-fill:auto}` |
| 栏距 | 1.7–1.8mm | 不要竖线，省空间 |
| 正文字号 | 6.3–7.4pt | 6.5pt 可读性/密度平衡点 |
| 题目页字号 | 6.8–7.6pt | 题面可略大 |
| 表格 | 右浮动 58–66% | 单色、细线、表后空行 |
| 图片 | 右浮动 40–46%，高≤20mm | 同栏可 grid 并排 |
| 必背 | 黄底 `#ffe86b` | 只标真正必背公式 |
| 易错 | 红字 `#c0392b` | 不要满页红 |

## 目录

```text
skills/cheatsheet_pdf_dense/
├── SKILL.md
├── references/
│   ├── authoring.md          # 内容宪法、题目模板、图表要求
│   ├── layout.md             # CSS 连续流/浮动/表格/公式/图片规则
│   ├── verification.md       # 页数/栏高/截断/表格合并验收
│   └── multi-agent-audit.md  # 内容/排版审查 prompt 与落地清单
├── scripts/
│   ├── print_pdf.sh          # Chrome headless 打印
│   ├── check_pdf.py          # PyMuPDF 页数/尺寸/出血/文字边界
│   ├── measure_layout.py     # Chrome DOM 量栏高/overflow
│   └── render_preview.py     # 120/220dpi 预览图
└── assets/
    ├── cheatpaper.css        # 可复制的连续流 4 栏样式
    ├── template.html         # 最小 HTML 骨架
    └── example.md            # 2 页示例（题目+图+表）
```

## 提交前 checklist

- [ ] 页数 = 目标（通常 4），A4 横向
- [ ] 每页最后一栏填充 ≥90%，无整栏空白
- [ ] 无公式被裁/遮挡；无文字出页边
- [ ] 表格无彩色表头、无 GFM 合并假表头
- [ ] 每道电路题都有图；图有 alt/图注
- [ ] 原题数据未被改写；答案与推导一致
- [ ] 没有“考试策略/口诀/考点分析/答题技巧”
- [ ] 打印测试：A4 横向、100%、双面短边翻页
