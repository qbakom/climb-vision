"""Analyse the Way Up annotation/metadata files (no videos).

Usage: python3 -I analyze_wayup.py <wayup-sample dir>
"""
import csv
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

import numpy as np

FPS = 25.0
root = sys.argv[1]
parts = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))
print("participant folders:", parts, len(parts))

ext_re = re.compile(r"^\s*([lr][hf])\s*(\w+)\s*$")
rows_all = []
quirks = Counter()
quirk_examples = defaultdict(list)
per_file = {}
for p in parts:
    for route in ("green", "orange"):
        f = os.path.join(root, p, f"{route}_holdUsage.csv")
        raw = open(f, "rb").read()
        crlf = raw.count(b"\r\n")
        text = raw.decode("utf-8-sig")
        rdr = list(csv.reader(text.splitlines()))
        header = rdr[0]
        if header[0] != p:
            quirks["header_first_col_not_participant"] += 1
            quirk_examples["header_first_col_not_participant"].append((p, route, header))
        n = 0
        maxend = 0
        minstart = 10**9
        for line_no, r in enumerate(rdr[1:], start=2):
            if not r or all(not c.strip() for c in r):
                quirks["empty_row"] += 1
                continue
            if len(r) != 4:
                quirks["ncols!=4"] += 1
                quirk_examples["ncols!=4"].append((p, route, line_no, r))
            m = ext_re.match(r[0])
            if not m:
                quirks["bad_limb_hold"] += 1
                quirk_examples["bad_limb_hold"].append((p, route, line_no, r[0]))
                continue
            if " " not in r[0].strip():
                quirks["no_space_between_limb_and_hold"] += 1
                quirk_examples["no_space_between_limb_and_hold"].append((p, route, line_no, r[0]))
            limb, hold = m.group(1), m.group(2)
            s, e = int(r[1]), int(r[2])
            occ_txt = r[3].strip() if len(r) > 3 else ""
            occ = []
            if occ_txt:
                for seg in occ_txt.split(","):
                    seg = seg.strip()
                    if not seg:
                        continue
                    mm = re.match(r"^(\d+)\s*-\s*(\d+)$", seg)
                    if not mm:
                        quirks["bad_occ_segment"] += 1
                        quirk_examples["bad_occ_segment"].append((p, route, line_no, occ_txt))
                        continue
                    a, b = int(mm.group(1)), int(mm.group(2))
                    occ.append((a, b))
                    if a < s or b > e:
                        quirks["occ_outside_interval"] += 1
                        quirk_examples["occ_outside_interval"].append((p, route, line_no, r))
                    if b < a:
                        quirks["occ_reversed"] += 1
            if e < s:
                quirks["end<start"] += 1
                quirk_examples["end<start"].append((p, route, line_no, r))
            if e == s:
                quirks["end==start"] += 1
                quirk_examples["end==start"].append((p, route, line_no, r))
            if not hold.isdigit():
                quirks[f"non_numeric_hold:{hold}"] += 1
                quirk_examples[f"non_numeric_hold:{hold}"].append((p, route, line_no, r))
            rows_all.append(dict(p=p, route=route, limb=limb, hold=hold, s=s, e=e, occ=occ))
            n += 1
            maxend = max(maxend, e)
            minstart = min(minstart, s)
        per_file[(p, route)] = dict(rows=n, maxend=maxend, minstart=minstart, crlf=crlf, header=header)

print("\n== holdUsage files")
for k, v in per_file.items():
    print(k, v["rows"], "rows; first start", v["minstart"], "; max end", v["maxend"], f"(= {v['maxend'] / FPS:.2f} s @25fps)", "; CRLF lines", v["crlf"], "; header", v["header"])

print("\n== quirks", dict(quirks))
for k, ex in quirk_examples.items():
    print(" ", k, ex[:6], "..." if len(ex) > 6 else "")

# Sorting check
unsorted = 0
for (p, route) in per_file:
    st = [r["s"] for r in rows_all if r["p"] == p and r["route"] == route]
    unsorted += sum(1 for a, b in zip(st, st[1:]) if b < a)
print("rows whose start < previous row start (file order not strictly sorted):", unsorted)

