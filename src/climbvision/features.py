"""Feature extraction for routes: simple geometry, hold one-hot and hold attributes from the board map."""

from __future__ import annotations

import numpy as np
import pandas as pd

from climbvision.board import Board
from climbvision.route import ROLES, Route

ROLE_INDEX = {r: i for i, r in enumerate(ROLES)}


def route_from_row(row) -> Route:
    def split(v) -> tuple[str, ...]:
        s = "" if v is None or (isinstance(v, float) and np.isnan(v)) else str(v)
        return tuple(h for h in s.split(";") if h)

    return Route(split(row["start"]), split(row["mid"]), split(row["end"]))


def routes_from_df(df: pd.DataFrame) -> list[Route]:
    return [route_from_row(r) for r in df[["start", "mid", "end"]].to_dict("records")]


# --------------------------------------------------------------------------------------------
# Simple geometric features (ladder rung 2)
# --------------------------------------------------------------------------------------------
GEOM_NAMES = [
    "n_holds", "n_start", "n_mid", "n_top", "two_start", "two_top",
    "min_y", "max_y", "mean_y", "start_max_y", "top_min_y", "height_span",
    "min_x", "max_x", "x_span", "mean_x", "std_x",
    "path_len", "max_step", "mean_step", "max_dy", "max_dx",
    "first_move", "mean_nn", "max_nn", "density",
]


def geometric_features(route: Route, board: Board) -> np.ndarray:
    hs = route.holds()
    xy = np.array([board.xy_cm(h) for h, _ in hs], dtype=float)
    roles = np.array([ROLE_INDEX[r] for _, r in hs])
    x, y = xy[:, 0], xy[:, 1]
    order = np.lexsort((x, y))  # climb order proxy: by height, then left to right
    p = xy[order]
    steps = np.hypot(np.diff(p[:, 0]), np.diff(p[:, 1])) if len(p) > 1 else np.zeros(1)
    dys = np.diff(p[:, 1]) if len(p) > 1 else np.zeros(1)
    dxs = np.abs(np.diff(p[:, 0])) if len(p) > 1 else np.zeros(1)
    start_y = y[roles == 0]
    top_y = y[roles == 2]
    start_max_y = start_y.max() if len(start_y) else y.min()
    above = xy[y > start_max_y]
    if len(above):
        top_start = xy[(roles == 0)][np.argmax(start_y)] if len(start_y) else xy[np.argmin(y)]
        first_move = float(np.min(np.hypot(above[:, 0] - top_start[0], above[:, 1] - top_start[1])))
    else:
        first_move = 0.0
    if len(xy) > 1:
        d = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
        np.fill_diagonal(d, np.inf)
        nn = d.min(axis=1)
    else:
        nn = np.zeros(1)
    span = float(y.max() - y.min())
    return np.array(
        [
            len(hs), (roles == 0).sum(), (roles == 1).sum(), (roles == 2).sum(),
            float((roles == 0).sum() == 2), float((roles == 2).sum() == 2),
            y.min(), y.max(), y.mean(), start_max_y, top_y.min() if len(top_y) else y.max(), span,
            x.min(), x.max(), x.max() - x.min(), x.mean(), x.std(),
            steps.sum(), steps.max(), steps.mean(), dys.max(), dxs.max(),
            first_move, nn.mean(), nn.max(), len(hs) / max(span, 1.0),
        ],
        dtype=float,
    )


def geometric_matrix(routes: list[Route], board: Board) -> np.ndarray:
    return np.vstack([geometric_features(r, board) for r in routes])


# --------------------------------------------------------------------------------------------
# One-hot of holds by role (ladder rung 3)
# --------------------------------------------------------------------------------------------
def onehot_names(board: Board) -> list[str]:
    return [f"{role}:{hid}" for role in ROLES for hid in board.ids]


