"""Build board/moonboard2016.json (product M) from the source files in board/sources/.

    uv run python -m climbvision.board_build      # needs data/processed/ (GradeNet hold features)

Every attribute carries provenance: "prov" is one of
  source  - copied from a cited source,
  derived - computed by a fixed formula from source values,
  machine - label produced by someone else's model (CruxCoach), low confidence,
  manual  - annotated by our team (empty in map_version 1.0.0).
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import pandas as pd

from climbvision.config import BOARD_PATH, HOLD_FEATURES_CSV, ROOT

SRC = ROOT / "board" / "sources"
COLUMNS = "ABCDEFGHIJK"
MAP_VERSION = "1.0.0"

SOURCES = {
    "S1": {"title": "MoonBoard hold setups 2016 (official setup sheet: hold number, grid position, orientation)",
           "url": "https://www.holdsmarket.com/moonboard-holdsetups_2016.pdf"},
    "S2": {"title": "Moon Climbing FAQ: Using your MoonBoard", "url": "https://moonclimbing.com/using-your-moonboard"},
    "S3": {"title": "Standard MoonBoard Template Guide METRIC (v2)",
           "url": "https://moonclimbing.com/media/moonboard-pdf/Standard_Moonboard_Template_Guide_METRIC-v2.pdf"},
    "S4": {"title": "Moon Climbing: How to build your MoonBoard", "url": "https://moonclimbing.com/build-your-moonboard"},
    "S7": {"title": "Moon product pages: Original School Holds, School Holds Set A / Set B",
           "url": "https://moonclimbing.com/school-holds-set-a.html"},
    "S9": {"title": "andrew-houghton/moon-board-climbing, hold_positions_2016.csv (MIT); 140/140 identical to S1",
           "url": "https://github.com/andrew-houghton/moon-board-climbing/tree/ae149586099f4e0a0ee3664404f6493f19f6ad61"},
    "S10": {"title": "GradeNet / MoonBoardRNN (Apache-2.0): expert hold features HoldFeature2016 (columns Left, "
                     "LeftUpper, Up, RightUpper, Right, Down per commit ffe6b2e32285) and LH/RH scores",
            "url": "https://github.com/jrchang612/MoonBoardRNN/tree/f25af6dd163c247e8bc150e612ac232618502031/raw_data"},
    "S14": {"title": "boardsesh (Apache-2.0): MoonBoard 2016 layout id 2, holdId = (row-1)*11 + col + 1",
            "url": "https://github.com/boardsesh/boardsesh/tree/76b62823ff62de80d7a35b1020b870e134af0d8d"},
    "S15": {"title": "CruxCoach hold types (machine labels from a vision model, draft PR #69, not reviewed). "
                     "Hold types by CruxCoach (https://github.com/CruxCoach/CruxCoach), CC BY 4.0",
            "url": "https://github.com/CruxCoach/CruxCoach/pull/69"},
}

# Official MoonBoard grid [S3, S4]: columns every 200 mm starting 200 mm from the left edge; rows every
# 200 mm inside each 1220 mm panel (first row 100 mm above the panel's bottom edge), so rows 6-7 and
# 12-13 are 220 mm apart ("a legacy setup from when the board was originally created", S3/S4).
COL_X_CM = [20.0 + 20.0 * c for c in range(11)]
ROW_Y_CM = [122.0 * ((r - 1) // 6) + 10.0 + 20.0 * ((r - 1) % 6) for r in range(1, 19)]

COMPASS = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SW": 225, "W": 270, "NW": 315}
CRUX_DIR = {"up": 0, "up-right": 45, "right": 90, "down-right": 135, "down": 180, "down-left": 225,
            "left": 270, "up-left": 315, "all_round": None}
GN_COLS = ["left", "leftupper", "up", "rightupper", "right", "down"]


def _set_of(hold_no: int) -> tuple[str, str]:
    if 1 <= hold_no <= 40:
        return "Original School Holds", "OS"
    if 50 <= hold_no <= 99:
        return "Hold Set A", "A"
    if 100 <= hold_no <= 149:
        return "Hold Set B", "B"
    raise ValueError(hold_no)


def build() -> dict:
    setup = []
    with open(SRC / "holdsetup_2016_andrew-houghton.csv", encoding="utf-8") as f:
        for row in csv.reader(f):
            if row:
                setup.append((int(row[0]), row[1].strip().upper(), row[2].strip().upper()))
    gn = pd.read_csv(HOLD_FEATURES_CSV).set_index("hold_id")
    crux = json.loads((SRC / "cruxcoach_moonboard2016_hold_types.json").read_text())
    crux_by_cell = {h["placement"]: h for h in crux["holds"]}
    holds = []
    for hold_no, grid, orient in setup:
        col, row = COLUMNS.index(grid[0]), int(grid[1:])
        set_name, set_short = _set_of(hold_no)
        cell = (row - 1) * 11 + col + 1
        g = gn.loc[grid]
        c = crux_by_cell.get(cell)
        facing = CRUX_DIR.get(c["direction"]) if c else None
        entry = {
            "id": grid,
            "grid": {"col": grid[0], "col_index": col, "row": row, "boardsesh_hold_id": cell},
            "wall_cm": {"x": COL_X_CM[col], "y": ROW_Y_CM[row - 1], "prov": "derived", "src": ["S3"]},
            "hold_set": {"v": set_name, "short": set_short, "number": hold_no, "prov": "source", "src": ["S1"]},
            "orientation": {"v": orient, "rot_cw_deg": COMPASS[orient], "prov": "source", "src": ["S1", "S9"],
                            "note": "direction of the arrow on the hold when mounted (N = up the board)"},
            "gradenet": {
                **{k: int(g[f"gn_f{i}"]) for i, k in enumerate(GN_COLS)},
                "lh": int(g["gn_lh"]), "rh": int(g["gn_rh"]),
                "scale": "0-9, higher = easier to use in that direction / with that hand",
                "prov": "source", "src": ["S10"],
            },
            "hold_type": {
                "v": c["type"] if c else None, "second": c.get("second") if c else None,
                "confidence": c["confidence"]["type"] if c else None, "prov": "machine", "src": ["S15"],
            },
            "usable_side_facing": {
                "v": c["direction"] if c else None, "deg": facing,
                "confidence": c["confidence"]["direction"] if c else None, "prov": "machine", "src": ["S15"],
                "note": "compass in the board frame: 0 = up, 90 = right, 180 = down, 270 = left; null = all round",
            },
            "manual": {"hold_type": None, "usable_side_facing": None, "annotator": None,
                       "note": "to be filled by the team (docs/nastepne-kroki.md)"},
        }
        holds.append(entry)
    holds.sort(key=lambda h: (h["grid"]["row"], h["grid"]["col_index"]))
    return {
        "board": "moonboard2016",
        "name": "MoonBoard 2016 setup (Original School Holds + Hold Set A + Hold Set B)",
        "map_version": MAP_VERSION,
        "units": {"length": "cm", "angle": "deg"},
        "provenance_values": {
            "source": "copied from a cited source", "derived": "fixed formula on source values",
            "machine": "label from another project's model (CruxCoach), low confidence, use with care",
            "manual": "annotated by the ClimbVision team",
        },
        "sources": SOURCES,
        "geometry": {
            "frame": "origin = bottom-left corner of the lowest main panel (top edge of the kickboard); x to the "
                     "right (A->K), y up along the wall surface; front view; centimetres",
            "wall_angle_deg": {"v": 40, "allowed": [25, 40], "prov": "source", "src": ["S2", "S4"]},
            "board_width_cm": {"v": 244, "prov": "source", "src": ["S3"]},
            "main_panels": {"v": 3, "panel_height_cm": 122, "prov": "source", "src": ["S3"]},
            "kickboard_height_cm": {"v": 37, "prov": "source", "src": ["S3", "S4"]},
            "col_x_cm": {"v": COL_X_CM, "prov": "source", "src": ["S3"]},
            "row_y_cm": {"v": ROW_Y_CM, "prov": "source", "src": ["S3", "S4"]},
            "pitch_cm": {"v": 20, "note": "rows 6-7 and 12-13 are 22 cm apart", "prov": "source", "src": ["S3"]},
            "led_offset_y_cm": {"v": -10, "note": "each problem LED sits 10 cm below its hold's T-nut",
                                "prov": "source", "src": ["S3", "S4"]},
        },
        "n_holds": len(holds),
        "holds": holds,
    }


def write(data: dict, path: Path = BOARD_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[board] wrote {path} ({data['n_holds']} holds)")


def check(data: dict) -> None:
    ids = [h["id"] for h in data["holds"]]
    assert len(ids) == len(set(ids)) == 140, "MoonBoard 2016 setup has 140 holds (S1)"
    nums = sorted(h["hold_set"]["number"] for h in data["holds"])
    assert nums == list(range(1, 41)) + list(range(50, 150)), "hold numbers must be OS 1-40, A 50-99, B 100-149"
    assert all(math.isfinite(h["wall_cm"]["x"]) for h in data["holds"])


if __name__ == "__main__":
    d = build()
    check(d)
    write(d)
