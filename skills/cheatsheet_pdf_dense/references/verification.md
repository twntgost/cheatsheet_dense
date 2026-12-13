# 验收：页数、栏高、截断、表格合并

## 1. 构建后先看页数/尺寸

```bash
python scripts/check_pdf.py out/sheet.pdf --pages 4 --margin-mm 3
```

输出应含：

- `pages: 4`（不是 3/5）
- `size_mm: 297.0 x 209.9`
- 文字 bbox 在页边距内（不出血）
- 图片数量 >0

## 2. 量栏高/溢出（连续流时）

`measure_layout.py` 会把量测 JS 注入 HTML，用 Chrome `--dump-dom` 输出每栏 `scrollHeight/clientHeight`：

```bash
python scripts/measure_layout.py build/sheet.html --width 1123 --height 794
```

- `scrollHeight > clientHeight`：内容被裁，必须删/拆；
- 连续流没有 `.col` 时，改量 `document.body.scrollHeight` 与页高；
- 最后一页栏底应 ≥90%，否则加有价值内容。

## 3. 渲染整页检查

```bash
python scripts/render_preview.py out/sheet.pdf --dpi 120
python scripts/render_preview.py out/sheet.pdf --dpi 220 --pages 4 --clip right
```

逐页看：

- 栏底大块空白？→ 加内容或改连续流；
- 表格把正文压成 1–2 字宽？→ 降表格 max-width/改 4 列；
- 图单独占一条、右侧空 40mm？→ 改 float / 并排；
- 公式被裁、图字太小？→ 拆公式/换小图。

## 4. 表格合并检查

源文件里每个表后必须有空行。构建后搜 HTML：

```bash
grep -o '<table' build/sheet.html | wc -l
```

若表数比源文件多，常见是“表后直接接段落”被 GFM 合并，回源加空行。

## 5. 硬错误复核

- 数值/单位/符号约定；
- 公式适用条件（CCM/小纹波/理想）；
- 同一公式是否出现 2 次以上；
- 题面数据是否被改；
- 答案是否与推导一致。

## 6. 打印测试

A4 横向、100%、双面短边；黑白打印一次，确认灰线/黄底不糊。
