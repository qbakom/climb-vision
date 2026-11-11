"""Evaluation metrics for ordinal grade prediction."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score

from climbvision.grades import FONT_GRADES, FONT_TO_V, V_INDEX

_FONT_TO_VIDX = np.array([V_INDEX[FONT_TO_V[g]] for g in FONT_GRADES])


def _core(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    err = np.abs(y_true - y_pred)
    return {
        "n": int(len(y_true)),
        "exact_acc": float(np.mean(err == 0)) if len(err) else float("nan"),
        "within1_acc": float(np.mean(err <= 1)) if len(err) else float("nan"),
        "mae": float(np.mean(err)) if len(err) else float("nan"),
        # macro-F1 over the union of labels present in y_true and y_pred (scikit-learn default)
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)) if len(err) else float("nan"),
    }


def evaluate(y_true_font: np.ndarray, y_pred_font: np.ndarray, with_confusion: bool = True) -> dict:
    """Metrics on the Font scale (13 classes) and on the V scale (literature comparison)."""
    y_true_font = np.asarray(y_true_font, dtype=int)
    y_pred_font = np.asarray(y_pred_font, dtype=int)
    out = {"font": _core(y_true_font, y_pred_font)}
    yt_v, yp_v = _FONT_TO_VIDX[y_true_font], _FONT_TO_VIDX[y_pred_font]
    out["v"] = _core(yt_v, yp_v)
    out["mean_signed_error_font"] = float(np.mean(y_pred_font - y_true_font)) if len(y_true_font) else float("nan")
    if with_confusion:
        out["confusion_font"] = {
            "labels": list(FONT_GRADES),
            "matrix": confusion_matrix(y_true_font, y_pred_font, labels=list(range(len(FONT_GRADES)))).tolist(),
        }
    return out


def evaluate_v_classes(y_true_v: np.ndarray, y_pred_v: np.ndarray, labels: list[str]) -> dict:
    """Metrics directly on V-scale class indices (used for the GradeNet/PointGrade split)."""
    y_true_v = np.asarray(y_true_v, dtype=int)
    y_pred_v = np.asarray(y_pred_v, dtype=int)
    out = {"v": _core(y_true_v, y_pred_v)}
    out["confusion_v"] = {
        "labels": labels,
        "matrix": confusion_matrix(y_true_v, y_pred_v, labels=list(range(len(labels)))).tolist(),
    }
    return out


def bootstrap_diff(
    y_true: np.ndarray, pred_a: np.ndarray, pred_b: np.ndarray, n_boot: int = 2000, seed: int = 0
) -> dict:
    """Paired bootstrap of (B - A) for exact accuracy, +-1 accuracy and MAE (Font scale)."""
    rng = np.random.default_rng(seed)
    y_true, pred_a, pred_b = (np.asarray(a, dtype=int) for a in (y_true, pred_a, pred_b))
    n = len(y_true)
    ea, eb = np.abs(pred_a - y_true), np.abs(pred_b - y_true)
    stats = {
        "exact_acc": ((eb == 0).astype(float) - (ea == 0).astype(float)),
        "within1_acc": ((eb <= 1).astype(float) - (ea <= 1).astype(float)),
        "mae": (eb - ea).astype(float),
    }
    out = {}
    idx = rng.integers(0, n, size=(n_boot, n))
    for k, d in stats.items():
        boots = d[idx].mean(axis=1)
        out[k] = {
            "diff": float(d.mean()),
            "ci95": [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))],
            # share of bootstrap samples where B is NOT better than A (one-sided)
            "p_not_better": float(np.mean(boots <= 0) if k != "mae" else np.mean(boots >= 0)),
        }
    return out