# Stats vs Table 3
def stats(rows):
    hands = [r for r in rows if r["limb"].endswith("h")]
    feet = [r for r in rows if r["limb"].endswith("f")]
    def dur(rs, plus1):
        return np.mean([(r["e"] - r["s"] + (1 if plus1 else 0)) / FPS for r in rs]) if rs else float("nan")
    def occ_pct(rs, plus1):
        vals = []
        for r in rs:
            L = r["e"] - r["s"] + (1 if plus1 else 0)
            if L <= 0:
                continue
            o = sum(b - a + (1 if plus1 else 0) for a, b in r["occ"])
            vals.append(100.0 * o / L)
        return np.mean(vals) if vals else float("nan")
    return dict(total=len(rows), hands=len(hands), feet=len(feet),
                dur_total=(dur(rows, False), dur(rows, True)), dur_hands=(dur(hands, False), dur(hands, True)), dur_feet=(dur(feet, False), dur(feet, True)),
                occ_total=(occ_pct(rows, False), occ_pct(rows, True)), occ_hands=(occ_pct(hands, False), occ_pct(hands, True)), occ_feet=(occ_pct(feet, False), occ_pct(feet, True)))

print("\n== stats recomputed from CSVs (pairs = (end-start), (end-start+1) conventions)")
for name, sel in (("green", [r for r in rows_all if r["route"] == "green"]), ("orange", [r for r in rows_all if r["route"] == "orange"]), ("all", rows_all)):
    st = stats(sel)
    print(name, {k: (tuple(round(x, 2) for x in v) if isinstance(v, tuple) else v) for k, v in st.items()})

limbs = Counter(r["limb"] for r in rows_all)
print("limb counts", dict(limbs))
holds_w = [r for r in rows_all if r["hold"] == "w"]
print("wall ('w') usages:", len(holds_w), Counter(r["limb"] for r in holds_w))
print("hold-0 usages:", Counter(r["limb"] for r in rows_all if r["hold"] == "0"))

# Video durations vs Table 2 (max end frame / 25)
for route in ("green", "orange"):
    ds = [per_file[(p, route)]["maxend"] / FPS for p in parts]
    print(f"{route}: sum maxend/25 = {sum(ds):.2f} s, mean {np.mean(ds):.2f}, min {min(ds):.2f}, max {max(ds):.2f}, sd(pop) {np.std(ds):.2f}, sd(sample) {np.std(ds, ddof=1):.2f}")

# Concurrency: same limb on two holds at once?
over = 0
over_ex = []
for (p, route) in per_file:
    rs = [r for r in rows_all if r["p"] == p and r["route"] == route]
    by_limb = defaultdict(list)
    for r in rs:
        by_limb[r["limb"]].append(r)
    for limb, lst in by_limb.items():
        lst.sort(key=lambda r: r["s"])
        for a, b in zip(lst, lst[1:]):
            if b["s"] < a["e"]:
                over += 1
                if len(over_ex) < 8:
                    over_ex.append((p, route, limb, a["hold"], a["s"], a["e"], b["hold"], b["s"], b["e"]))
print("same-limb overlapping intervals:", over, over_ex)

# Max hold id vs number of holds in routeAnnotation
print("\n== routeAnnotation")
for p in parts:
    for route in ("green", "orange"):
        d = json.load(open(os.path.join(root, p, f"{route}_routeAnnotation.json")))
        hs = d["holds"]
        used = {r["hold"] for r in rows_all if r["p"] == p and r["route"] == route}
        num_used = sorted(int(h) for h in used if h.isdigit())
        keys = Counter(tuple(sorted(h.keys())) for h in hs)
        fh = sum(1 for h in hs if h["isFoothold"])
        print(p, route, "holds", len(hs), "footholds", fh, "keys", dict(keys), "max used id", max(num_used) if num_used else None, "ids in range", all(0 <= i < len(hs) for i in num_used))

