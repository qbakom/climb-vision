"""Paths, seeds and fixed protocol constants shared by the whole pipeline."""

from __future__ import annotations

import os
from pathlib import Path

# Repository root (src layout: <root>/src/climbvision/config.py). Override with CLIMBVISION_ROOT
# when the package is installed somewhere else and the repo lives elsewhere.
ROOT = Path(os.environ.get("CLIMBVISION_ROOT", Path(__file__).resolve().parents[2]))

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
# Smoke runs (`climbvision-pipeline --fast`) redirect results and models to results/smoke/ so they can
# never overwrite the reported numbers or the shipped model. The frozen split always stays in results/split.
RESULTS_DIR = Path(os.environ.get("CLIMBVISION_RESULTS_DIR", ROOT / "results"))
SPLIT_DIR = ROOT / "results" / "split"
MODELS_DIR = Path(os.environ.get("CLIMBVISION_MODELS_DIR", ROOT / "models"))
BOARD_PATH = ROOT / "board" / "moonboard2016.json"

PROBLEMS_CSV = PROCESSED_DIR / "problems.csv"
GRADENET_SPLIT_JSON = PROCESSED_DIR / "gradenet_split.json"
HOLD_FEATURES_CSV = PROCESSED_DIR / "gradenet_hold_features.csv"

# Fixed protocol constants. Changing any of them changes the held-out test set, which is
# forbidden after the first model was trained (see results/split/split_manifest.json).
SEED = 2026
TEST_FRACTION = 0.15
VAL_FRACTION = 0.15  # fraction of the non-test part used as the validation set

# Repeat-count buckets used as a second stratification key so that every quality threshold
# keeps a similar train/val/test proportion.
REPEAT_BUCKETS = (0, 1, 5, 20)  # [0], [1,4], [5,19], [20, inf)


def ensure_dirs() -> None:
    for d in (RAW_DIR, PROCESSED_DIR, RESULTS_DIR, SPLIT_DIR, MODELS_DIR):
        d.mkdir(parents=True, exist_ok=True)
