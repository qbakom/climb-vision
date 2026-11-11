"""Derived stats: orientation (PDF) vs GradeNet expert features.
Usage: python3 -I orientation_vs_gradenet.py <gradenet_features_joined.csv>
"""
import sys, csv, math
from collections import defaultdict

rows = list(csv.DictReader(open(sys.argv[1])))
for r in rows:
    for k in ("Left", "LeftUpper", "Up", "RightUpper", "Right", "Down", "LH", "RH"):
        r[k] = int(r[k])
    r["lr6"] = (r["Left"] + r["LeftUpper"]) - (r["Right"] + r["RightUpper"])
    r["lrh"] = r["LH"] - r["RH"]

def corr(a, b):
    n = len(a); ma = sum(a) / n; mb = sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)

print("n =", len(rows))
print("corr(lr6 = L+LU-R-RU, LH-RH) =", round(corr([r["lr6"] for r in rows], [r["lrh"] for r in rows]), 3))

ORI = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
g = defaultdict(list)
for r in rows:
    g[r["orient"]].append(r)
print(f"{'orient':6s} {'n':>3s} {'mean(LH-RH)':>12s} {'mean(lr6)':>10s} {'mean(Up)':>9s} {'mean(Down)':>10s}")
for o in ORI:
    rs = g.get(o, [])
    if not rs:
        continue
    m = lambda k: sum(r[k] for r in rs) / len(rs)
    print(f"{o:6s} {len(rs):3d} {m('lrh'):12.2f} {m('lr6'):10.2f} {m('Up'):9.2f} {m('Down'):10.2f}")

# east-ish vs west-ish
east = [r for r in rows if r["orient"] in ("NE", "E", "SE")]
west = [r for r in rows if r["orient"] in ("NW", "W", "SW")]
for name, rs in (("NE/E/SE", east), ("NW/W/SW", west), ("N", g["N"]), ("S", g["S"])):
    print(name, "n=", len(rs), "mean lr6=", round(sum(r["lr6"] for r in rs) / len(rs), 2), "mean LH-RH=", round(sum(r["lrh"] for r in rs) / len(rs), 2))

# dominant direction (argmax of 6 digits) per hold
names = ["Left", "LeftUpper", "Up", "RightUpper", "Right", "Down"]
from collections import Counter
dom = Counter()
for r in rows:
    vals = [r[k] for k in names]
    mx = max(vals)
    tops = [names[i] for i, v in enumerate(vals) if v == mx]
    dom[tops[0] if len(tops) == 1 else "tie"] += 1
print("dominant direction (argmax of 6-digit code):", dict(dom))
by_set = defaultdict(list)
for r in rows:
    n = int(r["hold_no"])
    s = "OS" if n <= 40 else ("A" if n <= 99 else "B")
    by_set[s].append(r)
for s, rs in sorted(by_set.items()):
    print(s, "n=", len(rs), "mean LH=", round(sum(r["LH"] for r in rs) / len(rs), 2), "mean RH=", round(sum(r["RH"] for r in rs) / len(rs), 2),
          "mean max6=", round(sum(int(r["max6"]) for r in rs) / len(rs), 2))
