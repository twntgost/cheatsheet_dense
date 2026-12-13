#!/usr/bin/env python3
"""Re-flow an existing .docx into the dense A4 layout without touching fonts or text.

Every paragraph is deep-copied (w:p) so run fonts, sizes, bold, colors, shading,
sub/superscripts, indents and spacing stay exactly as in the source. Only the
section geometry (orientation, page size, margins, columns) is replaced.

Usage:
    python relayout_docx.py input.docx --output out.docx --columns 3 --margin-mm 4
"""
from __future__ import annotations

import argparse
import copy
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm


def relayout(src_path: str, out_path: str, columns: int, margin_mm: float,
             orientation: str) -> dict:
    src = Document(src_path)
    doc = Document()
    body = doc.element.body
    for p in list(body.findall(qn("w:p"))):
        body.remove(p)
    copied = 0
    for p in src.element.body.findall(qn("w:p")):
        body.append(copy.deepcopy(p))
        copied += 1
    # keep tables as well, if any
    for tbl in src.element.body.findall(qn("w:tbl")):
        body.append(copy.deepcopy(tbl))

    sec = doc.sections[0]
    if orientation == "landscape":
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    else:
        sec.orientation = WD_ORIENT.PORTRAIT
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(margin_mm / 10.0)
    sec.top_margin = sec.bottom_margin = Cm(margin_mm / 10.0)

    sectPr = sec._sectPr
    old = sectPr.find(qn("w:cols"))
    if old is not None:
        sectPr.remove(old)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(columns))
    cols.set(qn("w:space"), "28")  # ~1 mm gap
    cols.set(qn("w:sep"), "1")
    cols.set(qn("w:equalWidth"), "1")
    sectPr.append(cols)

    doc.save(out_path)
    return {"output": str(Path(out_path).resolve()), "paragraphs": copied,
            "columns": columns, "margin_mm": margin_mm, "orientation": orientation}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input")
    ap.add_argument("--output", required=True)
    ap.add_argument("--columns", type=int, default=3)
    ap.add_argument("--margin-mm", type=float, default=4.0, dest="margin_mm")
    ap.add_argument("--orientation", choices=["landscape", "portrait"],
                    default="landscape")
    args = ap.parse_args()
    print(relayout(args.input, args.output, args.columns, args.margin_mm,
                   args.orientation))


if __name__ == "__main__":
    main()
