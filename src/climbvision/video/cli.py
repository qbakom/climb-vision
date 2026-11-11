"""Command line tools for the video-analysis contract.

    uv run climbvision-video validate schemas/examples/video-analysis.example.json
    uv run climbvision-video finalize my_annotation.json        # sort events, recompute stats in place
    uv run climbvision-video from-csv annotation.csv --meta meta.json -o out.json
    uv run climbvision-video compare model.json manual.json     # one video
    uv run climbvision-video compare model_dir/ manual_dir/     # many videos, matched by video_id
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from climbvision.video.evaluate import compare, summarize
from climbvision.video.io import finalize, read, validate, write


def _num(s: str) -> float:
    return float(s.strip().replace(",", "."))  # Polish spreadsheets export decimal commas


def _from_csv(csv_path: Path, meta: dict) -> dict:
    """Spreadsheet template -> analysis JSON.

    Columns: t_start,t_end,limb,hold_id,event_type[,notes][,frame_start,frame_end][,occluded_frames][,confidence].
    Comma or semicolon separated (Polish locale exports use ';'). occluded_frames: "10-20 35-40".
    """
    text = Path(csv_path).read_text(encoding="utf-8-sig")
    first = text.splitlines()[0] if text else ""
    delim = ";" if first.count(";") > first.count(",") else ","
    events = []
    for r in csv.DictReader(text.splitlines(), delimiter=delim):
        if not (r.get("t_start") or "").strip():
            continue
        ev = {
            "t_start": _num(r["t_start"]),
            "t_end": _num(r.get("t_end") or r["t_start"]),
            "limb": r["limb"].strip(),
            "hold_id": (r.get("hold_id") or "").strip().upper() or None,
            "event_type": (r.get("event_type") or "contact").strip(),
        }
        for k in ("frame_start", "frame_end"):
            if (r.get(k) or "").strip():
                ev[k] = int(r[k])
        if (r.get("occluded_frames") or "").strip():
            ev["occluded_frames"] = [[int(a), int(b)] for a, b in
                                     (seg.split("-") for seg in r["occluded_frames"].split())]
        if (r.get("confidence") or "").strip():
            ev["confidence"] = _num(r["confidence"])
        if (r.get("notes") or "").strip():
            ev["notes"] = r["notes"].strip()
        events.append(ev)
    if not events:
        raise SystemExit(f"{csv_path}: no events read (header must be t_start,t_end,limb,hold_id,event_type,...)")
    return finalize({**meta, "events": events})


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("files", nargs="+")
    f = sub.add_parser("finalize")
    f.add_argument("file")
    c = sub.add_parser("from-csv")
    c.add_argument("csv")
    c.add_argument("--meta", required=True, help="JSON with schema_version, video, board, source, problem")
    c.add_argument("-o", "--out", required=True)
    m = sub.add_parser("compare")
    m.add_argument("pred")
    m.add_argument("truth")
    m.add_argument("--min-pause-s", type=float, default=2.0)
    m.add_argument("--regrip-max-gap-s", type=float, default=1.0)
    a = p.parse_args(argv)

    if a.cmd == "validate":
        bad = 0
        for fn in a.files:
            errs = validate(read(fn))
            print(f"{fn}: {'OK' if not errs else 'INVALID'}")
            for e in errs:
                print(f"  - {e}")
            bad += bool(errs)
        return 1 if bad else 0
    if a.cmd == "finalize":
        write(a.file, finalize(read(a.file)))
        print(f"{a.file}: stats recomputed")
        return 0
    if a.cmd == "from-csv":
        out = _from_csv(Path(a.csv), read(a.meta))
        errs = validate(out)
        write(a.out, out)
        print(f"{a.out}: {'OK' if not errs else 'written with errors: ' + '; '.join(errs)}")
        return 1 if errs else 0
    if a.cmd == "compare":
        from climbvision.video.aspects import AspectParams

        params = AspectParams(a.min_pause_s, a.regrip_max_gap_s)
        pp, tp = Path(a.pred), Path(a.truth)
        if pp.is_dir():
            def by_id(folder: Path) -> dict:
                out: dict = {}
                for x in sorted(folder.glob("*.json")):
                    a = read(x)
                    vid = a["video"]["video_id"]
                    if vid in out:
                        raise SystemExit(f"duplicate video_id {vid!r} in {folder}")
                    out[vid] = a
                return out

            preds, truths = by_id(pp), by_id(tp)
            common = sorted(set(preds) & set(truths))
            res = [compare(preds[k], truths[k], params) for k in common]
            out = {"videos": common, "summary": summarize(res), "per_video": dict(zip(common, res))}
        else:
            out = compare(read(pp), read(tp), params)
        print(json.dumps(out, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
