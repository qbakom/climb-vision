"""Build derived per-hold table for MoonBoard 2016 from sourced inputs only.
Inputs:
  pdf_layout.json            - parsed holdsmarket moonboard-holdsetups_2016.pdf (hold no -> grid, orientation)
  holdfeature2016_xlsx.csv   - GradeNet HoldFeature2016.xlsx (6-digit directional code)
  HoldFeature2016LeftHand.csv / RightHand.csv - GradeNet LH/RH scores
Geometry (official Moon template, Standard_Moonboard_Template_Guide_METRIC(-v2).pdf):
  x_mm = 200 + 200*col_idx                                  (from left edge of main panels)
  y_mm = 1220*floor((row-1)/6) + 100 + 200*((row-1) % 6)    (along slope, from bottom edge of LOWER panel = top of kicker)
Usage: python3 -I build_derived_csv.py <pdf_layout.json> <xlsx_csv> <lh_csv> <rh_csv> <out_csv>
"""
import sys, csv, json

pdf_p, xl_p, lh_p, rh_p, out_p = sys.argv[1:6]
COLS = "ABCDEFGHIJK"
ROT = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SW": 225, "W": 270, "NW": 315}
PANEL = ["LOWER", "MIDDLE", "TOP"]

def rd_xy(path):
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        r = csv.reader(fh)
        next(r)
        for row in r:
            if row and row[0].strip():
                out[COLS[int(row[0])] + str(int(row[1]) + 1)] = row[2].strip()
    return out

pdf = json.load(open(pdf_p))["pdf"]
xl, lh, rh = rd_xy(xl_p), rd_xy(lh_p), rd_xy(rh_p)

def hset(n):
    return "Original School Holds" if n <= 40 else ("Hold Set A" if n <= 99 else "Hold Set B")

rows = []
for k, (pos, ori) in sorted(pdf.items(), key=lambda kv: int(kv[0])):
    n = int(k)
    c = COLS.index(pos[0]); r = int(pos[1:])
    code = xl[pos]
    assert len(code) == 6 and code.isdigit(), (pos, code)
    rows.append({
        "hold_no": n,
        "hold_set": hset(n),
        "grid": pos,
        "col": pos[0],
        "row": r,
        "x_idx": c,
        "y_idx": r - 1,
        "boardsesh_hold_id": (r - 1) * 11 + c + 1,
        "orientation": ori,
        "rot_cw_deg": ROT[ori],
        "panel": PANEL[(r - 1) // 6],
        "x_mm": 200 + 200 * c,
        "y_mm": 1220 * ((r - 1) // 6) + 100 + 200 * ((r - 1) % 6),
        "gn_dir6": code,
        "gn_left": int(code[0]), "gn_leftupper": int(code[1]), "gn_up": int(code[2]),
        "gn_rightupper": int(code[3]), "gn_right": int(code[4]), "gn_down": int(code[5]),
        "gn_lh": int(lh[pos]), "gn_rh": int(rh[pos]),
        "img_moonboardrnn": f"https://raw.githubusercontent.com/jrchang612/MoonBoardRNN/f25af6dd163c247e8bc150e612ac232618502031/website/moon/img/holds/h{n}.png",
    })
with open(out_p, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("wrote", len(rows), "rows to", out_p)
ys = sorted({(r["row"], r["y_mm"]) for r in rows})
print("row -> y_mm:", ys)
