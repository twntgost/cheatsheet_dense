# 输入格式（sheet.json）

UTF-8 JSON。最小结构：

```json
{
  "title": "EE6603 速查表",
  "page": {
    "orientation": "landscape",
    "columns": 3,
    "margins_mm": {"top": 4, "bottom": 4, "left": 4, "right": 4},
    "column_gap_mm": 1.0,
    "separator": true
  },
  "fonts": {
    "western": "Times New Roman",
    "math": "Cambria Math",
    "eastAsia": "SimSun",
    "size": 7.0,
    "line_spacing": 1.03,
    "formula_scale": 1.02
  },
  "blocks": [
    {"t": "h1", "text": "① dB / dBm 与链路预算"},
    {"t": "p",  "text": "dB 为相对量；dBm 以 1 mW 为基准。"},
    {"t": "f",  "text": "@@P(mW)=10^{x[dBm]/10}@ @"},
    {"t": "h2", "text": "例1  自由空间链路预算"},
    {"t": "f",  "text": "题：P_{t}=23dBm、d=1km、f_{c}=2.6GHz。"},
    {"t": "f",  "text": "公式：EIRP=P_{t}-L_{f}+G_{t}；P_{L}=20log_{10}(4πd/λ)"},
    {"t": "f",  "text": "解：EIRP=36dBm；λ=0.1154m；P_{L}=100.74dB；P_{r}=-64.74dBm。"}
  ]
}
```

> 注意：上面 @@P(mW)=...@ @ 是为了在 Markdown 里显示，实际 JSON 里写 `@@P(mW)=10^{x[dBm]/10}@@`（两个 @ 紧邻）。

## block 类型

| t | 作用 | 排版 |
|---|---|---|
| `h1` | 一级节标题 | 黑色粗体 7.8 pt + 下细线，`keep_with_next` |
| `h2` | 小节/题目标题 | 黑色粗体 7.3 pt |
| `f` | 公式行（默认） | Cambria Math 7.14 pt，段距 1 pt |
| `p` | 正文/知识点行 | Times New Roman 7 pt |
| `pagebreak` | 强制分页 | 用于正面/背面切换 |
| `spacer` | 空白占位 | `{"t":"spacer","pt":6}` |

## 行内记号

| 记号 | 效果 | 例子 |
|---|---|---|
| `@@...@@` | 整行淡黄底纹（若整段被 @@ 包住）或行内黄色高亮 | `@@EIRP=P_{t}-L_{f}+G_{t}@@` |
| `==...==` | 红色加粗 | `==dBm+dBm 非法==` |
| `**...**` | 加粗 | `**必须**` |
| `_{...}` | 下标（可嵌套） | `P_{L,max}` |
| `^{...}` | 上标（可嵌套） | `10^{SNR/10}` |

## CLI

```text
python skills/cheatsheet_dense/scripts/build_sheet.py sheet.json --output sheet.docx
  --columns 3            # 1-6，默认 3
  --orientation landscape
  --font 7.0             # 基准字号 pt
  --line 1.03            # 行距倍数
  --margin-mm 4          # 四边页边距 mm
```

输出为可编辑 .docx。公式是真实文本 run（上下标），可直接在 Word 里改。
