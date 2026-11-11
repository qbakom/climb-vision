"""Public data types: a route on the board and a grade prediction."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

ROLES = ("start", "middle", "top")


@dataclass(frozen=True)
class Route:
    """A MoonBoard problem: hold IDs from the board map (e.g. "F5") grouped by role.

    MoonBoard rules: 1-2 start holds, 1-2 top holds, any number of middle holds,
    every hold used at most once.
    """

    start: tuple[str, ...]
    middle: tuple[str, ...] = ()
    top: tuple[str, ...] = ()
    board: str = "moonboard2016"

    def __post_init__(self) -> None:
        object.__setattr__(self, "start", tuple(h.strip().upper() for h in self.start))
        object.__setattr__(self, "middle", tuple(h.strip().upper() for h in self.middle))
        object.__setattr__(self, "top", tuple(h.strip().upper() for h in self.top))

    def holds(self) -> list[tuple[str, str]]:
        """(hold_id, role) pairs in a deterministic order."""
        return [(h, "start") for h in self.start] + [(h, "middle") for h in self.middle] + [
            (h, "top") for h in self.top
        ]

    def hold_ids(self) -> list[str]:
        return [h for h, _ in self.holds()]

    def problems(self, valid_ids: set[str] | None = None) -> list[str]:
        """Human-readable list of rule violations (empty list = valid route)."""
        errs = []
        if not 1 <= len(self.start) <= 2:
            errs.append(f"need 1-2 start holds, got {len(self.start)}")
        if not 1 <= len(self.top) <= 2:
            errs.append(f"need 1-2 top holds, got {len(self.top)}")
        ids = self.hold_ids()
        if len(set(ids)) != len(ids):
            errs.append("a hold is used more than once")
        if valid_ids is not None:
            unknown = sorted(set(ids) - valid_ids)
            if unknown:
                errs.append(f"holds not on this board layout: {unknown}")
        return errs

    @classmethod
    def parse(cls, text: str, board: str = "moonboard2016") -> "Route":
        """Parse "F5:s G2:s D7 F11 D18:t" (role suffix s/start, m/middle, t/top/end; default middle)."""
        start, middle, top = [], [], []
        for tok in text.replace(",", " ").split():
            hold, _, role = tok.partition(":")
            role = role.lower() or "m"
            if role in ("s", "start"):
                start.append(hold)
            elif role in ("t", "top", "e", "end", "f", "finish"):
                top.append(hold)
            elif role in ("m", "mid", "middle"):
                middle.append(hold)
            else:
                raise ValueError(f"unknown role {role!r} in token {tok!r}")
        return cls(tuple(start), tuple(middle), tuple(top), board=board)


@dataclass
class GradePrediction:
    """Predicted grade plus the full probability distribution over Font grades."""

    grade: str  # Font grade, e.g. "7A"
    grade_v: str  # Hueco equivalent, e.g. "V6"
    probabilities: dict[str, float]  # Font grade -> probability, sums to 1
    expected_grade_index: float  # expectation over the Font scale index (0 = 6B+)
    model: str = ""
    warnings: list[str] = field(default_factory=list)

    def top_k(self, k: int = 3) -> list[tuple[str, float]]:
        return sorted(self.probabilities.items(), key=lambda kv: -kv[1])[:k]

    def to_dict(self) -> dict:
        return asdict(self)
