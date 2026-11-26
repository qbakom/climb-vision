"""Collect every stage's outputs into results/metrics.json and results/summary.md."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from climbvision.config import PROCESSED_DIR, RESULTS_DIR, SPLIT_DIR


def _read(rel: str):
    p = RESULTS_DIR / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _slim(metrics: dict) -> dict:
    return {k: {s: v[s] for s in ("font", "v") if s in v} for k, v in metrics.items()}


def write_report() -> dict:
    prep = PROCESSED_DIR / "prepare_stats.json"
    split = json.loads((SPLIT_DIR / "split_manifest.json").read_text(encoding="utf-8"))
    thr = _read("threshold/threshold_metrics.json")
    lad = _read("ladder/val_metrics.json")
    hyp = _read("hypothesis/hypothesis.json")
    grp = _read("hypothesis/attribute_groups.json")
    sel = _read("selection.json")
    fin = _read("final/test_metrics.json")
    lit = _read("literature/gradenet_split.json")
    err = _read("error_analysis/val_error_analysis.json")
    out = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "data": {
            "prepare": json.loads(prep.read_text()) if prep.exists() else None,
            "split_counts": split["counts"] if split else None,
            "test_ids_sha256": split["sha256"]["test"] if split else None,
        },
        "threshold": None if not thr else {
            "chosen_t_train": thr["chosen_t_train"], "main_eval_threshold": thr["main_eval_threshold"],
            "rows": [{"t_train": r["t_train"], "n_train": r["n_train"], "val": r["metrics"]} for r in thr["rows"]],
            "label_noise": thr["label_noise"],
        },
        "validation_ladder": None if not lad else {
            "t_train": lad["t_train"], "eval_sizes": lad["eval_sizes"],
            "models": [{"rung": m["rung"], "name": m["spec"]["name"], "seconds": m["seconds"],
                        "metrics": _slim(m["metrics"])} for m in lad["models"]],
        },
        "hypothesis": None if not hyp else {
            "attributes_available": hyp["attributes_available"],
            "rows": [{"comparison": r["comparison"], "a": r["a"]["name"], "b": r["b"]["name"],
                      "a_val": r["a"]["metrics"]["font"], "b_val": r["b"]["metrics"]["font"],
                      "bootstrap_b_minus_a": r["bootstrap_b_minus_a"]} for r in hyp["rows"]],
            "adopted": hyp["adopt_attributes_in_final_model"],
        },
        "hypothesis_attribute_groups": None if not grp else {
            "note": grp["note"],
            "rows": [{"hold_identity": r["hold_identity"], "group": r["group"], "a": r["a"]["name"],
                      "b": r["b"]["name"], "a_val": r["a"]["metrics"]["font"], "b_val": r["b"]["metrics"]["font"],
                      "bootstrap_b_minus_a": r["bootstrap_b_minus_a"]} for r in grp["rows"]],
        },
        "selection": sel,
        "test": None if not fin else {
            "final_model": fin["final_model"], "eval_sizes": fin["eval_sizes"], "n_train_final": fin["n_train_final"],
            "test_ids_sha256": fin["test_ids_sha256"],
            "models": [{"name": r["spec"]["name"], "metrics": _slim(r["metrics"])} for r in fin["rows"]],
        },
        "literature": None if not lit else {
            "split_sizes": lit["split_sizes"],
            "problems_with_merged_hold_entries": lit["problems_with_merged_hold_entries"],
            "test_problems_whose_holds_also_form_a_train_problem":
                lit["test_problems_whose_holds_also_form_a_train_problem"],
            "published_reference": lit["published_reference"],
            "ours": [{"name": r["spec"]["name"], "dev": r["dev"]["v"], "test": r["test"]["v"]} for r in lit["ours"]],
        },
        "error_analysis": None if not err else {k: err[k] for k in err if k != "worst"},
    }
    (RESULTS_DIR / "metrics.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    parts = ["# Wyniki ClimbVision MVP (generowane automatycznie przez `climbvision-pipeline`)", ""]
    for rel in ("final/test_table.md", "ladder/ladder_table.md", "literature/literature_table.md",
                "hypothesis/hypothesis_table.md", "hypothesis/attribute_groups_table.md",
                "threshold/threshold_table.md", "error_analysis/val_error_analysis.md"):
        p = RESULTS_DIR / rel
        if p.exists():
            body = p.read_text(encoding="utf-8").replace("\n# ", "\n## ")
            parts += [f"<!-- {rel} -->", body.replace("# ", "## ", 1), ""]
    (RESULTS_DIR / "summary.md").write_text("\n".join(parts), encoding="utf-8")
    print(f"[report] wrote {RESULTS_DIR / 'metrics.json'} and summary.md")
    return out