def onehot_matrix(routes: list[Route], board: Board) -> np.ndarray:
    n_h = len(board)
    X = np.zeros((len(routes), 3 * n_h), dtype=np.float32)
    for i, r in enumerate(routes):
        for hid, role in r.holds():
            X[i, ROLE_INDEX[role] * n_h + board.index[hid]] = 1.0
    return X


# --------------------------------------------------------------------------------------------
# Hold attributes from the board map (ladder rung 5: supervisor's hypothesis)
# --------------------------------------------------------------------------------------------
GN_KEYS = ("gn_left", "gn_leftupper", "gn_up", "gn_rightupper", "gn_right", "gn_down", "gn_lh", "gn_rh")


def hold_attribute_table(board: Board) -> tuple[np.ndarray, list[str]]:
    """Per-hold numeric attributes from the board map, scaled to [0, 1] or [-1, 1].

    * type one-hot and usable-side facing vector: CruxCoach machine labels (or manual labels if present),
    * GradeNet expert directional usability (Left ... Down) and LH/RH scores, 0-9 -> /9,
    * official mounting orientation (compass vector) and hold set (OS / A / B).
    """
    types = sorted({h.hold_type for h in board.holds if h.hold_type})
    sets = sorted({h.hold_set for h in board.holds if h.hold_set})
    cols = ([f"type={t}" for t in types] + ["facing_x", "facing_y", "has_facing"] + list(GN_KEYS)
            + ["orient_x", "orient_y"] + [f"set={s}" for s in sets])
    A = np.zeros((len(board), len(cols)), dtype=np.float32)
    for i, h in enumerate(board.holds):
        row = [float(h.hold_type == t) for t in types]
        fx, fy = Board.compass_vector(h.facing_deg)
        row += [fx, fy, float(h.facing_deg is not None)]
        row += [float(h.attrs.get(k, 0) or 0) / 9.0 for k in GN_KEYS]
        row += list(Board.compass_vector(h.orientation_deg))
        row += [float(h.hold_set == s) for s in sets]
        A[i] = row
    return A, cols


def lateral_components(board: Board) -> dict[str, np.ndarray]:
    """Per-hold left/right component of where the usable side faces (+1 = faces right, -1 = faces left).

    crux: x component of the CruxCoach facing vector; gradenet: ((Right + RightUpper) - (Left + LeftUpper)) / 18.
    """
    crux = np.array([Board.compass_vector(h.facing_deg)[0] for h in board.holds], dtype=np.float32)
    gn = np.array([((h.attrs.get("gn_right", 0) + h.attrs.get("gn_rightupper", 0))
                    - (h.attrs.get("gn_left", 0) + h.attrs.get("gn_leftupper", 0))) / 18.0 for h in board.holds],
                  dtype=np.float32)
    return {"crux": crux, "gradenet": gn}


def direction_pair_features(route: Route, board: Board, lat: dict[str, np.ndarray], max_gap_cm: float = 120.0):
    """Supervisor's hypothesis: two holds that pull the same way make a move harder.

    For holds that follow each other in height order and are at most ``max_gap_cm`` apart, sum the
    products of their lateral components: positive products = same direction, negative = opposite.
    """
    ids = route.hold_ids()
    xy = np.array([board.xy_cm(h) for h in ids])
    order = np.lexsort((xy[:, 0], xy[:, 1]))
    p = xy[order]
    idx = np.array([board.index[ids[k]] for k in order])
    out = []
    for name in ("crux", "gradenet"):
        v = lat[name][idx]
        same = opp = 0.0
        for k in range(len(idx) - 1):
            if np.hypot(*(p[k + 1] - p[k])) > max_gap_cm:
                continue
            prod = float(v[k] * v[k + 1])
            same += max(prod, 0.0)
            opp += max(-prod, 0.0)
        out += [same, opp]
    return out


PAIR_NAMES = ["same_dir:crux", "opposite_dir:crux", "same_dir:gradenet", "opposite_dir:gradenet"]


