import sys, pdfplumber
src, out = sys.argv[1], sys.argv[2]
with pdfplumber.open(src) as p, open(out, "w") as f:
    for i, pg in enumerate(p.pages):
        f.write(f"\n=== page {i+1} ===\n")
        f.write(pg.extract_text() or "")
