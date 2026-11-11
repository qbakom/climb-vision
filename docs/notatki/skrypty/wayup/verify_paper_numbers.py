"""Cross-check Way Up paper numbers against the annotation CSVs and internal identities.

Usage: python3 -I verify_paper_numbers.py <wayup-sample dir>
"""
import csv
import os
import re
import sys

import numpy as np

root = sys.argv[1]
FPS = 25.0
parts = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))
rows = []
for p in parts:
    for route in ("green", "orange"):
        with open(os.path.join(root, p, f"{route}_holdUsage.csv"), encoding="utf-8-sig", newline="") as fh:
            rd = list(csv.reader(fh))
        for r in rd[1:]:
            if not r or not r[0].strip():
                continue
            limb = r[0].strip()[:2]
            s, e = int(r[1]), int(r[2])
            occ = 0
            for seg in (r[3] if len(r) > 3 else "").split(","):
                m = re.match(r"^\s*(\d+)\s*-\s*(\d+)\s*$", seg)
                if m:
                    occ += int(m.group(2)) - int(m.group(1))
            rows.append((route, limb, s, e, occ))

print("ALL rows incl. malformed hold field:", len(rows))


def summarize(sel):
    d = np.array([(e - s) / FPS for _, _, s, e, _ in sel])
    o = np.array([100.0 * oc / (e - s) for _, _, s, e, oc in sel if e > s])
    return len(sel), d.mean(), o.mean()


print("convention: duration=(end-start)/25 s; occlusion%=(sum(b-a))/(end-start)")
for route in ("green", "orange", None):
    for lt in (None, "h", "f"):
        sel = [x for x in rows if (route is None or x[0] == route) and (lt is None or x[1].endswith(lt))]
        n, dm, om = summarize(sel)
        print(f"  route={route or 'all':6s} limb={lt or 'all':3s} n={n:4d} mean_dur={dm:.4f} s mean_occ={om:.4f} %")

# accuracy identity: A = TP/(TP+FP+FN) = 1/(1/S + 1/P - 1)
tab5 = {  # arXiv v1 Table 5 (tIoU>0): (acc, sens, prec) for orange overall/hands/feet, green ..., both ...
    "ViTPose L": [(83.6, 93.7, 88.5), (74.5, 90.0, 81.2), (94.3, 97.5, 96.7), (89.9, 95.6, 93.8), (86.0, 93.8, 91.2), (94.7, 97.7, 96.8), (86.6, 94.6, 91.1), (80.1, 91.9, 86.2), (94.5, 97.6, 96.7)],
    "YOLOv8 pose X": [(70.9, 95.4, 73.4), (67.5, 92.0, 71.7), (74.3, 98.8, 75.0), (80.2, 95.2, 83.6), (80.7, 92.6, 86.2), (79.7, 98.2, 80.9), (75.3, 95.3, 78.2), (73.9, 92.3, 78.7), (76.8, 98.5, 77.7)],
    "MediaPipe H": [(80.3, 92.7, 85.7), (71.1, 88.3, 78.5), (90.9, 97.1, 93.5), (87.0, 92.5, 93.6), (82.3, 89.9, 90.6), (92.9, 95.4, 97.2), (83.5, 92.6, 89.5), (76.6, 89.2, 84.4), (91.9, 96.3, 95.2)],
}
tab6 = {  # arXiv v1 Table 6 (tIoU>0.5): orange, green, both
    "ViTPose L": [(68.0, 76.4, 86.0), (70.6, 75.1, 92.2), (69.3, 75.7, 89.1)],
    "YOLOv8 pose X": [(59.4, 80.6, 69.3), (66.3, 78.9, 80.6), (62.8, 79.7, 74.7)],
    "MediaPipe H": [(64.6, 75.1, 82.3), (71.8, 76.4, 92.4), (68.2, 75.7, 87.3)],
}
worst = 0.0
for name, tab in (("Table 5", tab5), ("Table 6", tab6)):
    for model, cells in tab.items():
        for a, s, p in cells:
            pred = 100.0 / (100.0 / s + 100.0 / p - 1.0)
            worst = max(worst, abs(pred - a))
print(f"max |A - 1/(1/S+1/P-1)| over all {sum(len(v) for v in tab5.values()) + sum(len(v) for v in tab6.values())} cells of Tables 5+6: {worst:.2f} pp")