ATTRIBUTE_GROUPS = {
    "crux": "CruxCoach hold type + usable-side direction (machine labels), with its same/opposite-direction pairs",
    "gradenet": "GradeNet expert directional usability + LH/RH scores, with their same/opposite-direction pairs",
    "mount": "official mounting orientation + hold set (OS / A / B)",
    "pairs": "only the same/opposite pull-direction pair sums (both sources)",
}


def attribute_group_columns(names: list[str], group: str) -> list[int]:
    """Indices of the ``attribute_aggregates`` columns that belong to one attribute group."""

    def base(name: str) -> str:  # 'mean:type=edge' -> 'type=edge'; pair names stay whole
        head, _, rest = name.partition(":")
        return rest if head in ("mean", "max", "min") else name

    tests = {
        "crux": lambda b: b.startswith("type=") or b in ("facing_x", "facing_y", "has_facing") or b.endswith(":crux"),
        "gradenet": lambda b: b in GN_KEYS or b.endswith(":gradenet"),
        "mount": lambda b: b in ("orient_x", "orient_y") or b.startswith("set="),
        "pairs": lambda b: b in PAIR_NAMES,
    }
    if group not in tests:
        raise ValueError(f"unknown attribute group {group!r}; known: {sorted(tests)}")
    idx = [i for i, n in enumerate(names) if tests[group](base(n))]
    if not idx:
        raise ValueError(f"attribute group {group!r} has no columns on this board")
    return idx


def attribute_aggregates(routes: list[Route], board: Board) -> tuple[np.ndarray, list[str]]:
    """Route-level mean/max/min of hold attributes + same/opposite pull-direction pair sums."""
    A, cols = hold_attribute_table(board)
    lat = lateral_components(board)
    names = [f"mean:{c}" for c in cols] + [f"max:{c}" for c in cols] + [f"min:{c}" for c in cols] + PAIR_NAMES
    out = np.zeros((len(routes), len(names)), dtype=np.float32)
    for i, r in enumerate(routes):
        a = A[[board.index[h] for h in r.hold_ids()]]
        out[i] = np.concatenate([a.mean(axis=0), a.max(axis=0), a.min(axis=0), direction_pair_features(r, board, lat)])
    return out, names


# --------------------------------------------------------------------------------------------
# Token sequences for set models (ladder rung 4)
# --------------------------------------------------------------------------------------------
def token_arrays(routes: list[Route], board: Board, with_attributes: bool = False, max_len: int | None = None):
    """Padded arrays for set encoders: hold index, role index, (x, y) scaled, optional attributes."""
    A, _ = hold_attribute_table(board) if with_attributes else (np.zeros((len(board), 0), np.float32), [])
    L = max_len or max(len(r.holds()) for r in routes)
    n = len(routes)
    hold_idx = np.zeros((n, L), dtype=np.int64)
    role_idx = np.zeros((n, L), dtype=np.int64)
    cont = np.zeros((n, L, 2 + A.shape[1]), dtype=np.float32)
    mask = np.zeros((n, L), dtype=bool)  # True = real token
    xy_all = np.array([[h.x_cm, h.y_cm] for h in board.holds], dtype=np.float32)
    x_scale = max(float(xy_all[:, 0].max()), 1.0)
    y_scale = max(float(xy_all[:, 1].max()), 1.0)
    for i, r in enumerate(routes):
        hs = r.holds()[:L]
        for j, (hid, role) in enumerate(hs):
            k = board.index[hid]
            hold_idx[i, j] = k + 1  # 0 = padding
            role_idx[i, j] = ROLE_INDEX[role]
            cont[i, j, 0] = xy_all[k, 0] / x_scale
            cont[i, j, 1] = xy_all[k, 1] / y_scale
            if A.shape[1]:
                cont[i, j, 2:] = A[k]
            mask[i, j] = True
    return hold_idx, role_idx, cont, mask
