"""Load, validate and finalise video-analysis JSON files."""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

from climbvision.board import load_board
from climbvision.config import ROOT
from climbvision.video.aspects import AspectParams, compute_stats

SCHEMA_PATH = ROOT / "schemas" / "video-analysis.schema.json"


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate(analysis: dict) -> list[str]:
    """JSON-Schema errors plus semantic checks; an empty list means the file is valid."""
    errs = [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}"
            for e in Draft202012Validator(load_schema()).iter_errors(analysis)]
    if errs:
        return errs
    board = load_board()
    if analysis["board"]["board_id"] != board.name:
        errs.append(f"board_id {analysis['board']['board_id']} != {board.name}")
    prev = -1.0
    dur = analysis["video"]["duration_s"]
    for i, e in enumerate(analysis["events"]):
        if e["t_end"] < e["t_start"]:
            errs.append(f"events/{i}: t_end < t_start")
        if e["t_start"] < prev:
            errs.append(f"events/{i}: events must be sorted by t_start")
        prev = e["t_start"]
        if e["t_end"] > dur + 1e-6:
            errs.append(f"events/{i}: t_end beyond video duration")
        if e["hold_id"] is not None and e["hold_id"] not in board:
            errs.append(f"events/{i}: hold {e['hold_id']} is not on the board map")
        if e["event_type"] == "contact" and e["hold_id"] is None and e["limb"] in ("left_hand", "right_hand"):
            errs.append(f"events/{i}: a hand contact needs a hold_id (feet may use null = kickboard/wall)")
    expected = compute_stats(analysis)
    if analysis["stats"] != expected:
        errs.append("stats differ from compute_stats(events); regenerate with `climbvision-video finalize`")
    return errs


def finalize(analysis: dict, params: AspectParams | None = None) -> dict:
    """Sort events, number them and (re)compute stats."""
    a = dict(analysis)
    a["events"] = sorted(a.get("events", []), key=lambda e: (e["t_start"], e["t_end"], e["limb"]))
    for i, e in enumerate(a["events"]):
        e["event_id"] = i
    a["stats"] = compute_stats(a, params)
    return a


def read(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path: str | Path, analysis: dict) -> None:
    Path(path).write_text(json.dumps(analysis, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