# Footholds flags identical across participants?
for route in ("green", "orange"):
    flags = {p: tuple(h["isFoothold"] for h in json.load(open(os.path.join(root, p, f"{route}_routeAnnotation.json")))["holds"]) for p in parts}
    print(route, "isFoothold vectors identical across participants:", len(set(flags.values())) == 1)
    boxes = np.array([[[h["topLeftCorner"]["x"], h["topLeftCorner"]["y"], h["bottomRightCorner"]["x"], h["bottomRightCorner"]["y"]] for h in json.load(open(os.path.join(root, p, f"{route}_routeAnnotation.json")))["holds"]] for p in parts], dtype=float)
    w = boxes[:, :, 2] - boxes[:, :, 0]
    h = boxes[:, :, 3] - boxes[:, :, 1]
    print(route, "bbox width px: min %.0f median %.0f max %.0f; height px: min %.0f median %.0f max %.0f" % (w.min(), np.median(w), w.max(), h.min(), np.median(h), h.max()))
    print(route, "bbox coordinate range x: %.0f..%.0f, y: %.0f..%.0f" % (boxes[:, :, [0, 2]].min(), boxes[:, :, [0, 2]].max(), boxes[:, :, [1, 3]].min(), boxes[:, :, [1, 3]].max()))
    cx = (boxes[:, :, 0] + boxes[:, :, 2]) / 2
    cy = (boxes[:, :, 1] + boxes[:, :, 3]) / 2
    print(route, "per-hold centre spread across videos (max over holds of max-min) x %.0f px, y %.0f px" % ((cx.max(0) - cx.min(0)).max(), (cy.max(0) - cy.min(0)).max()))

print("\n== bolt_holes / homography")
for p in parts:
    for route in ("green", "orange"):
        d = json.load(open(os.path.join(root, p, f"{route}_bolt_holes.json")))
        img = np.array(d["img_coords"], dtype=float)
        wld = np.array(d["world_coords"], dtype=float)
        info = f"{p} {route}: keys={list(d.keys())} n_img={len(img)} n_world={len(wld)}"
        if "homography_mat" in d:
            H = np.array(d["homography_mat"], dtype=float)
            ph = np.c_[img, np.ones(len(img))] @ H.T
            proj = ph[:, :2] / ph[:, 2:3]
            err = np.linalg.norm(proj - wld[:, :2], axis=1)
            # bow-tie check: polygon order bottom-left, bottom-right, top-right, top-left via world order
            order = [0, 1, 3, 2]
            q = img[order]
            cross = []
            for i in range(4):
                a, b, c = q[i], q[(i + 1) % 4], q[(i + 2) % 4]
                cross.append(np.sign((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])))
            convex = len(set(cross)) == 1
            info += f" | H maps img->world, max reproj err {err.max():.3f} world units | img quad (world-order) convex={convex}"
            info += f" | w-sign at points {np.sign(ph[:, 2]).astype(int).tolist()}"
        print(info)
        if len(img) == 4:
            print("    img", img.tolist(), "world", wld.tolist())

# 350-point file: grid spacing + compare 4-corner vs all-point homography (pixel error in image space)
import cv2
for f in glob.glob(os.path.join(root, "*", "*_bolt_holes.json")):
    d = json.load(open(f))
    if len(d["img_coords"]) > 4:
        img = np.array(d["img_coords"], dtype=np.float64)
        wld = np.array(d["world_coords"], dtype=np.float64)[:, :2]
        xs, ys = np.unique(wld[:, 0]), np.unique(wld[:, 1])
        print("\n", f, "grid: unique X", xs.tolist(), "\n unique Y count", len(ys), "Y min/max", ys.min(), ys.max(), "Y diffs", np.unique(np.diff(ys)).tolist(), "Z unique", np.unique(np.array(d["world_coords"])[:, 2]).tolist())
        corners_w = np.array([[xs.min(), ys.min()], [xs.max(), ys.min()], [xs.min(), ys.max()], [xs.max(), ys.max()]])
        idx = [int(np.where((wld == c).all(1))[0][0]) for c in corners_w]
        H4 = cv2.getPerspectiveTransform(wld[idx].astype(np.float32), img[idx].astype(np.float32))  # world->img
        Hall, _ = cv2.findHomography(wld, img, 0)
        def perr(H):
            ph = np.c_[wld, np.ones(len(wld))] @ H.T
            pr = ph[:, :2] / ph[:, 2:3]
            return np.linalg.norm(pr - img, axis=1).mean()
        print(" mean reprojection error world->img px: 4-corner %.2f, all-%d-point (LSQ) %.2f" % (perr(H4), len(wld), perr(Hall)))
        print(" corners img:", img[idx].tolist())

# participant_form_data.csv: columns only
pf = os.path.join(root, "participant_form_data.csv")
raw = open(pf, "rb").read().decode("utf-8-sig")
rdr = list(csv.reader(raw.splitlines()))
print("\n== participant_form_data.csv: n rows (excl header)", len(rdr) - 1, "columns:", rdr[0])
print("first column values:", [r[0] for r in rdr[1:] if r])
