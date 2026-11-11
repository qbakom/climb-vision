"""Shared helpers for experiments: data subsets, fitting, evaluation, result files and plots."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from climbvision.board import Board, load_board
from climbvision.config import RESULTS_DIR
from climbvision.data.split import load_split_table
from climbvision.features import routes_from_df
from climbvision.grades import FONT_GRADES
from climbvision.metrics import evaluate
from climbvision.models.base import GradeModel


def load_data() -> tuple[pd.DataFrame, Board]:
    return load_split_table(), load_board()


def subset(df: pd.DataFrame, sides: tuple[str, ...], min_repeats: int, benchmark: bool | None = None) -> pd.DataFrame:
    m = df["side"].isin(sides) & (df["repeats"] >= min_repeats)
    if benchmark is not None:
        m &= df["is_benchmark"] == benchmark
    return df[m]


@dataclass
class FitResult:
    model: GradeModel
    seconds: float
    metrics: dict = field(default_factory=dict)
    predictions: dict = field(default_factory=dict)  # eval name -> (ids, y_true, y_pred, proba)


def fit_and_eval(model: GradeModel, train: pd.DataFrame, evals: dict[str, pd.DataFrame], board: Board,
                 label_col: str = "grade_idx", keep_predictions: bool = False) -> FitResult:
    t0 = time.time()
    model.fit(routes_from_df(train), train[label_col].to_numpy(), board)
    secs = time.time() - t0
    res = FitResult(model=model, seconds=secs)
    for name, df in evals.items():
        if len(df) == 0:
            continue
        routes = routes_from_df(df)
        proba = model.predict_proba(routes, board)
        pred = model.predict(routes, board)
        res.metrics[name] = evaluate(df[label_col].to_numpy(), pred)
        if keep_predictions:
            res.predictions[name] = (df["problem_id"].to_numpy(), df[label_col].to_numpy(), pred, proba)
    print(f"  [{model.name}] fit {secs:.0f}s :: " + ", ".join(
        f"{k}: exact={v['font']['exact_acc']:.3f} w1={v['font']['within1_acc']:.3f} mae={v['font']['mae']:.3f}"
        for k, v in res.metrics.items()), flush=True)
    return res


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=_json_default) + "\n", encoding="utf-8")


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def pct(x: float) -> str:
    return "-" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:.1f}%"


def metrics_row(name: str, m: dict) -> str:
    f, v = m["font"], m["v"]
    return (f"| {name} | {f['n']} | {pct(f['exact_acc'])} | {pct(f['within1_acc'])} | {f['mae']:.3f} | "
            f"{f['macro_f1']:.3f} | {pct(v['exact_acc'])} | {pct(v['within1_acc'])} |")


METRICS_HEADER = (
    "| model | n | exact (Font) | ±1 (Font) | MAE (Font grades) | macro-F1 (Font) | exact (V) | ±1 (V) |\n"
    "|---|---|---|---|---|---|---|---|"
)


def plot_confusion(matrix: list[list[int]], labels: list[str], title: str, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cm = np.asarray(matrix, dtype=float)
    keep = (cm.sum(axis=0) + cm.sum(axis=1)) > 0
    cm, labels = cm[np.ix_(keep, keep)], [l for l, k in zip(labels, keep) if k]
    norm = cm / np.clip(cm.sum(axis=1, keepdims=True), 1, None)
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    ax.set_xticks(range(len(labels)), labels, rotation=45)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xlabel("predicted")
    ax.set_ylabel("true")
    for i in range(len(labels)):
        for j in range(len(labels)):
            if cm[i, j] > 0:
                ax.text(j, i, int(cm[i, j]), ha="center", va="center", fontsize=7,
                        color="white" if norm[i, j] > 0.5 else "black")
    ax.set_title(title, fontsize=10)
    fig.colorbar(im, ax=ax, fraction=0.046, label="row-normalised")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    plt.close(fig)


FONT_LABELS = list(FONT_GRADES)
RESULTS = RESULTS_DIR
