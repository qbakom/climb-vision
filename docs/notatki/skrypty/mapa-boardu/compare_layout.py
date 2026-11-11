"""Compare hold setup list (pdftotext output) with andrew-houghton hold_positions_2016.csv
and with GradeNet HoldFeature2016 positions and with positions used in moonGen scrape (JSON-like? no: we only use
GradeNet CSVs here).
Usage: python3 -I compare_layout.py <pdf_text> <csv> <lh_csv> <rh_csv> <xlsx_csv> <out_json>
"""
import sys, re, csv, json

pdf_txt, csv_path, lh_path, rh_path, xlsx_csv, out_json = sys.argv[1:7]

text = open(pdf_txt, encoding="utf-8").read()
# section detection by column is messy in layout mode; parse all "n - Pos - Dir" triples
triples = re.findall(r"(\d+)\s*-\s*([A-K])(\d{1,2})\s*-\s*(N|NE|E|SE|S|SW|W|NW)\b", text)
pdf = {}
for n, c, r, d in triples:
    n = int(n)
    assert n not in pdf, n
    pdf[n] = (c + r, d)
print("PDF entries:", len(pdf), "ids:", min(pdf), "-", max(pdf))

def hset(n):
    if 1 <= n <= 40:
        return "Original School Holds"
    if 50 <= n <= 99:
        return "Hold Set A"
    if 100 <= n <= 149:
        return "Hold Set B"
    return "?"

from collections import Counter
print("per set:", Counter(hset(n) for n in pdf))
print("orientations:", Counter(d for _, d in pdf.values()))

rows = list(csv.reader(open(csv_path, newline="")))
csvd = {int(r[0]): (r[1], r[2]) for r in rows if r}
print("CSV entries:", len(csvd))
diff = [(n, pdf.get(n), csvd.get(n)) for n in sorted(set(pdf) | set(csvd)) if pdf.get(n) != csvd.get(n)]
print("PDF vs CSV differences:", diff)

# positions
pos_pdf = {p for p, _ in pdf.values()}
print("distinct positions in PDF:", len(pos_pdf), "duplicates:",
      [p for p, k in Counter(p for p, _ in pdf.values()).items() if k > 1])

def pos_from_xy(x, y):
    return "ABCDEFGHIJK"[x] + str(y + 1)

def read_feat(path):
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rd = csv.reader(fh)
        hdr = next(rd)
        for r in rd:
            if not r or not r[0].strip():
                continue
            out[pos_from_xy(int(r[0]), int(r[1]))] = r[2]
    return out

lh = read_feat(lh_path)
rh = read_feat(rh_path)
xl = read_feat(xlsx_csv)
for name, d in [("LH", lh), ("RH", rh), ("XLSX", xl)]:
    s = set(d)
    print(f"{name}: n={len(d)} missing_vs_pdf={sorted(pos_pdf - s)} extra_vs_pdf={sorted(s - pos_pdf)}")

json.dump({"pdf": {str(k): v for k, v in sorted(pdf.items())}}, open(out_json, "w"), indent=0)
