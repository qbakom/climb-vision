"""The three measured aspects of one ascent, computed from contact events.

Manual annotation and the model both produce the same primary events (``contact`` intervals of a
limb on a hold, plus ``fall`` and ``top`` markers); every statistic below is derived from them by
this one function, so manual and automatic results are always computed the same way.

Definitions (also in docs/3-aspekty.md):
* hand visit: a hand's contact with one hold; contacts of the same hand on the same hold separated by
  a gap shorter than ``regrip_max_gap_s`` are one visit, and each such gap counts as a regrip.
* aspect 1, hand sequence: hand visits ordered by start time.
* aspect 2, pauses: gaps between the starts of consecutive hand visits that last >= ``min_pause_s``.
* aspect 3, errors: regrips + touches of holds outside the problem + falls.
"""

from __future__ import annotations

from dataclasses import dataclass

HANDS = ("left_hand", "right_hand")


@dataclass(frozen=True)
class AspectParams:
    min_pause_s: float = 2.0
    regrip_max_gap_s: float = 1.0


def _visits(events: list[dict], p: AspectParams) -> tuple[list[dict], int]:
    contacts = sorted(
        (e for e in events if e["event_type"] == "contact" and e["limb"] in HANDS and e.get("hold_id")),
        key=lambda e: (e["t_start"], e["t_end"]),
    )
    visits: list[dict] = []
    regrips = 0
    last_by_hand: dict[str, dict] = {}
    for e in contacts:
        prev = last_by_hand.get(e["limb"])
        if prev and prev["hold_id"] == e["hold_id"] and 0 <= e["t_start"] - prev["t_end"] < p.regrip_max_gap_s:
            prev["t_end"] = max(prev["t_end"], e["t_end"])
            regrips += 1
            continue
        v = {"limb": e["limb"], "hold_id": e["hold_id"], "t_start": e["t_start"], "t_end": e["t_end"]}
        visits.append(v)
        last_by_hand[e["limb"]] = v
    visits.sort(key=lambda v: (v["t_start"], v["limb"]))
    return visits, regrips


def compute_stats(analysis: dict, params: AspectParams | None = None) -> dict:
    p = params or AspectParams()
    events = analysis.get("events", [])
    problem = analysis.get("problem") or {}
    route_holds = set(problem.get("start", [])) | set(problem.get("middle", [])) | set(problem.get("top", []))
    visits, regrips = _visits(events, p)
    seq = []
    for i, v in enumerate(visits, start=1):
        seq.append({**v, "order": i, "on_route": (v["hold_id"] in route_holds) if route_holds else None})
    starts = [v["t_start"] for v in visits]
    gaps = [(b - a, a) for a, b in zip(starts[:-1], starts[1:])]
    long_gaps = [(g, t) for g, t in gaps if g >= p.min_pause_s]
    longest = max(long_gaps, default=(0.0, None))
    falls = sum(1 for e in events if e["event_type"] == "fall")
    off_route = sum(1 for v in seq if v["on_route"] is False) if route_holds else None
    contacts = [e for e in events if e["event_type"] == "contact"]
    tops = [e for e in events if e["event_type"] == "top"]
    t_first = min((e["t_start"] for e in contacts), default=None)
    t_last = max((e["t_end"] for e in contacts), default=None)
    t_end = tops[0]["t_start"] if tops else t_last
    topped = bool(tops) if tops or not route_holds else _both_hands_on_top(visits, set(problem.get("top", [])))
    return {
        "hand_sequence": [{k: s[k] for k in ("order", "limb", "hold_id", "t_start", "t_end", "on_route")} for s in seq],
        "n_hand_moves": max(0, len(visits) - len([v for v in visits if v["hold_id"] in set(problem.get("start", []))])),
        "pauses": {
            "min_pause_s": p.min_pause_s,
            "count": len(long_gaps),
            "longest_s": round(longest[0], 3),
            "longest_t_start": longest[1],
            "total_s": round(sum(g for g, _ in long_gaps), 3),
        },
        "errors": {
            "regrips": regrips,
            "off_route_touches": off_route,
            "falls": falls,
            "total": regrips + falls + (off_route or 0),
        },
        "ascent": {
            "t_first_contact": t_first,
            "t_last_contact": t_last,
            "duration_s": None if t_first is None or t_end is None else round(t_end - t_first, 3),
            "topped": topped,
        },
    }


def _both_hands_on_top(visits: list[dict], top: set[str]) -> bool | None:
    if not top:
        return None
    hands_on_top = {v["limb"] for v in visits if v["hold_id"] in top}
    return hands_on_top == set(HANDS) or (len(top) == 2 and len({v["hold_id"] for v in visits if v["hold_id"] in top}) == 2)
