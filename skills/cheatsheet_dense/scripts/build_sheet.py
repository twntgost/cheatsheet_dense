#!/usr/bin/env python3
"""Dense bilingual cheatsheet builder: A4 landscape, N columns, math typography.

Input : JSON spec (see references/input-format.md)
Output: .docx (word-processor editable; formulas are real text runs)

Usage:
    python build_sheet.py sheet.json --output out.docx
    python build_sheet.py sheet.json --output out.docx --columns 3 --font 7 --line 1.03
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

WESTERN = "Times New Roman"
MATH = "Cambria Math"
EASTASIA = "SimSun"
BLACK = RGBColor(0x00, 0x00, 0x00)
RED = RGBColor(0xC0, 0x00, 0x00)
BAND = "FFF59D"          # 关键公式整行底纹
HIGHLIGHT = "FFFF00"     # 行内荧光笔（较少用）

DEFAULT = {
    "page": {
        "orientation": "landscape",
        "columns": 3,
        "margins_mm": {"top": 4, "bottom": 4, "left": 4, "right": 4},
        "column_gap_mm": 1.0,
        "separator": True,
    },
    "fonts": {
        "western": WESTERN,
        "math": MATH,
        "eastAsia": EASTASIA,
        "size": 7.0,
        "line_spacing": 1.03,
        "formula_scale": 1.02,
    },
    "blocks": [],
}


# ---------------------------------------------------------------- xml helpers
def set_fonts(run, ascii_font, size=None, bold=None, italic=None, color=None,
              east_asia=EASTASIA):
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    run.font.name = ascii_font
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for key in ("ascii", "hAnsi", "cs"):
        rFonts.set(qn("w:" + key), ascii_font)
    rFonts.set(qn("w:eastAsia"), east_asia)


def vert_align(run, kind):
    run.font.superscript = kind == "superscript"
    run.font.subscript = kind == "subscript"


def tight(par, before=0.0, after=0.0, line=None, align=None, keep_next=False,
          left_cm=None):
    pf = par.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line:
        pf.line_spacing = line
    if align is not None:
        pf.alignment = align
    if keep_next:
        pf.keep_with_next = True
    if left_cm:
        pf.left_indent = Cm(left_cm)


def set_columns(section, num, gap_mm, separator):
    sectPr = section._sectPr
    old = sectPr.find(qn("w:cols"))
    if old is not None:
        sectPr.remove(old)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(int(num)))
    cols.set(qn("w:space"), str(int(round(gap_mm * 56.7))))
    cols.set(qn("w:sep"), "1" if separator else "0")
    cols.set(qn("w:equalWidth"), "1")
    sectPr.append(cols)


def para_shade(par, fill=BAND, min_line_pt=None):
    """整段底纹：覆盖上/下标，模拟荧光笔划过整行公式。"""
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.insert_element_before(
        shd, "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap",
        "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN",
        "w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
        "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
        "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
        "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr",
        "w:pPrChange")
    if min_line_pt:
        sp = pPr.find(qn("w:spacing"))
        if sp is None:
            sp = OxmlElement("w:spacing")
            pPr.append(sp)
        sp.set(qn("w:line"), str(int(round(min_line_pt * 20))))
        sp.set(qn("w:lineRule"), "atLeast")


def hrule(par, color="C0C0C0", sz=4):
    pPr = par._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.insert_element_before(
        pBdr, "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku",
        "w:wordWrap", "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE",
        "w:autoSpaceDN", "w:bidi", "w:adjustRightInd", "w:snapToGrid",
        "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
        "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
        "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle",
        "w:rPr", "w:sectPr", "w:pPrChange")


# ------------------------------------------------------------- inline markup
# **bold**  ==red bold==  @@yellow band@@  _{sub}  ^{sup}  (nesting supported)
def parse_rich(text):
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if text.startswith("**", i):
            j = text.find("**", i + 2)
            if j > 0:
                out.append(("bold", parse_rich(text[i + 2:j])))
                i = j + 2
                continue
        if text.startswith("==", i):
            j = text.find("==", i + 2)
            if j > 0:
                out.append(("red", parse_rich(text[i + 2:j])))
                i = j + 2
                continue
        if text.startswith("@@", i):
            j = text.find("@@", i + 2)
            if j > 0:
                out.append(("hl", parse_rich(text[i + 2:j])))
                i = j + 2
                continue
        if text.startswith("_{", i) or text.startswith("^{", i):
            close = text.find("}", i + 2)
            if close > 0:
                out.append(("sub" if ch == "_" else "sup",
                            parse_rich(text[i + 2:close])))
                i = close + 1
                continue
        j = i + 1
        while j < n and not text.startswith(("**", "==", "@@", "_{", "^{"), j):
            j += 1
        out.append(("text", text[i:j]))
        i = j
    return out


def add_rich(par, text, size, color, bold=False, math=False, hl=False):
    font = MATH if math else WESTERN

    def walk(nodes, is_bold, is_red, is_hl):
        for kind, val in nodes:
            if kind == "text":
                _emit(val, is_bold, is_red, is_hl, math)
            elif kind == "bold":
                walk(val, True, is_red, is_hl)
            elif kind == "red":
                walk(val, is_bold, True, is_hl)
            elif kind == "hl":
                walk(val, is_bold, is_red, True)
            elif kind in ("sub", "sup"):
                _emit_scripts(val, kind, is_bold, is_red, is_hl)

    def _emit(text, is_bold, is_red, is_hl, use_math):
        if not text:
            return
        run = par.add_run(text)
        set_fonts(run, font if use_math else WESTERN, size,
                  bold=is_bold, color=RED if is_red else color)
        if is_hl:
            run.font.highlight_color = 7  # WD_COLOR_INDEX.YELLOW

    def _emit_scripts(nodes, kind, is_bold, is_red, is_hl):
        for sub_kind, sub_val in nodes:
            if sub_kind != "text":
                # 二级嵌套：用 vertAlign 近似（Word 原生上下标可嵌套）
                for k2, v2 in _flatten(nodes):
                    if k2 == "text" and v2:
                        run = par.add_run(v2)
                        set_fonts(run, font, size, bold=is_bold,
                                  color=RED if is_red else color)
                        vert_align(run, "subscript" if kind == "sub"
                                   else "superscript")
                return
        for sub_kind, sub_val in nodes:
            if sub_kind == "text" and sub_val:
                run = par.add_run(sub_val)
                set_fonts(run, font, size, bold=is_bold,
                          color=RED if is_red else color)
                vert_align(run, "subscript" if kind == "sub" else "superscript")

    def _flatten(nodes):
        for k, v in nodes:
            if k == "text":
                yield k, v
            else:
                yield from _flatten(v)

    walk(parse_rich(text), bold, False, hl)


# ------------------------------------------------------------------- builder
def build(spec, out_path, overrides):
    page = dict(DEFAULT["page"]); page.update(spec.get("page", {}))
    fonts = dict(DEFAULT["fonts"]); fonts.update(spec.get("fonts", {}))
    if overrides.get("columns"):
        page["columns"] = overrides["columns"]
    if overrides.get("orientation"):
        page["orientation"] = overrides["orientation"]
    if overrides.get("font"):
        fonts["size"] = overrides["font"]
    if overrides.get("line"):
        fonts["line_spacing"] = overrides["line"]
    if overrides.get("margin_mm") is not None:
        m = overrides["margin_mm"]
        page["margins_mm"] = {"top": m, "bottom": m, "left": m, "right": m}

    base = float(fonts["size"])
    ls = float(fonts["line_spacing"])
    fscale = float(fonts.get("formula_scale", 1.02))

    doc = Document()
    sec = doc.sections[0]
    landscape = page.get("orientation", "landscape") == "landscape"
    if landscape:
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    else:
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    mm = page["margins_mm"]
    sec.left_margin = sec.right_margin = Cm(mm["left"] / 10.0)
    sec.top_margin = sec.bottom_margin = Cm(mm["top"] / 10.0)
    set_columns(sec, page["columns"], page["column_gap_mm"], page["separator"])

    style = doc.styles["Normal"]
    style.font.name = WESTERN
    style.font.size = Pt(base)
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after = Pt(0)

    for blk in spec.get("blocks", []):
        t = blk.get("t", "f")
        text = blk.get("text", "")
        if t == "pagebreak":
            p = doc.add_paragraph()
            p.add_run().add_break(6)  # WD_BREAK.PAGE == 6
            continue
        if t == "spacer":
            p = doc.add_paragraph()
            tight(p, 0, 0, ls)
            r = p.add_run("")
            set_fonts(r, WESTERN, max(float(blk.get("pt", 6)), 1))
            continue

        band = text.startswith("@@") and text.endswith("@@") and len(text) > 4
        if band:
            text = text[2:-2]
        p = doc.add_paragraph()
        if t == "h1":
            tight(p, 5, 2, ls, keep_next=True)
            add_rich(p, text, base + 0.8, BLACK, bold=True)
            hrule(p)
        elif t == "h2":
            tight(p, 3, 1, ls, keep_next=True)
            add_rich(p, text, base + 0.3, BLACK, bold=True)
        elif t == "p":
            tight(p, 1, 1, ls)
            add_rich(p, text, base, BLACK)
            if band:
                para_shade(p, BAND, min_line_pt=base * 1.42)
        else:  # formula line
            left = blk.get("indent_cm", None)
            tight(p, 1, 1, ls * 1.01, left_cm=left)
            add_rich(p, text, base * fscale, BLACK, math=True)
            if band:
                para_shade(p, BAND, min_line_pt=base * fscale * 1.42)

    doc.save(out_path)
    return {"output": str(Path(out_path).resolve()), "columns": page["columns"],
            "orientation": page.get("orientation"), "font": base, "line": ls,
            "blocks": len(spec.get("blocks", []))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input")
    ap.add_argument("--output", required=True)
    ap.add_argument("--columns", type=int)
    ap.add_argument("--orientation", choices=["landscape", "portrait"])
    ap.add_argument("--font", type=float)
    ap.add_argument("--line", type=float)
    ap.add_argument("--margin-mm", type=float, dest="margin_mm")
    args = ap.parse_args()
    spec = json.loads(Path(args.input).read_text(encoding="utf-8"))
    info = build(spec, args.output, vars(args))
    print(json.dumps(info, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
