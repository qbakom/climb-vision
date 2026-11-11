"""Compare a model's video analysis with a manual annotation of the same video (same JSON format)."""

from __future__ import annotations

from climbvision.video.aspects import AspectParams, compute_stats


def _levenshtein(a: list, b: list) -> int:
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def _iou(a: dict, b: dict) -> float:
    inter = max(0.0, min(a["t_end"], b["t_end"]) - max(a["t_start"], b["t_start"]))
    union = max(a["t_end"], b["t_end"]) - min(a["t_start"], b["t_start"])
    return inter / union if union > 0 else float(a["t_start"] == b["t_start"])


def compare(pred: dict, truth: dict, params: AspectParams | None = None, iou_threshold: float = 0.5) -> dict:
    p = params or AspectParams()
    sp, st = compute_stats(pred, p), compute_stats(truth, p)
    seq_p = [(v["limb"], v["hold_id"]) for v in sp["hand_sequence"]]
    seq_t = [(v["limb"], v["hold_id"]) for v in st["hand_sequence"]]
    holds_p = [h for _, h in seq_p]
    holds_t = [h for _, h in seq_t]
    denom = max(len(seq_t), len(seq_p), 1)
    used_p, used_t = set(holds_p), set(holds_t)
    tp = len(used_p & used_t)
    # temporal matching of hand visits: same hand and hold, IoU >= threshold, greedy by IoU
    pairs = sorted(
        ((_iou(a, b), i, j) for i, a in enumerate(sp["hand_sequence"]) for j, b in enumerate(st["hand_sequence"])
         if a["limb"] == b["limb"] and a["hold_id"] == b["hold_id"]),
        reverse=True,
    )
    used_i, used_j, matched = set(), set(), []
    for iou, i, j in pairs:
        if iou < iou_threshold or i in used_i or j in used_j:
            continue
        used_i.add(i)
        used_j.add(j)
        matched.append((i, j, iou))
    onset = [abs(sp["hand_sequence"][i]["t_start"] - st["hand_sequence"][j]["t_start"]) for i, j, _ in matched]

    def absdiff(a, b):
        return None if a is None or b is None else abs(a - b)

    return {
        "aspect1_sequence": {
            "n_pred": len(seq_p), "n_true": len(seq_t),
            "sequence_similarity_with_hands": 1 - _levenshtein(seq_p, seq_t) / denom,
            "sequence_similarity_holds_only": 1 - _levenshtein(holds_p, holds_t) / max(len(holds_t), len(holds_p), 1),
            "holds_used_precision": tp / len(used_p) if used_p else None,
            "holds_used_recall": tp / len(used_t) if used_t else None,
            "visit_precision@iou": len(matched) / len(seq_p) if seq_p else None,
            "visit_recall@iou": len(matched) / len(seq_t) if seq_t else None,
            "mean_onset_error_s": sum(onset) / len(onset) if onset else None,
            "iou_threshold": iou_threshold,
        },
        "aspect2_pauses": {
            "count_pred": sp["pauses"]["count"], "count_true": st["pauses"]["count"],
            "count_abs_error": abs(sp["pauses"]["count"] - st["pauses"]["count"]),
            "longest_abs_error_s": abs(sp["pauses"]["longest_s"] - st["pauses"]["longest_s"]),
            "total_abs_error_s": abs(sp["pauses"]["total_s"] - st["pauses"]["total_s"]),
        },
        "aspect3_errors": {
            "regrips_pred": sp["errors"]["regrips"], "regrips_true": st["errors"]["regrips"],
            "regrips_abs_error": abs(sp["errors"]["regrips"] - st["errors"]["regrips"]),
            "falls_abs_error": abs(sp["errors"]["falls"] - st["errors"]["falls"]),
            "off_route_abs_error": absdiff(sp["errors"]["off_route_touches"], st["errors"]["off_route_touches"]),
        },
        "ascent": {"duration_abs_error_s": absdiff(sp["ascent"]["duration_s"], st["ascent"]["duration_s"]),
                   "topped_agree": sp["ascent"]["topped"] == st["ascent"]["topped"]},
        "params": {"min_pause_s": p.min_pause_s, "regrip_max_gap_s": p.regrip_max_gap_s},
    }


def summarize(results: list[dict]) -> dict:
    """Mean of every numeric metric over several videos (None values skipped)."""
    out: dict = {"n_videos": len(results)}
    for section in ("aspect1_sequence", "aspect2_pauses", "aspect3_errors", "ascent"):
        keys = {k for r in results for k in r[section]}
        out[section] = {}
        for k in sorted(keys):
            vals = [r[section][k] for r in results if isinstance(r[section].get(k), (int, float))
                    and not isinstance(r[section].get(k), bool)]
            if vals:
                out[section][k] = sum(vals) / len(vals)
    return out
