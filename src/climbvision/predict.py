"""Inference API used by the web app and the future route generator.

    from climbvision.predict import predict
    from climbvision.route import Route

    pred = predict(Route(start=("F5", "G2"), middle=("D7", "F11", "I14"), top=("D18",)))
    pred.grade, pred.grade_v, pred.probabilities

The model is loaded once from models/ (override with the CLIMBVISION_MODEL_DIR env variable).
"""

from __future__ import annotations

import json
import os
import pickle
from functools import lru_cache
from pathlib import Path

import numpy as np

from climbvision.board import Board, load_board
from climbvision.config import MODELS_DIR
from climbvision.grades import FONT_GRADES, FONT_TO_V
from climbvision.models.base import median_decode
from climbvision.route import GradePrediction, Route


class LoadedModel:
    def __init__(self, model_dir: Path):
        card_path = model_dir / "model_card.json"
        if not card_path.exists():
            raise FileNotFoundError(
                f"{card_path} not found. Run `uv run climbvision-pipeline` (or at least the 'final' stage) first."
            )
        self.card = json.loads(card_path.read_text(encoding="utf-8"))
        artifact = model_dir / self.card["artifact"]
        if artifact.suffix == ".pt":
            from climbvision.models.setnet import SetNetModel

            self.model, blob = SetNetModel.load(str(artifact))
            self.classes = blob["class_names"]
            board_ids = blob["board_ids"]
        else:  # scikit-learn model saved by our own pipeline (trusted local artifact)
            with open(artifact, "rb") as f:
                self.model = pickle.load(f)
            self.classes = self.card["classes"]
            board_ids = None
        self.board: Board = load_board()
        if board_ids is not None and board_ids != self.board.ids:
            raise RuntimeError("board map changed since the model was trained (hold order differs); retrain the model")
        self.name = self.card["spec"]["name"]

    def predict(self, routes: list[Route]) -> list[GradePrediction]:
        valid = set(self.board.ids)
        out, ok_idx, ok_routes = [None] * len(routes), [], []
        for i, r in enumerate(routes):
            errs = r.problems(valid)
            if any("not on this board" in e for e in errs):
                raise ValueError(f"route {i}: " + "; ".join(errs))
            ok_idx.append(i)
            ok_routes.append(r)
        proba = self.model.predict_proba(ok_routes, self.board)
        point = median_decode(proba) if getattr(self.model, "ordinal", False) else proba.argmax(axis=1)
        idx = np.arange(len(self.classes))
        for j, i in enumerate(ok_idx):
            g = self.classes[int(point[j])]
            out[i] = GradePrediction(
                grade=g,
                grade_v=FONT_TO_V.get(g, ""),
                probabilities={c: float(p) for c, p in zip(self.classes, proba[j])},
                expected_grade_index=float((proba[j] * idx).sum()),
                model=self.name,
                warnings=[e for e in routes[i].problems(valid)],
            )
        return out


@lru_cache(maxsize=2)
def load_model(model_dir: str | None = None) -> LoadedModel:
    return LoadedModel(Path(model_dir or os.environ.get("CLIMBVISION_MODEL_DIR", MODELS_DIR)))


def predict(route: Route, model_dir: str | None = None) -> GradePrediction:
    """Grade + probability distribution over Font grades for one route."""
    return load_model(model_dir).predict([route])[0]


def predict_many(routes: list[Route], model_dir: str | None = None) -> list[GradePrediction]:
    return load_model(model_dir).predict(list(routes))


__all__ = ["predict", "predict_many", "load_model", "Route", "GradePrediction", "FONT_GRADES"]
