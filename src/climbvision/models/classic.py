"""Ladder rungs 1-3: prior baselines, logistic regression on simple features, gradient boosting."""

from __future__ import annotations

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from climbvision.board import Board
from climbvision.features import attribute_aggregates, attribute_group_columns, geometric_matrix, onehot_matrix
from climbvision.models.base import GradeModel, cumulative_to_class_proba
from climbvision.route import Route


class PriorModel(GradeModel):
    """Rung 1: majority class or median grade of the training set (ignores the route)."""

    def __init__(self, n_classes: int, kind: str = "majority"):
        super().__init__(n_classes)
        self.kind = kind
        self.name = f"prior_{kind}"

    def fit(self, routes, y, board):
        counts = np.bincount(y, minlength=self.n_classes).astype(float)
        self.prior_ = counts / counts.sum()
        self.point_ = int(np.argmax(counts)) if self.kind == "majority" else int(np.searchsorted(np.cumsum(self.prior_), 0.5))
        return self

    def predict_proba(self, routes, board):
        return np.tile(self.prior_, (len(routes), 1))

    def predict(self, routes, board):
        return np.full(len(routes), self.point_, dtype=int)

    def describe(self):
        return {"name": self.name, "ordinal": False, "point_prediction": self.point_}


def build_features(routes: list[Route], board: Board, spec: str) -> np.ndarray:
    """spec: '+'-joined subset of {geom, onehot, attr, attr:<group>} (groups: features.ATTRIBUTE_GROUPS)."""
    blocks = []
    for part in spec.split("+"):
        if part == "geom":
            blocks.append(geometric_matrix(routes, board))
        elif part == "onehot":
            blocks.append(onehot_matrix(routes, board))
        elif part == "attr":
            blocks.append(attribute_aggregates(routes, board)[0])
        elif part.startswith("attr:"):
            X, names = attribute_aggregates(routes, board)
            blocks.append(X[:, attribute_group_columns(names, part.split(":", 1)[1])])
        else:
            raise ValueError(f"unknown feature block {part!r}")
    return np.hstack(blocks).astype(np.float32)


class _HGBWithHoldout:
    """HistGradientBoostingClassifier with early stopping on our own random 10% holdout.

    scikit-learn's built-in validation split is stratified and fails when a grade has a single
    training example (e.g. 8B+ at high repeat thresholds); a seeded random holdout avoids that.
    """

    def __init__(self, **params):
        self.params = params

    def fit(self, X, y):
        rng = np.random.default_rng(self.params.get("random_state", 0))
        perm = rng.permutation(len(y))
        n_val = max(1, int(0.1 * len(y)))
        val_idx, tr_idx = perm[:n_val], perm[n_val:]
        present = set(np.unique(y[tr_idx]).tolist())
        keep = np.array([y[i] in present for i in val_idx])
        tr_idx = np.concatenate([tr_idx, val_idx[~keep]])  # unseen classes go back to training
        val_idx = val_idx[keep]
        self.clf_ = HistGradientBoostingClassifier(
            early_stopping=True, validation_fraction=None, n_iter_no_change=30, **self.params
        )
        self.clf_.fit(X[tr_idx], y[tr_idx], X_val=X[val_idx], y_val=y[val_idx])
        self.classes_ = self.clf_.classes_
        return self

    def predict_proba(self, X):
        return self.clf_.predict_proba(X)


class _FrankHall:
    """Ordinal regression by K-1 binary classifiers P(y > k) (Frank & Hall, 2001)."""

    def __init__(self, make_clf, n_classes: int):
        self.make_clf, self.n_classes = make_clf, n_classes

    def fit(self, X, y):
        self.models_ = []
        for k in range(self.n_classes - 1):
            t = (y > k).astype(int)
            if t.min() == t.max():
                self.models_.append(float(t[0]))  # constant probability
            else:
                self.models_.append(self.make_clf().fit(X, t))
        return self

    def predict_proba(self, X):
        cols = []
        for m in self.models_:
            cols.append(np.full(len(X), m) if isinstance(m, float) else m.predict_proba(X)[:, 1])
        return cumulative_to_class_proba(np.column_stack(cols))


class SklearnModel(GradeModel):
    """Rungs 2-3: any scikit-learn classifier on a feature spec, as classifier or Frank-Hall ordinal."""

    def __init__(self, n_classes: int, family: str, features: str, ordinal: bool = False, **params):
        super().__init__(n_classes)
        self.family, self.features, self.ordinal, self.params = family, features, ordinal, params
        self.name = f"{family}[{features}]{'-ordinal' if ordinal else ''}"

    def _make(self):
        if self.family == "logreg":
            return make_pipeline(
                StandardScaler(), LogisticRegression(C=self.params.get("C", 1.0), max_iter=3000)
            )
        if self.family == "hgb":
            return _HGBWithHoldout(
                learning_rate=self.params.get("learning_rate", 0.08),
                max_iter=self.params.get("max_iter", 400),
                max_leaf_nodes=self.params.get("max_leaf_nodes", 31),
                min_samples_leaf=self.params.get("min_samples_leaf", 20),
                l2_regularization=self.params.get("l2_regularization", 1.0),
                random_state=self.params.get("random_state", 0),
            )
        raise ValueError(self.family)

    def fit(self, routes, y, board):
        X = build_features(routes, board, self.features)
        if self.ordinal:
            self.model_ = _FrankHall(self._make, self.n_classes).fit(X, y)
        else:
            self.model_ = self._make().fit(X, y)
        return self

    def predict_proba(self, routes, board):
        X = build_features(routes, board, self.features)
        if self.ordinal:
            return self.model_.predict_proba(X)
        p = self.model_.predict_proba(X)
        classes = self.model_.classes_ if hasattr(self.model_, "classes_") else self.model_[-1].classes_
        full = np.zeros((len(routes), self.n_classes))
        full[:, classes] = p
        return full

    def describe(self):
        return {"name": self.name, "family": self.family, "features": self.features,
                "ordinal": self.ordinal, "params": self.params}
