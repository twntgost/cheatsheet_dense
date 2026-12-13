---
name: cheatsheet_dense
description: "把课程或复习资料排成 A4 横向多栏的高密度双面速查表（Word）。用于：考试小抄、公式速查表、课件压缩、把已有 Word 笔记重排成横向 4 栏；也用于统一字体（Times New Roman / Cambria Math）与公式排版、黄色底纹标记必背公式、红色字标易错点。"
metadata:
  version: "1.0.0"
  language: "zh-CN / en"
---

# 高密度双面 A4 速查表（横向多栏）

## 什么时候用

| 用户想要 | 做法 |
|---|---|
| 考试可带的一张双面 A4、公式速查、知识点压缩 | 用本 skill：A4 横向 4 栏（可改 2/3 栏），双面 2 页 |
| 把已有 Word/PDF 笔记换版式但保留字体与内容 | 只改页面几何（方向、栏数、页边距），逐段搬运，不动 run 属性 |
| 逐讲问答式复习笔记 | 不要用本 skill（那是另一种单栏问答格式） |

## 30 秒上手

```bash
# 1) 写输入 JSON（见 references/input-format.md）
# 2) 生成 docx
python skills/cheatsheet_dense/scripts/build_sheet.py sheet.json --output sheet.docx
# 3) 转 PDF 检查页数与栏末
#    Word: 文件 -> 导出 PDF；或 soffice --headless --convert-to pdf sheet.docx
```

可选参数：`--columns 2|3|4`、`--orientation landscape|portrait`、`--font 7`、`--line 1.03`、`--margin-mm 4`。

## 默认样式（改之前先读一遍）

| 项 | 默认值 | 说明 |
|---|---|---|
| 纸张 | A4 横向 297×210 mm | 一张纸双面正好 2 页 |
| 栏数 | **4 栏** | 栏宽约 7.1 cm，密度最高；公式折行多时改 3 栏（栏宽约 9.7 cm） |
| 页边距 | **4 mm** | 上下左右一致，栏距 1 mm，带细竖分隔线 |
| 字体 | 正文 **Times New Roman**，公式 **Cambria Math**，中文 SimSun | 公式用数学字体，指数/下标是真上标 |
| 字号 | **7 pt**，公式 7.14 pt（scale 1.02） | 7-7.5 pt 之间按内容微调 |
| 行距 | 1.03 倍，段距 0 | 靠行距而不是段距控制密度 |

## 记号（写在 JSON 的 text 里）

| 记号 | 效果 | 用途 |
|---|---|---|
| `@@...@@` | 整行淡黄色底纹（覆盖上下标） | 必背公式（整行包住） |
| `==...==` | 红色加粗 | 易错点、关键结论 |
| `**...**` | 加粗 | 局部强调 |
| `_{...}` | 真下标 | `P_{t}` 变成 P 下标 t |
| `^{...}` | 真上标 | `10^{SNR/10}` |
| 全角空格 `　` | 续行缩进 | 公式第二行对齐 |

## 内容结构（考试速查表的标准骨架）

1. 按讲/章分节：`h1` = ① dB / dBm 与链路预算，六节以内最佳。
2. 每节先给 3-8 行知识点：定义 + 适用条件 + 公式（带单位）。
3. 公式行用 `f`，一行只放一个公式；超宽时在 `；⇒，：` 处断行，续行用全角空格缩进，**不要在等号后断**。
4. 每节配 1-3 道题：`h2` 写题目标题，随后三行——`题：`（完整已知量+单位+小问）、`公式：`、`解：`（分步、带中间值与单位）。
5. 首次出现的名词附英文，如「路径损耗 path loss」。

## 必须做的检查

- [ ] 页数 = 2（双面一张纸），否则调 `--columns` 或字号
- [ ] 栏末无被切断的公式、无重叠、无遮挡（放大 300% 看黄色底纹边缘）
- [ ] 上下标是真上标/下标，不是 Unicode 伪字符
- [ ] 单位：dBm/dB/dBW 不混用；B 换 Hz；dB 值进 log/Q 前换线性
- [ ] 打印：A4、横向、双面短边翻页、100% 缩放

细节规则见 [references/style.md](references/style.md)，输入格式见 [references/input-format.md](references/input-format.md)。
