"""Convert the downloaded raw files into clean, documented tables in data/processed/.

* ``problems.csv``: one row per MoonBoard 2016 problem (no personal data of setters).
* ``gradenet_hold_features.csv``: GradeNet's per-hold expert features (6-digit code + LH/RH score).
* ``gradenet_split.json``: problem IDs of GradeNet's train/dev/test split (used by PointGrade too).

Pickles from the source repository are opened with a restricted unpickler that only accepts
plain Python containers and numpy arrays, so a tampered file cannot execute code.
"""

from __future__ import annotations

import csv
import json
import pickle
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from climbvision.config import (
    GRADENET_SPLIT_JSON,
    HOLD_FEATURES_CSV,
    PROBLEMS_CSV,
    RAW_DIR,
    ensure_dirs,
)
from climbvision.grades import FONT_INDEX, FONT_TO_V, GRADENET_V_CLASSES, normalize_font

COLUMNS = "ABCDEFGHIJK"
N_ROWS = 18


class SafeUnpickler(pickle.Unpickler):
    """Unpickler that refuses every global except numpy array reconstruction."""

    _ALLOWED = {
        ("numpy.core.multiarray", "_reconstruct"),
        ("numpy._core.multiarray", "_reconstruct"),
        ("numpy", "ndarray"),
        ("numpy", "dtype"),
    }

    def find_class(self, module: str, name: str):  # noqa: D401
        if (module, name) not in self._ALLOWED:
            raise pickle.UnpicklingError(f"blocked global in pickle: {module}.{name}")
        if name == "_reconstruct":
            try:
                from numpy._core.multiarray import _reconstruct
            except ImportError:  # numpy < 2
                from numpy.core.multiarray import _reconstruct  # type: ignore[no-redef]
            return _reconstruct
        import numpy as np

        return getattr(np, name)


def safe_load_pickle(path: Path):
    with open(path, "rb") as f:
        return SafeUnpickler(f).load()


def xy_to_hold_id(x: int, y: int) -> str:
    """Scrape coordinates (x 0..10, y 0..17) -> MoonBoard position string, e.g. (5, 4) -> 'F5'."""
    if not (0 <= x < len(COLUMNS) and 0 <= y < N_ROWS):
        raise ValueError(f"hold outside the 11x18 grid: {(x, y)}")
    return f"{COLUMNS[x]}{y + 1}"


def _join(ids: list[str]) -> str:
    return ";".join(sorted(ids, key=lambda h: (int(h[1:]), h[0])))


