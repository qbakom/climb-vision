"""Fast unit tests that need only the committed files (board map, model, split IDs)."""

from __future__ import annotations

import hashlib

import numpy as np
import pytest

from climbvision.board import load_board
from climbvision.config import MODELS_DIR, SPLIT_DIR
from climbvision.features import geometric_features, onehot_matrix, token_arrays
from climbvision.grades import FONT_GRADES, font_to_index, font_to_v, normalize_font
from climbvision.metrics import evaluate
from climbvision.models.base import cumulative_to_class_proba, median_decode
from climbvision.route import Route

EXAMPLE = Route(start=("F5", "G2"), middle=("D7", "F11", "I14"), top=("D18",))


def test_grades_roundtrip():
    assert normalize_font("6b") == "6B+"  # 6B merged into 6B+ (as in GradeNet's V4 class)
    assert font_to_index("7A") == 3
    assert font_to_v("7B+") == "V8"
    assert len(FONT_GRADES) == 13


def test_route_parse_and_rules():
    r = Route.parse("F5:s G2:s D7 F11 I14 D18:t")
    assert r == EXAMPLE
    assert r.problems() == []
    assert Route(start=("A1", "B1", "C1"), top=("D18",)).problems()
    assert Route(start=("A5",), middle=("A5",), top=("D18",)).problems()


def test_board_map_complete():
    b = load_board()
    assert len(b) == 140  # official 2016 setup: 40 OS + 50 A + 50 B
    assert sorted(h.hold_number for h in b.holds) == list(range(1, 41)) + list(range(50, 150))
    assert b.xy_cm("A1") == (20.0, 10.0)  # empty corner position, official template (S3)
    assert b.xy_cm("A7")[1] - b.xy_cm("A6")[1] == 22.0  # legacy 22 cm gap between panels
    assert b.hold("H7").hold_number == 1 and b.hold("H7").orientation_deg == 135  # "1 - H7 - SE" (S1)
    hid, d = b.nearest_hold(*b.xy_cm("F11"))
    assert hid == "F11" and d == 0.0


def test_features_shapes():
    b = load_board()
    g = geometric_features(EXAMPLE, b)
    assert g.shape == (26,) and np.isfinite(g).all()
    X = onehot_matrix([EXAMPLE], b)
    assert X.shape == (1, 3 * len(b)) and X.sum() == 6
    hi, ri, ct, mk = token_arrays([EXAMPLE], b, with_attributes=True)
    assert mk.sum() == 6 and hi.max() <= len(b)


def test_ordinal_helpers():
    p_gt = np.array([[0.9, 0.6, 0.2], [0.1, 0.05, 0.0]])
    proba = cumulative_to_class_proba(p_gt)
    assert np.allclose(proba.sum(1), 1)
    assert list(median_decode(proba)) == [2, 0]


def test_metrics():
    m = evaluate(np.array([0, 1, 2, 3]), np.array([0, 2, 2, 5]))
    assert m["font"]["exact_acc"] == 0.5 and m["font"]["within1_acc"] == 0.75
    assert m["font"]["mae"] == pytest.approx(0.75)


def test_merged_route_drops_repeated_hold_entries():
    from climbvision.data.prepare import merged_route

    # raw problem 19224 lists its top twice; a hold repeated across roles keeps its first role
    raw = {"start": [[5, 4], [8, 4]], "mid": [[5, 8], [8, 4], [2, 9]], "end": [[4, 17], [4, 17]]}
    r = merged_route(raw)
    assert r == {"start": "F5;I5", "mid": "F9;C10", "end": "E18"}
    assert Route.parse(" ".join([f"{h}:s" for h in r["start"].split(";")] + r["mid"].split(";") +
                                [f"{h}:t" for h in r["end"].split(";")])).problems() == []


def test_attribute_groups_partition_columns():
    from climbvision.features import ATTRIBUTE_GROUPS, attribute_aggregates, attribute_group_columns

    _, names = attribute_aggregates([EXAMPLE], load_board())
    cols = {g: set(attribute_group_columns(names, g)) for g in ATTRIBUTE_GROUPS}
    sources = ("crux", "gradenet", "mount")
    assert set().union(*(cols[g] for g in sources)) == set(range(len(names)))  # every column has one source
    assert all(not (cols[a] & cols[b]) for a in sources for b in sources if a < b)
    assert len(cols["pairs"]) == 4 and cols["pairs"] <= cols["crux"] | cols["gradenet"]
    with pytest.raises(ValueError):
        attribute_group_columns(names, "colour")


def test_split_files_are_read_from_split_dir():
    """--fast redirects RESULTS_DIR to results/smoke; the frozen split always stays in results/split (SPLIT_DIR)."""
    import re
    from pathlib import Path

    import climbvision

    src = Path(climbvision.__file__).parent
    bad = [f"{f.relative_to(src)}:{i}" for f in sorted(src.rglob("*.py"))
           for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
           if re.search(r'RESULTS(_DIR)?\s*/\s*"split"|"split/split_manifest', line)]
    assert bad == []


def test_test_ids_checksum():
    text = (SPLIT_DIR / "test_ids.txt").read_bytes()
    expected = (SPLIT_DIR / "test_ids.sha256").read_text().split()[0]
    assert hashlib.sha256(text).hexdigest() == expected


@pytest.mark.skipif(not (MODELS_DIR / "model_card.json").exists(), reason="no trained model in models/")
def test_predict_saved_model():
    from climbvision.predict import predict

    pred = predict(EXAMPLE)
    assert pred.grade in FONT_GRADES
    assert abs(sum(pred.probabilities.values()) - 1) < 1e-6
    with pytest.raises(ValueError):
        predict(Route(start=("Z99",), top=("D18",)))
