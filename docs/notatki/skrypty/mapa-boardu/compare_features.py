"""Compare early named-direction CSV (ffe6b2e) with xlsx 6-digit codes and LH/RH single digits.
Usage: python3 -I compare_features.py <early_csv> <xlsx_csv> <lh_csv> <rh_csv> <pdf_layout_json> <out_csv>
"""
import sys, csv, json
from collections import Counter

early_p, xlsx_p, lh_p, rh_p, pdf_p, out_p = sys.argv[1:7]
COLS = "ABCDEFGHIJK"

def rd(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [r for r in csv.reader(fh)]

early_rows = rd(early_p)
hdr = early_rows[0]
print("early header:", [h for h in hdr if h])
early = {}
for r in early_rows[1:]:
    if not r or not r[0].strip():
        continue
    pos = r[0].strip() + r[1].strip()
    early[pos] = "".join(x.strip() for x in r[2:8])

def rd_xy(path):
    out = {}
    for r in rd(path)[1:]:
        if not r or not r[0].strip():
            continue
        out[COLS[int(r[0])] + str(int(r[1]) + 1)] = r[2].strip()
    return out

xl = rd_xy(xlsx_p)
lh = rd_xy(lh_p)
rh = rd_xy(rh_p)
pdf = json.load(open(pdf_p))["pdf"]
pdf_pos = {v[0]: (int(k), v[1]) for k, v in pdf.items()}

print("early n=", len(early), "xlsx n=", len(xl))
print("early - pdf:", sorted(set(early) - set(pdf_pos)), " pdf - early:", sorted(set(pdf_pos) - set(early)))
print("xlsx - pdf:", sorted(set(xl) - set(pdf_pos)))
common = set(early) & set(xl)
diffs = [(p, early[p], xl[p]) for p in sorted(common) if early[p] != xl[p]]
print("code differences early vs xlsx (common positions):", diffs)
# Early C3 vs xlsx D3
for p in ["C3", "D3", "F18"]:
    print(p, "early:", early.get(p), "xlsx:", xl.get(p), "pdf:", pdf_pos.get(p))

# digit stats per direction (xlsx, restricted to the 140 PDF positions)
names = ["Left", "LeftUpper", "Up", "RightUpper", "Right", "Down"]
codes = {p: xl[p] for p in pdf_pos if p in xl}
for i, n in enumerate(names):
    vals = [int(c[i]) for c in codes.values()]
    print(f"{n:10s} min={min(vals)} max={max(vals)} mean={sum(vals)/len(vals):.2f} zeros={sum(v==0 for v in vals)}")
print("LH value counts:", sorted(Counter(lh[p] for p in pdf_pos).items()))
print("RH value counts:", sorted(Counter(rh[p] for p in pdf_pos).items()))
asym = Counter((int(lh[p]) - int(rh[p])) for p in pdf_pos)
print("LH-RH diff distribution:", sorted(asym.items()))

# try to see whether LH/RH single digits are a function of the 6-digit code
import itertools
rows = []
for p, (num, ori) in sorted(pdf_pos.items(), key=lambda kv: kv[1][0]):
    c = xl[p]
    d = [int(ch) for ch in c]
    rows.append({
        "hold_no": num, "pos": p, "orient": ori,
        "Left": d[0], "LeftUpper": d[1], "Up": d[2], "RightUpper": d[3], "Right": d[4], "Down": d[5],
        "LH": int(lh[p]), "RH": int(rh[p]),
        "max6": max(d),
        "duhLH": round(max((d[0] + 2 * d[1] + d[2] + d[5]) ** 1.2, (d[2] / 2 + d[3] + d[4])), 2),
        "duhRH": round(max((d[2] + 2 * d[3] + d[4] + d[5]) ** 1.2, (d[0] + d[1] + d[2] / 2)), 2),
    })
with open(out_p, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# correlations
def corr(a, b):
    n = len(a); ma = sum(a)/n; mb = sum(b)/n
    sa = sum((x-ma)**2 for x in a) ** .5; sb = sum((y-mb)**2 for y in b) ** .5
    return sum((x-ma)*(y-mb) for x, y in zip(a, b)) / (sa*sb)
LHv = [r["LH"] for r in rows]; RHv = [r["RH"] for r in rows]
for k in names + ["max6", "duhLH", "duhRH"]:
    v = [r[k] for r in rows]
    print(f"corr({k},LH)={corr(v, LHv):.2f} corr({k},RH)={corr(v, RHv):.2f}")
print("LH==max6:", sum(r['LH']==r['max6'] for r in rows), "RH==max6:", sum(r['RH']==r['max6'] for r in rows))