def scrape_provenance(raw: dict) -> dict:
    """Facts about the raw file that the datasheet cites (computed, then the personal fields are dropped).

    The setter's ProfileImageUrl ends with a cache-busting .NET tick count written when the page was
    rendered, i.e. when it was scraped (server clock, time zone not stated).
    """
    setters, ticks = set(), []
    for p in raw.values():
        s = p.get("setter") or {}
        if s.get("Id"):
            setters.add(s["Id"])
        m = re.search(r"\?(\d{15,})$", s.get("ProfileImageUrl") or "")
        if m:
            ticks.append(int(m.group(1)))

    def tick_to_iso(t: int) -> str:
        return (datetime(1, 1, 1) + timedelta(microseconds=t // 10)).isoformat(timespec="minutes")

    return {
        "distinct_setters_removed": len(setters),
        "page_render_time_from_ticks": [tick_to_iso(min(ticks)), tick_to_iso(max(ticks))] if ticks else None,
    }


def load_raw_scrape() -> dict:
    return safe_load_pickle(RAW_DIR / "moonGen_scrape_2016_final")


def prepare_problems(raw: dict | None = None) -> pd.DataFrame:
    raw = load_raw_scrape() if raw is None else raw
    provenance = scrape_provenance(raw)
    rows, rejected = [], Counter()
    for pid, p in raw.items():
        try:
            start = [xy_to_hold_id(*h) for h in p["start"]]
            mid = [xy_to_hold_id(*h) for h in p["mid"]]
            end = [xy_to_hold_id(*h) for h in p["end"]]
        except (ValueError, TypeError):
            rejected["hold_outside_grid"] += 1
            continue
        all_holds = start + mid + end
        if len(set(all_holds)) != len(all_holds):
            rejected["same_hold_twice"] += 1
            continue
        if not (1 <= len(start) <= 2 and 1 <= len(end) <= 2):
            rejected["start_or_end_count_not_1_or_2"] += 1
            continue
        try:
            grade = normalize_font(p["grade"])
        except ValueError:
            rejected["unknown_grade"] += 1
            continue
        user_grade = None
        if p.get("user_grade"):
            try:
                user_grade = normalize_font(p["user_grade"])
            except ValueError:
                user_grade = None  # e.g. 6A+: outside the 2016 scale, kept as missing
        url = p.get("url") or ""
        name = url.rstrip("/").rsplit("/", 1)[-1] if url else ""
        rows.append(
            {
                "problem_id": str(pid),
                "name": name,
                "url": url,
                "grade_font_raw": p["grade"],
                "grade_font": grade,
                "grade_idx": FONT_INDEX[grade],
                "grade_v": FONT_TO_V[grade],
                "user_grade_font": user_grade or "",
                "is_benchmark": bool(p["is_benchmark"]),
                "repeats": int(p["repeats"] or 0),
                "start": _join(start),
                "mid": _join(mid),
                "end": _join(end),
                "n_start": len(start),
                "n_mid": len(mid),
                "n_end": len(end),
                "n_holds": len(all_holds),
            }
        )
    df = pd.DataFrame(rows).sort_values("problem_id", key=lambda s: s.astype(int)).reset_index(drop=True)
    df.attrs["n_raw"] = len(raw)
    df.attrs["rejected"] = dict(rejected)
    df.attrs["provenance"] = provenance
    return df


def prepare_hold_features() -> pd.DataFrame:
    """GradeNet expert hold features: 6-digit code (xlsx) and one score per hand (csv)."""
    from openpyxl import load_workbook

    wb = load_workbook(RAW_DIR / "HoldFeature2016.xlsx", read_only=True, data_only=True)
    ws = wb.worksheets[0]
    codes: dict[str, str] = {}
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i == 0 or row[0] is None:
            continue
        x, y, code = int(row[0]), int(row[1]), row[2]
        code = str(int(code)).zfill(6) if isinstance(code, (int, float)) else str(code).strip().zfill(6)
        codes[xy_to_hold_id(x, y)] = code

    def read_hand(fname: str) -> dict[str, int]:
        out = {}
        with open(RAW_DIR / fname, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if not r.get("X_coord"):
                    continue
                out[xy_to_hold_id(int(r["X_coord"]), int(r["Y_coord"]))] = int(r["Difficulties"])
        return out

    lh, rh = read_hand("HoldFeature2016LeftHand.csv"), read_hand("HoldFeature2016RightHand.csv")
    ids = sorted(set(codes) | set(lh) | set(rh), key=lambda h: (int(h[1:]), h[0]))
    rows = []
    for hid in ids:
        code = codes.get(hid, "")
        rows.append(
            {
                "hold_id": hid,
                **{f"gn_f{k}": (int(code[k]) if code else None) for k in range(6)},
                "gn_code": code,
                "gn_lh": lh.get(hid),
                "gn_rh": rh.get(hid),
            }
        )
    return pd.DataFrame(rows)


def merged_route(p: dict) -> dict[str, str]:
    """Route of a raw problem with repeated hold entries merged (first occurrence and role kept)."""
    seen: set[str] = set()
    out = {}
    for role in ("start", "mid", "end"):
        keep = []
        for h in p[role]:
            hid = xy_to_hold_id(*h)
            if hid not in seen:
                seen.add(hid)
                keep.append(hid)
        out[role] = _join(keep)
    return out


def prepare_gradenet_split(problems: pd.DataFrame, raw: dict | None = None) -> dict:
    """IDs (and labels) of the split published with GradeNet; labels are cross-checked.

    A few split problems repeat a hold entry in the raw scrape (e.g. the same top listed twice), so
    ``prepare_problems`` rejects them. Their merged routes are stored under ``extra_routes`` so the
    literature comparison can use exactly the published split.
    """
    by_id = problems.set_index("problem_id")
    out: dict = {"source": "https://github.com/jrchang612/MoonBoardRNN/tree/master/preprocessing"}
    mismatches = 0
    missing: list[str] = []
    for part, fname in (
        ("train", "training_seq_n_12_rmrp0"),
        ("dev", "dev_seq_n_12_rmrp0"),
        ("test", "test_seq_n_12_rmrp0"),
    ):
        d = safe_load_pickle(RAW_DIR / fname)
        ids = [str(k) for k in d["keys"].tolist()]
        ys = [int(v) for v in d["Y"].tolist()]
        for pid, y in zip(ids, ys):
            if pid in by_id.index:
                mismatches += GRADENET_V_CLASSES[y] != by_id.at[pid, "grade_v"]
            else:
                missing.append(pid)
        out[part] = ids
        out[f"{part}_labels_v"] = [GRADENET_V_CLASSES[y] for y in ys]
    out["label_mismatches_vs_scrape"] = int(mismatches)
    if missing and raw is None:
        raw = load_raw_scrape()
    raw_by_id = {str(k): v for k, v in (raw or {}).items()}
    out["extra_routes"] = {pid: merged_route(raw_by_id[pid]) for pid in missing}
    out["extra_routes_note"] = ("split problems rejected by prepare_problems (a hold entry repeated in the raw "
                                "scrape); repeated entries merged, first occurrence and role kept")
    return out


def prepare() -> pd.DataFrame:
    ensure_dirs()
    raw = load_raw_scrape()
    problems = prepare_problems(raw)
    problems.to_csv(PROBLEMS_CSV, index=False)
    holds = prepare_hold_features()
    holds.to_csv(HOLD_FEATURES_CSV, index=False)
    split = prepare_gradenet_split(problems, raw)
    GRADENET_SPLIT_JSON.write_text(json.dumps(split))
    stats = {
        "n_raw": problems.attrs["n_raw"],
        "n_valid": len(problems),
        "rejected": problems.attrs["rejected"],
        "n_hold_features": len(holds),
        "gradenet_split_sizes": {k: len(split[k]) for k in ("train", "dev", "test")},
        "gradenet_label_mismatches": split["label_mismatches_vs_scrape"],
        "gradenet_split_problems_with_merged_holds": {
            k: sum(pid in split["extra_routes"] for pid in split[k]) for k in ("train", "dev", "test")},
        "provenance": problems.attrs["provenance"],
    }
    (PROBLEMS_CSV.parent / "prepare_stats.json").write_text(json.dumps(stats, indent=2))
    print(f"[prepare] {json.dumps(stats)}")
    return problems


if __name__ == "__main__":
    prepare()
