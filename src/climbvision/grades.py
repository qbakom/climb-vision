"""Grade scales used by MoonBoard 2016 problems.

The scraped data uses Fontainebleau (Font) grades. The literature on the same data (GradeNet,
PointGrade) reports results on the Hueco V scale, classes V4..V13, using the mapping from
GradeNet's ``preprocessing_helper.get_grade_map`` (6B and 6B+ -> V4, 6C/6C+ -> V5, 7B/7B+ -> V8).
"""

from __future__ import annotations

FONT_GRADES: tuple[str, ...] = (
    "6B+", "6C", "6C+", "7A", "7A+", "7B", "7B+", "7C", "7C+", "8A", "8A+", "8B", "8B+",
)

# 9 problems in the 2016 scrape are graded "6B"; GradeNet maps 6B and 6B+ to the same class (V4).
# We merge 6B into 6B+ for the same reason (too few examples to learn a separate class).
FONT_ALIASES: dict[str, str] = {"6B": "6B+"}

FONT_TO_V: dict[str, str] = {
    "6B+": "V4", "6C": "V5", "6C+": "V5", "7A": "V6", "7A+": "V7", "7B": "V8", "7B+": "V8",
    "7C": "V9", "7C+": "V10", "8A": "V11", "8A+": "V12", "8B": "V13", "8B+": "V14",
}

V_GRADES: tuple[str, ...] = ("V4", "V5", "V6", "V7", "V8", "V9", "V10", "V11", "V12", "V13", "V14")

# Classes used by GradeNet / PointGrade (V14 removed by GradeNet).
GRADENET_V_CLASSES: tuple[str, ...] = V_GRADES[:-1]

FONT_INDEX = {g: i for i, g in enumerate(FONT_GRADES)}
V_INDEX = {g: i for i, g in enumerate(V_GRADES)}


def normalize_font(grade: str) -> str:
    g = grade.strip().upper().replace("PLUS", "+")
    g = FONT_ALIASES.get(g, g)
    if g not in FONT_INDEX:
        raise ValueError(f"unknown Font grade: {grade!r}")
    return g


def font_to_index(grade: str) -> int:
    return FONT_INDEX[normalize_font(grade)]


def index_to_font(idx: int) -> str:
    return FONT_GRADES[int(idx)]


def font_to_v(grade: str) -> str:
    return FONT_TO_V[normalize_font(grade)]


def font_index_to_v_index(idx: int) -> int:
    return V_INDEX[FONT_TO_V[FONT_GRADES[int(idx)]]]
