"""Duplicate grouping and the fixed train/validation/test split.

Protocol (frozen before the first model was trained):
1. Group problems that use the same set of holds, ignoring names and roles
   ("same holds under a different name" = exact or near duplicate).
2. Keep one representative per group: most repeats, then benchmark, then oldest ID.
   Every member of a group gets the side of its representative, so a group never crosses the split.
3. Stratify representatives by (Font grade, repeat bucket) and take 15% per stratum as test,
   then 15% of the rest as validation. Order inside a stratum is sha256(seed:id), which is
   stable across numpy/scikit-learn versions and operating systems.
4. Write the ID lists and their sha256 to results/split/. If a manifest exists, the split is
   recomputed and must match it byte for byte (it is never silently regenerated).
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone

import pandas as pd

from climbvision.config import (
    PROBLEMS_CSV,
    RAW_DIR,
    REPEAT_BUCKETS,
    ROOT,
    SEED,
    SPLIT_DIR,
    TEST_FRACTION,
    VAL_FRACTION,
    ensure_dirs,
)

MANIFEST = SPLIT_DIR / "split_manifest.json"


def repeat_bucket(repeats: int) -> int:
    b = 0
    for i, edge in enumerate(REPEAT_BUCKETS):
        if repeats >= edge:
            b = i
    return b


def hold_key(row: pd.Series) -> str:
    holds = [h for col in ("start", "mid", "end") for h in str(row[col]).split(";") if h and h != "nan"]
    return ";".join(sorted(holds))


def role_key(row: pd.Series) -> str:
    items = [
        f"{h}:{role}"
        for role in ("start", "mid", "end")
        for h in str(row[role]).split(";")
        if h and h != "nan"
    ]
    return ";".join(sorted(items))


def _order_key(pid: str, salt: str) -> str:
    return hashlib.sha256(f"{SEED}:{salt}:{pid}".encode()).hexdigest()


def _stratified_take(df: pd.DataFrame, fraction: float, salt: str) -> set[str]:
    taken: set[str] = set()
    for _, g in df.groupby(["grade_font", "rbucket"], sort=True):
        ids = sorted(g["problem_id"], key=lambda p: _order_key(p, salt))
        k = int(round(len(ids) * fraction))
        taken.update(ids[:k])
    return taken


def group_duplicates(problems: pd.DataFrame) -> pd.DataFrame:
    df = problems.copy()
    df["hold_key"] = df.apply(hold_key, axis=1)
    df["role_key"] = df.apply(role_key, axis=1)
    df["pid_int"] = df["problem_id"].astype(int)
    df = df.sort_values(["hold_key", "repeats", "is_benchmark", "pid_int"], ascending=[True, False, False, True])
    df["group_id"] = df.groupby("hold_key", sort=False).ngroup()
    df["group_size"] = df.groupby("hold_key")["problem_id"].transform("size")
    df["is_representative"] = ~df.duplicated("hold_key", keep="first")
    rep = df[df["is_representative"]].set_index("hold_key")
    df["representative_id"] = df["hold_key"].map(rep["problem_id"])
    df["exact_duplicate_of_rep"] = (~df["is_representative"]) & (
        df["role_key"] == df["hold_key"].map(rep["role_key"])
    )
    return df.drop(columns=["pid_int"]).sort_values("problem_id", key=lambda s: s.astype(int))


def make_split(problems: pd.DataFrame) -> pd.DataFrame:
    df = group_duplicates(problems)
    df["rbucket"] = df["repeats"].map(repeat_bucket)
    reps = df[df["is_representative"]]
    test = _stratified_take(reps, TEST_FRACTION, "test")
    rest = reps[~reps["problem_id"].isin(test)]
    val = _stratified_take(rest, VAL_FRACTION, "val")
    side_of_rep = {pid: ("test" if pid in test else "val" if pid in val else "train") for pid in reps["problem_id"]}
    df["side"] = df["representative_id"].map(side_of_rep)
    return df


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _git_commit() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:  # noqa: BLE001 - not a git checkout
        return None


def _file_sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_split(df: pd.DataFrame, force: bool = False) -> dict:
    ensure_dirs()
    texts = {}
    for side in ("train", "val", "test"):
        ids = sorted(df[(df["side"] == side) & df["is_representative"]]["problem_id"], key=int)
        texts[side] = "\n".join(ids) + "\n"
    dups = df[~df["is_representative"]][
        ["problem_id", "representative_id", "exact_duplicate_of_rep", "grade_font", "repeats", "side"]
    ]
    rep_grade = df.set_index("problem_id")["grade_font"]
    dups = dups.assign(representative_grade=dups["representative_id"].map(rep_grade))
    hashes = {side: _sha256_text(t) for side, t in texts.items()}

    if MANIFEST.exists() and not force:
        old = json.loads(MANIFEST.read_text())
        if old["sha256"] != hashes:
            raise SystemExit(
                "Recomputed split differs from results/split/split_manifest.json. The test set is frozen; "
                "investigate (changed data or code?) instead of overwriting. Use --force only to create a NEW protocol."
            )
        print("[split] recomputed split matches the frozen manifest (sha256 identical)")
        return old

    for side, t in texts.items():
        (SPLIT_DIR / f"{side}_ids.txt").write_text(t)
    (SPLIT_DIR / "test_ids.sha256").write_text(f"{hashes['test']}  test_ids.txt\n")
    dups.to_csv(SPLIT_DIR / "duplicates.csv", index=False)

    reps = df[df["is_representative"]]
    by_grade = (
        reps.groupby(["grade_font", "side"]).size().unstack(fill_value=0).reindex(columns=["train", "val", "test"])
    )
    groups_multi = df[df["group_size"] > 1]
    disagree = (
        groups_multi.groupby("group_id")["grade_font"].nunique().gt(1).sum() if len(groups_multi) else 0
    )
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_commit_at_creation": _git_commit(),
        "protocol": {
            "seed": SEED,
            "test_fraction": TEST_FRACTION,
            "val_fraction_of_rest": VAL_FRACTION,
            "strata": "grade_font x repeat bucket (edges %s)" % (list(REPEAT_BUCKETS),),
            "order_within_stratum": "sha256(f'{seed}:{salt}:{problem_id}'), salt in {test, val}",
            "duplicate_rule": "same set of holds ignoring roles and names -> one group; representative = "
            "max repeats, then benchmark, then lowest problem_id; group members share the representative's side",
            "quality_filter": "applied AFTER the split (min repeats threshold), on every side",
        },
        "inputs": {
            "problems_csv_sha256": _file_sha256(PROBLEMS_CSV),
            "raw_scrape_sha256": _file_sha256(RAW_DIR / "moonGen_scrape_2016_final"),
        },
        "counts": {
            "problems_valid": int(len(df)),
            "representatives": int(df["is_representative"].sum()),
            "removed_duplicates": int((~df["is_representative"]).sum()),
            "removed_exact_duplicates": int(df["exact_duplicate_of_rep"].sum()),
            "duplicate_groups": int(df.loc[df["group_size"] > 1, "group_id"].nunique()),
            "duplicate_groups_with_grade_disagreement": int(disagree),
            "per_side": {s: int(((df["side"] == s) & df["is_representative"]).sum()) for s in ("train", "val", "test")},
            "per_grade_and_side": {g: {k: int(v) for k, v in r.items()} for g, r in by_grade.iterrows()},
        },
        "sha256": hashes,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2))
    print(f"[split] wrote {SPLIT_DIR} :: {json.dumps(manifest['counts']['per_side'])}")
    return manifest


def load_split_table() -> pd.DataFrame:
    """Problems joined with their split side (representatives only)."""
    problems = pd.read_csv(PROBLEMS_CSV, dtype={"problem_id": str, "user_grade_font": str}, keep_default_na=False)
    side = {}
    for s in ("train", "val", "test"):
        for pid in (SPLIT_DIR / f"{s}_ids.txt").read_text().split():
            side[pid] = s
    problems = problems[problems["problem_id"].isin(side)].copy()
    problems["side"] = problems["problem_id"].map(side)
    return problems.reset_index(drop=True)


def run(force: bool = False) -> dict:
    problems = pd.read_csv(PROBLEMS_CSV, dtype={"problem_id": str, "user_grade_font": str}, keep_default_na=False)
    df = make_split(problems)
    return write_split(df, force=force)


if __name__ == "__main__":
    run(force="--force" in sys.argv)
