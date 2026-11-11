"""Per-file corrected homography: swap the two top image points only when the
image quad (in world_coords order) is self-intersecting. Report cross-video
consistency of hold positions and world position of hold 0 / top hold.

Usage: python3 -I check_homography_fixed.py <wayup-sample dir>
"""
import json
import os
import sys

import cv2
import numpy as np

root = sys.argv[1]
parts = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))


def convex(q):
    s = []
    for i in range(4):
        a, b, c = q[i], q[(i + 1) % 4], q[(i + 2) % 4]
        s.append(np.sign((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])))
    return len(set(s)) == 1


def apply(H, pts):
    ph = np.c_[pts, np.ones(len(pts))] @ H.T
    return ph[:, :2] / ph[:, 2:3]


for route in ("green", "orange"):
    P = []
    swapped = []
    for p in parts:
        b = json.load(open(os.path.join(root, p, f"{route}_bolt_holes.json")))
        holds = json.load(open(os.path.join(root, p, f"{route}_routeAnnotation.json")))["holds"]
        c = np.array([[(h["topLeftCorner"]["x"] + h["bottomRightCorner"]["x"]) / 2, (h["topLeftCorner"]["y"] + h["bottomRightCorner"]["y"]) / 2] for h in holds], float)
        img = np.array(b["img_coords"], float)
        wld = np.array(b["world_coords"], float)[:, :2]
        if len(img) == 4:
            if not convex(img[[0, 1, 3, 2]]):
                img[[2, 3]] = img[[3, 2]]
                swapped.append(p)
            H = cv2.getPerspectiveTransform(img.astype(np.float32), wld.astype(np.float32))
        else:
            H, _ = cv2.findHomography(img, wld, 0)
        P.append(apply(H, c))
    P = np.stack(P)
    spread = P.max(0) - P.min(0)
    med = np.median(P, 0)
    print(f"[{route}] swapped top points in: {swapped} ({len(swapped)} of {len(parts)})")
    print(f"  per-hold spread across {len(parts)} videos (world units): median X {np.median(spread[:, 0]):.1f}, median Y {np.median(spread[:, 1]):.1f}, max X {spread[:, 0].max():.1f}, max Y {spread[:, 1].max():.1f}")
    print(f"  median world position hold 0: X {med[0, 0]:.1f}, Y {med[0, 1]:.1f}; top hold (id {len(med) - 1}): X {med[-1, 0]:.1f}, Y {med[-1, 1]:.1f}")
    print(f"  all hold medians X range {med[:, 0].min():.1f}..{med[:, 0].max():.1f}, Y range {med[:, 1].min():.1f}..{med[:, 1].max():.1f}")
