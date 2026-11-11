"""Generate the SYNTHETIC example files in schemas/examples/ (not a real recording).

    uv run python -m climbvision.video.example
"""

from __future__ import annotations

import csv
import json

import numpy as np

from climbvision.board import load_board
from climbvision.config import ROOT
from climbvision.video.contacts import estimate_homography
from climbvision.video.io import finalize, validate, write

OUT = ROOT / "schemas" / "examples"

# MoonBoard 2016 benchmark 20153 "an-easy-problem" (6B+): start F5, middle E8 H10 G13 E15, top G18.
EVENTS = [
    (0.90, 4.00, "left_foot", None, "contact", "kickboard"),
    (1.00, 4.80, "right_foot", None, "contact", "kickboard"),
    (1.20, 3.40, "left_hand", "F5", "contact", ""),
    (1.25, 4.40, "right_hand", "F5", "contact", "both hands share the single start hold"),
    (3.55, 8.00, "left_hand", "E8", "contact", ""),
    (4.60, 6.20, "right_hand", "H10", "contact", ""),
    (6.45, 9.10, "right_hand", "H10", "contact", "regrip: same hand back on H10 after 0.25 s"),
    (8.10, 10.30, "left_hand", "G13", "contact", ""),
    (9.30, 11.10, "right_hand", "E15", "contact", ""),
    (10.40, 13.20, "left_hand", "G18", "contact", ""),
    (11.20, 13.20, "right_hand", "G18", "contact", "match on the top hold"),
    (11.20, 13.20, "body", "G18", "top", "both hands on the top hold, controlled"),
]


def build() -> tuple[dict, dict]:
    """(annotation metadata without events, finalised analysis)."""
    board = load_board()
    corners = ["A1", "K1", "A18", "K18"]
    image_px = np.array([[520.0, 1000.0], [1400.0, 1000.0], [560.0, 120.0], [1360.0, 120.0]])  # synthetic clicks
    wall = np.array([board.xy_cm(h) for h in corners])  # A1 and K1 are empty grid positions
    H = estimate_homography(image_px, wall)
    meta = {
        "schema_version": "1.0.0",
        "video": {
            "video_id": "example_synthetic_20153_a1",
            "file_name": "example_synthetic_20153_a1.mp4",
            "fps": 60, "width": 1920, "height": 1080, "duration_s": 14.0,
            "recorded_at": "2026-11-20T18:30:00+01:00",
            "camera": {"view": "front", "distance_m": 4.0, "height_m": 1.5, "tripod": True, "device": "phone"},
        },
        "board": {
            "board_id": "moonboard2016",
            "board_map_version": board.data["map_version"],
            "angle_deg": board.data["geometry"]["wall_angle_deg"]["v"],
            "homography": {
                "image_to_wall_cm": [[round(float(v), 8) for v in row] for row in H],
                "method": "four_corner",
                "reference_points": [{"px": float(p[0]), "py": float(p[1]), "hold_id": h}
                                     for p, h in zip(image_px, corners)],
            },
        },
        "climber": {"climber_id": "climber-01", "height_cm": 178},
        "problem": {"problem_id": "20153", "name": "an-easy-problem", "grade_font": "6B+",
                    "start": ["F5"], "middle": ["E8", "H10", "G13", "E15"], "top": ["G18"]},
        "source": {"kind": "manual", "annotator": "annotator-01", "tool": "spreadsheet template",
                   "created_at": "2026-11-20T20:00:00+01:00"},
    }
    events = []
    for t0, t1, limb, hold, kind, note in EVENTS:
        e = {"t_start": t0, "t_end": t1, "frame_start": int(round(t0 * 60)), "frame_end": int(round(t1 * 60)),
             "limb": limb, "hold_id": hold, "event_type": kind}
        if note:
            e["notes"] = note
        events.append(e)
    return meta, finalize({**meta, "events": events})


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta, analysis = build()
    errs = validate(analysis)
    if errs:
        raise SystemExit("example invalid: " + "; ".join(errs))
    write(OUT / "video-analysis.example.json", analysis)
    (OUT / "annotation-meta.example.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                                                      encoding="utf-8")
    with open(OUT / "annotation-template.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_start", "t_end", "limb", "hold_id", "event_type", "notes"])
        for t0, t1, limb, hold, kind, note in EVENTS:
            w.writerow([t0, t1, limb, hold or "", kind, note])
    print(f"wrote {OUT}/video-analysis.example.json (+ annotation-template.csv, annotation-meta.example.json)")


if __name__ == "__main__":
    main()
