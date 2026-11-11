"""Common model interface and ordinal helpers."""

from __future__ import annotations

import numpy as np

from climbvision.board import Board
from climbvision.route import Route


def cumulative_to_class_proba(p_gt: np.ndarray) -> np.ndarray:
    """P(y > k) for k = 0..K-2  ->  P(y = k) for k = 0..K-1 (monotonicity enforced)."""
    p_gt = np.clip(p_gt, 0.0, 1.0)
    p_gt = np.minimum.accumulate(p_gt, axis=1)  # P(y>k) must not increase with k
    n, km1 = p_gt.shape
    proba = np.empty((n, km1 + 1))
    proba[:, 0] = 1.0 - p_gt[:, 0]
    proba[:, 1:-1] = p_gt[:, :-1] - p_gt[:, 1:]
    proba[:, -1] = p_gt[:, -1]
    proba = np.clip(proba, 0.0, None)
    return proba / proba.sum(axis=1, keepdims=True)


def median_decode(proba: np.ndarray) -> np.ndarray:
    """Median of the predictive distribution (minimises expected absolute error)."""
    cdf = np.cumsum(proba, axis=1)
    return (cdf < 0.5).sum(axis=1)


class GradeModel:
    """Interface: routes -> probabilities over K ordered classes."""

    name: str = "model"
    ordinal: bool = False

    def __init__(self, n_classes: int):
        self.n_classes = n_classes

    def fit(self, routes: list[Route], y: np.ndarray, board: Board) -> "GradeModel":
        raise NotImplementedError

    def predict_proba(self, routes: list[Route], board: Board) -> np.ndarray:
        raise NotImplementedError

    def predict(self, routes: list[Route], board: Board) -> np.ndarray:
        proba = self.predict_proba(routes, board)
        return median_decode(proba) if self.ordinal else proba.argmax(axis=1)

    def describe(self) -> dict:
        return {"name": self.name, "ordinal": self.ordinal}
