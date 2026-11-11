"""Video contract: schema, aspect statistics, comparison script, homography and contact detector."""

from __future__ import annotations

import copy

import numpy as np

from climbvision.board import load_board
from climbvision.video.contacts import detect_contacts, estimate_homography, image_to_wall
from climbvision.video.evaluate import compare
from climbvision.video.example import build
from climbvision.video.io import finalize, validate


def test_example_is_valid_and_stats_match():
    _, a = build()
    assert validate(a) == []
    s = a["stats"]
    assert [v["hold_id"] for v in s["hand_sequence"]] == ["F5", "F5", "E8", "H10", "G13", "E15", "G18", "G18"]
    assert s["pauses"]["count"] == 2 and s["pauses"]["longest_s"] == 3.5
    assert s["errors"] == {"regrips": 1, "off_route_touches": 0, "falls": 0, "total": 1}
    assert s["ascent"]["topped"] is True


def test_compare_identical_and_perturbed():
    _, a = build()
    r = compare(a, a)
    assert r["aspect1_sequence"]["sequence_similarity_with_hands"] == 1.0
    assert r["aspect1_sequence"]["visit_recall@iou"] == 1.0
    assert r["aspect2_pauses"]["count_abs_error"] == 0
    b = copy.deepcopy(a)
    b["events"] = [e for e in b["events"] if not (e["hold_id"] == "G13")]  # model misses one hold
    b = finalize(b)
    r = compare(b, a)
    assert r["aspect1_sequence"]["holds_used_recall"] < 1.0
    assert r["aspect1_sequence"]["sequence_similarity_holds_only"] < 1.0


def test_from_csv_handles_semicolons_and_decimal_commas(tmp_path):
    from climbvision.video.cli import _from_csv

    meta, a = build()
    rows = ["t_start;t_end;limb;hold_id;event_type;occluded_frames"]
    for e in a["events"]:
        rows.append(f"{str(e['t_start']).replace('.', ',')};{str(e['t_end']).replace('.', ',')};{e['limb']};"
                    f"{e['hold_id'] or ''};{e['event_type']};" + ("10-20 30-35" if e["hold_id"] == "E8" else ""))
    p = tmp_path / "pl.csv"
    p.write_text("\n".join(rows) + "\n", encoding="utf-8")
    out = _from_csv(p, meta)
    assert validate(out) == []
    assert out["stats"] == a["stats"]
    assert [e for e in out["events"] if e["hold_id"] == "E8"][0]["occluded_frames"] == [[10, 20], [30, 35]]


def test_schema_rejects_bad_hold():
    _, a = build()
    a["events"][2]["hold_id"] = "Z9"
    assert validate(a)


def test_homography_roundtrip():
    H_true = np.array([[0.9, 0.05, 10.0], [0.02, -1.1, 900.0], [1e-5, 2e-4, 1.0]])
    img = np.array([[100, 100], [900, 120], [120, 800], [880, 780], [500, 450]], float)
    wall = image_to_wall(H_true, img)
    H = estimate_homography(img, wall)
    assert np.allclose(image_to_wall(H, img), wall, atol=1e-6)


def test_contact_detector_on_synthetic_trajectory():
    b = load_board()
    fps = 60
    t = np.arange(0, 3, 1 / fps)
    a, c = np.array(b.xy_cm("F5")), np.array(b.xy_cm("E8"))
    xy = np.empty((len(t), 2))
    for i, ti in enumerate(t):  # hold F5 for 1 s, move for 0.5 s, hold E8
        xy[i] = a if ti < 1.0 else (c if ti >= 1.5 else a + (c - a) * (ti - 1.0) / 0.5)
    xy += np.random.default_rng(0).normal(0, 0.5, xy.shape)  # keypoint jitter (cm)
    ev = detect_contacts(t, xy, "left_hand", b)
    assert [e["hold_id"] for e in ev] == ["F5", "E8"]
    assert abs(ev[1]["t_start"] - 1.5) < 0.15
