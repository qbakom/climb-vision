"""Cross-video consistency check of stored homographies (Way Up dataset).

Same hold id must land on (nearly) the same wall-plane position in every video
if the per-video homography is right. Compares the stored homography_mat with
one recomputed after swapping the two top image points.

Usage: python3 -I check_homography.py <wayup-sample dir>
"""
import json
import os
import sys

import cv2
import numpy as np

root = sys.argv[1]
parts = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))


def apply(H, pts):
    ph = np.c_[pts, np.ones(len(pts))] @ H.T
    return ph[:, :2] / ph[:, 2:3], ph[:, 2]


for route in ("green", "orange"):
    res_stored, res_fixed, res_350 = {}, {}, {}
    for p in parts:
        b = json.load(open(os.path.join(root, p, f"{route}_bolt_holes.json")))
        holds = json.load(open(os.path.join(root, p, f"{route}_routeAnnotation.json")))["holds"]
        c = np.array([[(h["topLeftCorner"]["x"] + h["bottomRightCorner"]["x"]) / 2, (h["topLeftCorner"]["y"] + h["bottomRightCorner"]["y"]) / 2] for h in holds], float)
        img = np.array(b["img_coords"], float)
        wld = np.array(b["world_coords"], float)[:, :2]
        if "homography_mat" in b:
            H = np.array(b["homography_mat"], float)
            res_stored[p] = apply(H, c)
            img_sw = img.copy()
            img_sw[[2, 3]] = img_sw[[3, 2]]
            Hf = cv2.getPerspectiveTransform(img_sw.astype(np.float32), wld.astype(np.float32))
            res_fixed[p] = apply(Hf, c)
            # also: is the stored H identical to a 4-point solve on the stored (unswapped) points?
            Hs = cv2.getPerspectiveTransform(img.astype(np.float32), wld.astype(np.float32))
            same = np.allclose(Hs / Hs[2, 2], H / H[2, 2], rtol=1e-4, atol=1e-6)
            print(route, p, "stored H == getPerspectiveTransform(stored points):", same)
        else:
            Hall, _ = cv2.findHomography(img, wld, 0)
            res_350[p] = apply(Hall, c)
            res_fixed[p] = res_350[p]
            res_stored[p] = res_350[p]
            print(route, p, "no homography_mat; using LSQ homography from", len(img), "points")
    for name, res in (("stored homography_mat", res_stored), ("top-points-swapped recompute", res_fixed)):
        P = np.stack([res[p][0] for p in parts])  # videos x holds x 2
        W = np.stack([res[p][1] for p in parts])
        neg = int((W < 0).sum())
        spread = P.max(0) - P.min(0)  # holds x 2
        med = np.median(P, axis=0)
        dev = np.linalg.norm(P - med[None], axis=2)  # videos x holds
        print(f"\n[{route}] {name}: projective w<0 for {neg} of {W.size} hold centres")
        print(f"  per-hold spread across {len(parts)} videos (world units): median X {np.median(spread[:, 0]):.1f}, median Y {np.median(spread[:, 1]):.1f}, max X {spread[:, 0].max():.1f}, max Y {spread[:, 1].max():.1f}")
        print("  per-video median distance of hold centres to cross-video median:", {p: round(float(np.median(dev[i])), 1) for i, p in enumerate(parts)})
        print(f"  world X range {P[..., 0].min():.0f}..{P[..., 0].max():.0f}, Y range {P[..., 1].min():.0f}..{P[..., 1].max():.0f}")

# Paper's homography error claim (1.51 px 4-corner vs 1.20 px 350-point): try several conventions on the 350-point file
b = json.load(open(os.path.join(root, "p2a", "green_bolt_holes.json")))
img = np.array(b["img_coords"], float)
wld = np.array(b["world_coords"], float)[:, :2]
xs, ys = np.unique(wld[:, 0]), np.unique(wld[:, 1])
corners = [np.where((wld == [x, y]).all(1))[0][0] for x, y in ((xs.min(), ys.min()), (xs.max(), ys.min()), (xs.min(), ys.max()), (xs.max(), ys.max()))]
print("\n350-point file conventions:")
for direction in ("world->img (px)", "img->world (world units)"):
    if direction.startswith("world"):
        src, dst = wld, img
    else:
        src, dst = img, wld
    H4 = cv2.getPerspectiveTransform(src[corners].astype(np.float32), dst[corners].astype(np.float32))
    for meth_name, meth in (("LSQ", 0), ("RANSAC", cv2.RANSAC), ("LMEDS", cv2.LMEDS)):
        Hall, _ = cv2.findHomography(src, dst, meth)
        for agg in ("mean", "rms", "median"):
            def e(H):
                pr, _ = apply(H, src)
                d = np.linalg.norm(pr - dst, axis=1)
                return {"mean": d.mean(), "rms": np.sqrt((d ** 2).mean()), "median": np.median(d)}[agg]
            print(f"  {direction:26s} {meth_name:6s} {agg:6s}: 4-corner {e(H4):.2f}  all-350 {e(Hall):.2f}")
