# cheatsheet_dense

把课程资料压成 **一张双面 A4 的横向多栏速查表**（Word / PDF），并把排版规律固化成可复用的 agent skill。

特点：

- **A4 横向、4 栏、4 mm 边距**，双面正好 2 页；可改 2/4 栏或纵向。
- 字体统一：正文 Times New Roman、公式 Cambria Math、中文 SimSun；**真上标/下标**。
- 记号化标记：`@@...@@` 整行黄色底纹 = 必背公式；`==...==` 红字 = 易错点。
- 内容骨架：分节 → 知识点/公式 → 完整例题（题、公式、解三步）。
- 输出可编辑 .docx，改完再导出 PDF 检查分页。

## 目录

```text
skills/cheatsheet_dense/
├── SKILL.md                  # skill 入口（什么时候用、默认值、检查清单）
├── references/
│   ├── style.md              # 页面/字体/公式/颜色/密度的详细规则
│   └── input-format.md       # sheet.json 的字段与记号
├── scripts/build_sheet.py    # JSON -> docx 生成器（无第三方服务依赖）
└── assets/example.json       # 最小示例
```

## 安装

把整个 `cheatsheet_dense` 文件夹放进你的 skills 目录，例如：

```text
~/.codex/skills/cheatsheet_dense/SKILL.md
```

或在支持 Agent Skills 的工具里指向本仓库的 `skills/cheatsheet_dense`。

## 使用

```bash
pip install python-docx
python skills/cheatsheet_dense/scripts/build_sheet.py skills/cheatsheet_dense/assets/example.json \
    --output example.docx --columns 4
```

再用 Word 打开 `example.docx` 检查分页，导出 PDF：

```bash
soffice --headless --convert-to pdf example.docx
```

## 输入长什么样

```json
{
  "page": {"orientation": "landscape", "columns": 3},
  "fonts": {"size": 7.0, "line_spacing": 1.03},
  "blocks": [
    {"t": "h1", "text": "① dB / dBm 与链路预算"},
    {"t": "f",  "text": "@@EIRP=P_{t}-L_{f}+G_{t}@@"},
    {"t": "f",  "text": "==dBm+dBm 非法==：回 mW 相加。"}
  ]
}
```

字段与记号的完整说明见 [references/input-format.md](skills/cheatsheet_dense/references/input-format.md)。

## 排版规则速览

| 项 | 值 |
|---|---|
| 纸张 | A4 横向 297×210 mm |
| 栏数 | 4（默认），栏距 1 mm，细竖线 |
| 边距 | 4 mm |
| 字号 | 正文 7 pt，公式 7.14 pt，行距 1.03 |
| 强调色 | 黄底 FFF59D（必背公式）、红字 C00000（易错点） |
| 目标 | 双面 2 页，每栏填充 >= 92% |


## 示例输出

- [examples/ee6603_sheet.json](examples/ee6603_sheet.json)：一份真实的 6 章速查表输入（①链路预算 ~ ⑥调制与分集，13 道完整例题）
- [examples/ee6603-demo.pdf](examples/ee6603-demo.pdf)：上述输入生成的成品（A4 横向 4 栏、双面 2 页）

![A4 横向 4 栏成品预览](skills/cheatsheet_dense/assets/preview.png)


```bash
python skills/cheatsheet_dense/scripts/build_sheet.py examples/ee6603_sheet.json \
    --output ee6603.docx --columns 4
```

## 已有 Word 换版式（字体与内容不动）

```bash
python skills/cheatsheet_dense/scripts/relayout_docx.py old.docx \
    --output new.docx --columns 4 --margin-mm 4
```

逐段深拷贝 `w:p`，只替换纸张方向/尺寸/页边距/栏数；字体、字号、颜色、底纹、上下标、缩进全部保留。

## 许可

MIT