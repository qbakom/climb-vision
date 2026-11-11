"""One command from raw data to the results table.

    uv run climbvision-pipeline            # everything (CPU, about 1 h on a laptop-class CPU)
    uv run climbvision-pipeline --fast     # smoke run: fewer epochs/seeds (numbers are NOT the reported ones)
    uv run climbvision-pipeline --stages final,literature,errors,report   # resume from saved results

The split stage never regenerates the frozen test set: it recomputes it and checks the sha256.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import time
from pathlib import Path

import numpy as np

STAGES = ["download", "prepare", "split", "datastats", "threshold", "ladder", "hypothesis", "attributes", "select",
          "final", "literature", "errors", "report"]


def run(stages: list[str], fast: bool = False) -> None:
    if fast:  # must happen before climbvision.config is imported anywhere
        root = Path(__file__).resolve().parents[2]
        os.environ.setdefault("CLIMBVISION_RESULTS_DIR", str(root / "results" / "smoke"))
        os.environ.setdefault("CLIMBVISION_MODELS_DIR", str(root / "results" / "smoke" / "models"))
    from climbvision.config import RESULTS_DIR
    from climbvision.experiments import stages as S

    def _load(rel: str) -> dict:
        return json.loads((RESULTS_DIR / rel).read_text(encoding="utf-8"))

    random.seed(0)
    np.random.seed(0)
    if fast:
        print(f"[fast] smoke run: results -> {RESULTS_DIR}; the test set is NOT used (validation stands in)")

    t0 = time.time()
    for st in stages:
        t = time.time()
        print(f"\n===== stage: {st} =====", flush=True)
        if st == "download":
            from climbvision.data.download import download

            download()
        elif st == "prepare":
            from climbvision.data.prepare import prepare

            prepare()
        elif st == "split":
            from climbvision.data import split

            split.run()
        elif st == "datastats":
            from climbvision.data import stats

            stats.write()
        elif st == "threshold":
            S.stage_threshold(fast)
        elif st == "ladder":
            S.stage_ladder(_load("threshold/threshold_metrics.json")["chosen_t_train"], fast)
        elif st == "hypothesis":
            S.stage_hypothesis(_load("ladder/val_metrics.json"), fast)
        elif st == "attributes":
            S.stage_attributes(_load("ladder/val_metrics.json"), fast)
        elif st == "select":
            S.stage_select(_load("threshold/threshold_metrics.json"), _load("ladder/val_metrics.json"),
                           _load("hypothesis/hypothesis.json"))
        elif st == "final":
            S.stage_final(_load("selection.json"), fast)
        elif st == "literature":
            S.stage_literature(_load("selection.json"), fast)
        elif st == "errors":
            S.stage_errors(_load("selection.json"))
        elif st == "report":
            from climbvision.experiments.report import write_report

            write_report()
        else:
            raise SystemExit(f"unknown stage {st!r}; known: {STAGES}")
        print(f"===== {st} done in {time.time() - t:.0f}s =====", flush=True)
    print(f"\nall stages done in {time.time() - t0:.0f}s")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--stages", default=",".join(STAGES), help="comma-separated subset of: " + ",".join(STAGES))
    p.add_argument("--from", dest="from_stage", default=None, help="run this stage and every later one")
    p.add_argument("--fast", action="store_true", help="smoke run with tiny training budgets")
    a = p.parse_args(argv)
    stages = a.stages.split(",")
    if a.from_stage:
        stages = STAGES[STAGES.index(a.from_stage):]
    run(stages, fast=a.fast)


if __name__ == "__main__":
    main()
