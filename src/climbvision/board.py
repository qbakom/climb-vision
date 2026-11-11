"""Board map access (product M): hold IDs, wall coordinates and hold attributes.

The map lives in ``board/moonboard2016.json`` (see board/README.md). Hold IDs are the MoonBoard
grid positions used by the app and by our data, e.g. "A18" = column A, row 18. Wall coordinates
are centimetres in the plane of the wall (official Moon template): origin at the bottom-left
corner of the lowest main panel (top edge of the kickboard), x to the right, y up the wall.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np

from climbvision.config import BOARD_PATH

COLUMNS = "ABCDEFGHIJK"


@dataclass(frozen=True)
class Hold:
    id: str
    col: int  # 0..10 = A..K
    row: int  # 1..18
    x_cm: float
    y_cm: float
    hold_set: str | None = None  # "OS" | "A" | "B"
    hold_number: int | None = None
    orientation_deg: float | None = None  # official mounting orientation, compass (0 = N/up, clockwise)
    hold_type: str | None = None  # machine label (CruxCoach) unless a manual label exists
    facing_deg: float | None = None  # usable side facing, compass in the board frame; None = all round/unknown
    attrs: dict = field(default_factory=dict)  # GradeNet expert features gn_left ... gn_rh (0-9)


class Board:
    def __init__(self, data: dict):
        self.data = data
        self.name: str = data["board"]
        self.version: str = data.get("map_version", "")
        self.holds: list[Hold] = []
        for h in data["holds"]:
            manual = h.get("manual") or {}
            gn = h.get("gradenet") or {}
            facing = manual.get("usable_side_facing_deg")
            if facing is None:
                facing = (h.get("usable_side_facing") or {}).get("deg")
            self.holds.append(
                Hold(
                    id=h["id"],
                    col=int(h["grid"]["col_index"]),
                    row=int(h["grid"]["row"]),
                    x_cm=float(h["wall_cm"]["x"]),
                    y_cm=float(h["wall_cm"]["y"]),
                    hold_set=(h.get("hold_set") or {}).get("short"),
                    hold_number=(h.get("hold_set") or {}).get("number"),
                    orientation_deg=(h.get("orientation") or {}).get("rot_cw_deg"),
                    hold_type=manual.get("hold_type") or (h.get("hold_type") or {}).get("v"),
                    facing_deg=facing,
                    attrs={f"gn_{k}": gn[k] for k in ("left", "leftupper", "up", "rightupper", "right", "down", "lh", "rh")
                           if k in gn},
                )
            )
        self.ids: list[str] = [h.id for h in self.holds]
        self.index: dict[str, int] = {hid: i for i, hid in enumerate(self.ids)}
        self._by_id = {h.id: h for h in self.holds}
        self._xy = np.array([[h.x_cm, h.y_cm] for h in self.holds], dtype=float)

    def __contains__(self, hold_id: str) -> bool:
        return hold_id in self._by_id

    def __len__(self) -> int:
        return len(self.holds)

    def hold(self, hold_id: str) -> Hold:
        return self._by_id[hold_id]

    def xy_cm(self, hold_id: str) -> tuple[float, float]:
        """Wall coordinates of a hold, or of any grid position (e.g. the empty corner A1)."""
        if hold_id in self._by_id:
            h = self._by_id[hold_id]
            return h.x_cm, h.y_cm
        return self.grid_to_cm(COLUMNS.index(hold_id[0].upper()), int(hold_id[1:]))

    def grid_to_cm(self, col_index: int, row: int) -> tuple[float, float]:
        g = self.data["geometry"]
        return float(g["col_x_cm"]["v"][col_index]), float(g["row_y_cm"]["v"][row - 1])

    def nearest_hold(self, x_cm: float, y_cm: float, max_dist_cm: float | None = None) -> tuple[str | None, float]:
        """Hold closest to a point on the wall plane (used to match a hand position to a hold)."""
        d = np.hypot(self._xy[:, 0] - x_cm, self._xy[:, 1] - y_cm)
        i = int(np.argmin(d))
        if max_dist_cm is not None and d[i] > max_dist_cm:
            return None, float(d[i])
        return self.ids[i], float(d[i])

    @property
    def pitch_cm(self) -> float:
        return float(self.data["geometry"]["pitch_cm"]["v"])

    @staticmethod
    def compass_vector(deg: float | None) -> tuple[float, float]:
        """Unit vector (x right, y up) of a compass direction in the board frame; (0, 0) if unknown."""
        if deg is None or (isinstance(deg, float) and math.isnan(deg)):
            return 0.0, 0.0
        r = math.radians(deg)
        return math.sin(r), math.cos(r)


@lru_cache(maxsize=4)
def _load_cached(path: str) -> Board:
    return Board(json.loads(Path(path).read_text(encoding="utf-8")))


def load_board(path: Path | str = BOARD_PATH) -> Board:
    return _load_cached(str(path))
