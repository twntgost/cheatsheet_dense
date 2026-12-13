# 排版规则：连续流 4 栏、浮动环绕、满版

## 1. 为什么不要硬分栏

把每页写成 4 个固定 `.col` 会出现：

- 各栏内容长短不一，栏底空白合计可达 1 页；
- 题目被硬切到下一栏，读者不知道接哪；
- 为了填满只能加废话。

正确做法：**每页一个 4 栏 multicol，内容按顺序自动灌满**：

```css
@page { size: A4 landscape; margin: 3mm; }
body { column-count: 4; column-gap: 1.8mm; column-fill: auto; }
.page, .col { display: contents; }   /* 让 Markdown 里的逻辑容器不生成盒子 */
h2 { break-after: avoid; break-inside: avoid; }
figure, table, .box { break-inside: avoid; }
.mathblock { break-inside: avoid; clear: both; }
```

注意：

- 内容超过 4 栏会出第 5 页（不会静默裁掉），构建后必须查页数；
- 若必须固定 4 页，用“加内容/删重复”调，而不是缩小到 5.5pt；
- 若只有 3 页内容，接受 3 页全满，别硬凑第 4 页空白。

## 2. 字号与密度

| 元素 | 建议 |
|---|---|
| 正文 | 6.3–7.4pt，行距 1.08–1.14 |
| 题目页 | 6.8–7.6pt |
| 表 | 4.8–5.2pt |
| 图注 | 4.8–5.2pt |
| h2 | 6.8–7.2pt |

先小字号排满，再局部放大；不要全局放大导致第 5 页。

## 3. 表格浮动

```css
table {
  float: right;
  width: auto;
  max-width: 58%;          /* 3 列 62%，4 列 66% */
  margin: .1mm 0 .35mm .8mm;
  font-size: 4.8pt;
  border-collapse: collapse;
}
th, td { border: .25pt solid #808080; padding: .1mm .22mm; }
th { background: none; }   /* 单色，不要彩色表头 */
```

- 表格 max-width 不得小于含 `\dfrac` 单元格的 min-content（约 36–38mm），否则会被裁；
- 表格必须前后有空行；
- 表格后接标题时，标题 `clear:both`。

## 4. 图片浮动/并排

```css
figure { float: right; width: 46%; max-width: 46%; margin: 0 0 .4mm .8mm; }
figure img { max-width: 100%; max-height: 18mm; height: auto; }
.figure-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(0,1fr)); gap: 1mm; clear: both; }
.figure-row > figure { float: none; width: auto; max-width: 100%; margin: 0; }
```

- 单图右浮动，文字绕左；
- 2–3 张图放同一行/同一容器，自动等分；
- 图高 ≤18–20mm，否则会把整栏推到下一栏，留大洞；
- 图片一律矢量 SVG/PNG，构建时内嵌 base64。

## 5. 公式

- 超宽公式拆成两行：`a=b` 换行 `=c`；
- 不要用 `\dfrac` 塞进窄表格；
- `.mathblock{clear:both}`，否则被浮动表/图挤窄后溢出；
- 构建后 220dpi 看公式是否被裁/压字。

## 6. 必背/易错

- 黄底：只标真正必背公式（`#ffe86b`），不要整页黄；
- 红字：易错点/关键结论（`#c0392b`），不要满页红；
- 不要“重点速查表/双面四栏”这类标题，打开直接是内容。

## 7. 打印

A4 横向、100%、双面短边翻页；不要“适合页面”。
