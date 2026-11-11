"""Dataset statistics for the datasheet (data/README.md) -> results/data/data_stats.json."""

from __future__ import annotations

import json

import pandas as pd

from climbvision.config import PROCESSED_DIR, RAW_DIR, RESULTS_DIR
from climbvision.data.split import load_split_table
from climbvision.grades import FONT_GRADES

THRESHOLDS = [0, 1, 2, 3, 5, 10, 20, 50, 100]


def compute() -> dict:
    prep = json.loads((PROCESSED_DIR / "prepare_stats.json").read_text())
    manifest = json.loads((RAW_DIR / "download_manifest.json").read_text())
    split = json.loads((RESULTS_DIR.parent / "results" / "split" / "split_manifest.json").read_text()) \
        if not (RESULTS_DIR / "split" / "split_manifest.json").exists() \
        else json.loads((RESULTS_DIR / "split" / "split_manifest.json").read_text())
    df = load_split_table()
    all_valid = pd.read_csv(PROCESSED_DIR / "problems.csv", dtype={"problem_id": str}, keep_default_na=False)

    def grade_counts(d: pd.DataFrame) -> dict:
        vc = d["grade_font"].value_counts()
        return {g: int(vc.get(g, 0)) for g in FONT_GRADES}

    out = {
        "download": {"first_downloaded_utc": manifest["first_downloaded_utc"], "source_repo": manifest["source_repo"],
                     "source_commit": manifest["source_commit"]},
        "raw_problems": prep["n_raw"],
        "valid_problems": prep["n_valid"],
        "rejected": prep["rejected"],
        "raw_provenance": prep.get("provenance"),
        "duplicates": {k: split["counts"][k] for k in ("removed_duplicates", "removed_exact_duplicates",
                                                         "duplicate_groups", "duplicate_groups_with_grade_disagreement")},
        "after_dedup": int(len(df)),
        "grade_raw_counts": {k: int(v) for k, v in all_valid["grade_font_raw"].value_counts().sort_index().items()},
        "with_user_grade": int((df["user_grade_font"] != "").sum()),
        "benchmarks": int(df["is_benchmark"].sum()),
        "repeats_quantiles": {str(q): float(df["repeats"].quantile(q)) for q in (0.25, 0.5, 0.75, 0.9, 0.99)},
        "by_threshold": [],
        "grade_distribution": {"after_dedup": grade_counts(df), "repeats_ge_5": grade_counts(df[df["repeats"] >= 5])},
        "holds_per_problem": {str(k): int(v) for k, v in df["n_holds"].value_counts().sort_index().items()},
    }
    for t in THRESHOLDS:
        d = df[df["repeats"] >= t]
        out["by_threshold"].append({
            "min_repeats": t, "n": int(len(d)),
            "per_side": {s: int((d["side"] == s).sum()) for s in ("train", "val", "test")},
            "benchmarks": int(d["is_benchmark"].sum()),
        })
    return out


def write() -> dict:
    out = compute()
    p = RESULTS_DIR / "data" / "data_stats.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=2) + "\n")
    print(f"[datastats] wrote {p}")
    return out


if __name__ == "__main__":
    write()
