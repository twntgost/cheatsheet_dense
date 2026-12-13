#!/usr/bin/env python3
"""render_preview.py — 把 PDF 页渲染成 PNG 预览。依赖 pymupdf。"""
import argparse, os, sys
try:
    import fitz
except ImportError:
    sys.exit("pip install pymupdf")

ap = argparse.ArgumentParser()
ap.add_argument("pdf")
ap.add_argument("--dpi", type=int, default=120)
ap.add_argument("--outdir", default="preview")
ap.add_argument("--pages", default="")
ap.add_argument("--clip", choices=["right", "left", "top", "bottom"], default=None)
a = ap.parse_args()
os.makedirs(a.outdir, exist_ok=True)
d = fitz.open(a.pdf)
pages = [int(x) for x in a.pages.split(",") if x] if a.pages else range(1, len(d) + 1)
for n in pages:
    p = d[n - 1]
    clip = None
    if a.clip == "right":
        clip = fitz.Rect(p.rect.width / 2, 0, p.rect.width, p.rect.height)
    elif a.clip == "left":
        clip = fitz.Rect(0, 0, p.rect.width / 2, p.rect.height)
    pix = p.get_pixmap(dpi=a.dpi, clip=clip)
    out = os.path.join(a.outdir, f"p{n}.png")
    pix.save(out)
    print(out)
