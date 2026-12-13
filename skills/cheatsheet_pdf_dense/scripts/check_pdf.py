#!/usr/bin/env python3
"""check_pdf.py — 检查页数、A4 横版、文字出血、图片数量。
依赖: pip install pymupdf
"""
import argparse, sys
try:
    import fitz
except ImportError:
    sys.exit("pip install pymupdf")

def mm(v): return v / 72.0 * 25.4

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--pages", type=int, default=None)
    ap.add_argument("--margin-mm", type=float, default=3.0)
    ap.add_argument("--tolerance-pt", type=float, default=5.0)
    ap.add_argument("--landscape", action="store_true", default=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="exit 2 on margin warnings")
    a = ap.parse_args()
    d = fitz.open(a.pdf)
    W, H = d[0].rect.width, d[0].rect.height
    issues = []
    if a.pages is not None and len(d) != a.pages:
        issues.append(f"page count {len(d)} != {a.pages}")
    if a.landscape and W < H:
        issues.append("not landscape")
    m = a.margin_mm / 25.4 * 72
    rows = []
    for i, p in enumerate(d):
        blocks = p.get_text("blocks")
        bad = [b for b in blocks if b[0] < m - a.tolerance_pt or b[1] < m - a.tolerance_pt or b[2] > W - m + a.tolerance_pt or b[3] > H - m + a.tolerance_pt]
        imgs = len(p.get_images(full=True))
        rows.append({"page": i + 1, "chars": len(p.get_text()), "images": imgs,
                     "out_of_margin_blocks": len(bad)})
        if bad:
            issues.append(f"p{i+1}: {len(bad)} text blocks outside margin")
    out = {"pages": len(d), "size_mm": [round(mm(W), 1), round(mm(H), 1)],
           "issues": issues, "rows": rows}
    if a.json:
        import json; print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"pages: {len(d)}  size_mm: {mm(W):.1f} x {mm(H):.1f}")
        for r in rows:
            print(f"  p{r['page']}: chars={r['chars']:5d} images={r['images']} out_of_margin={r['out_of_margin_blocks']}")
        if issues:
            print("WARN:")
            for x in issues: print("  -", x)
            if a.strict: sys.exit(2)
        print("OK" if not issues else "OK (warnings only; use --strict to fail)")

if __name__ == "__main__":
    main()
