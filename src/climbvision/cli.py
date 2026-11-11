"""Command line grader.

Examples
    uv run climbvision-predict "F5:s G2:s D7 F11 I14 D18:t"
    uv run climbvision-predict --start F5 G2 --middle D7 F11 I14 --top D18 --json
    uv run climbvision-predict --problem-id 19220        # a route from the downloaded dataset
Roles: s = start, t = top (finish), no suffix = middle. Hold IDs follow board/moonboard2016.json.
"""

from __future__ import annotations

import argparse
import json
import sys

from climbvision.route import Route


def _route_from_dataset(problem_id: str) -> tuple[Route, dict]:
    import pandas as pd

    from climbvision.config import PROBLEMS_CSV
    from climbvision.features import route_from_row

    df = pd.read_csv(PROBLEMS_CSV, dtype={"problem_id": str}, keep_default_na=False)
    row = df[df["problem_id"] == problem_id]
    if row.empty:
        raise SystemExit(f"problem {problem_id} not found in {PROBLEMS_CSV}")
    r = row.iloc[0]
    return route_from_row(r), {"name": r["name"], "grade": r["grade_font"], "repeats": int(r["repeats"]),
                               "benchmark": bool(r["is_benchmark"])}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("holds", nargs="?", help='e.g. "F5:s G2:s D7 F11 I14 D18:t"')
    p.add_argument("--start", nargs="+", default=[])
    p.add_argument("--middle", nargs="+", default=[])
    p.add_argument("--top", nargs="+", default=[])
    p.add_argument("--problem-id", help="take the holds of a problem from data/processed/problems.csv")
    p.add_argument("--json", action="store_true", help="print the full prediction as JSON")
    a = p.parse_args(argv)

    info = None
    if a.problem_id:
        route, info = _route_from_dataset(a.problem_id)
    elif a.holds:
        route = Route.parse(a.holds)
    elif a.start:
        route = Route(tuple(a.start), tuple(a.middle), tuple(a.top))
    else:
        p.print_help()
        return 2

    from climbvision.predict import predict

    try:
        pred = predict(route)
    except (ValueError, FileNotFoundError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if a.json:
        d = pred.to_dict()
        d["route"] = {"start": route.start, "middle": route.middle, "top": route.top}
        if info:
            d["dataset"] = info
        print(json.dumps(d, indent=2, ensure_ascii=False))
        return 0
    print(f"route: start={' '.join(route.start)} | middle={' '.join(route.middle)} | top={' '.join(route.top)}")
    if info:
        print(f"dataset: {info['name']} graded {info['grade']} ({info['repeats']} repeats, benchmark={info['benchmark']})")
    print(f"predicted grade: {pred.grade} ({pred.grade_v})   model: {pred.model}")
    for g, pr in pred.top_k(5):
        print(f"  {g:>4} {pr:6.1%} {'#' * int(round(pr * 40))}")
    for w in pred.warnings:
        print(f"warning: {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
