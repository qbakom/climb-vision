"""Pipeline stages: quality threshold, model ladder, hypothesis test, selection, final test,
literature comparison and error analysis. Every stage writes its outputs under results/."""

from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from climbvision.config import GRADENET_SPLIT_JSON, MODELS_DIR, PROBLEMS_CSV, ROOT, SPLIT_DIR
from climbvision.experiments.common import (
    FONT_LABELS,
    METRICS_HEADER,
    RESULTS,
    fit_and_eval,
    load_data,
    metrics_row,
    pct,
    plot_confusion,
    subset,
    write_json,
)
from climbvision.features import ATTRIBUTE_GROUPS, routes_from_df
from climbvision.grades import FONT_GRADES, FONT_INDEX, GRADENET_V_CLASSES
from climbvision.metrics import bootstrap_diff, evaluate, evaluate_v_classes
from climbvision.models.classic import PriorModel, SklearnModel
from climbvision.models.setnet import SetNetConfig, SetNetModel

N_FONT = len(FONT_GRADES)
THRESHOLDS_TRAIN = [0, 1, 2, 3, 5, 10, 20]
THRESHOLDS_EVAL = [1, 5, 10, 20]
MAIN_EVAL_T = 5  # evaluation population: problems with >= 5 repeats (see docs and data/README.md)


def _git_commit() -> str | None:
    """HEAD sha, suffixed with '+dirty' when the code differs from it (results then are not reproducible from it)."""
    try:
        def git(*args: str) -> str:
            return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

        dirty = git("status", "--porcelain", "--", "src", "pyproject.toml", "uv.lock", "board/moonboard2016.json")
        return git("rev-parse", "HEAD") + ("+dirty" if dirty else "")
    except Exception:  # noqa: BLE001
        return None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _eval_sets(df: pd.DataFrame, sides: tuple[str, ...], prefix: str) -> dict[str, pd.DataFrame]:
    sets = {prefix: subset(df, sides, MAIN_EVAL_T)}
    for t in THRESHOLDS_EVAL:
        if t != MAIN_EVAL_T:
            sets[f"{prefix}_r{t}"] = subset(df, sides, t)
    sets[f"{prefix}_benchmark"] = subset(df, sides, 0, benchmark=True)
    sets[f"{prefix}_nonbenchmark"] = subset(df, sides, MAIN_EVAL_T, benchmark=False)
    return sets


# ------------------------------------------------------------------------------------------
# Model factories
# ------------------------------------------------------------------------------------------
def set_cfg(arch: str, head: str, fast: bool, **kw) -> SetNetConfig:
    return SetNetConfig(
        arch=arch, head=head, d=128 if arch == "deepset" else 64,
        n_seeds=1 if fast else 3, max_epochs=12 if fast else 60, patience=4 if fast else 8, **kw,
    )


def ladder_models(n_classes: int, fast: bool) -> list[tuple[str, object]]:
    hgb_iter = 120 if fast else 400
    return [
        ("1 baseline", PriorModel(n_classes, "majority")),
        ("1 baseline", PriorModel(n_classes, "median")),
        ("2 cechy proste + LogReg", SklearnModel(n_classes, "logreg", "geom")),
        ("2 cechy proste + LogReg", SklearnModel(n_classes, "logreg", "geom", ordinal=True)),
        ("3 boosting", SklearnModel(n_classes, "hgb", "onehot+geom", max_iter=hgb_iter)),
        ("3 boosting", SklearnModel(n_classes, "hgb", "onehot+geom", ordinal=True, max_iter=hgb_iter)),
        ("4 zbiór chwytów", SetNetModel(n_classes, set_cfg("deepset", "ce", fast))),
        ("4 zbiór chwytów", SetNetModel(n_classes, set_cfg("deepset", "coral", fast))),
        ("4 zbiór chwytów", SetNetModel(n_classes, set_cfg("settransformer", "ce", fast))),
        ("4 zbiór chwytów", SetNetModel(n_classes, set_cfg("settransformer", "coral", fast))),
    ]


def model_from_spec(spec: dict, n_classes: int, fast: bool):
    """Re-create a model from the description stored in results (used by later stages)."""
    if spec["kind"] == "prior":
        return PriorModel(n_classes, spec["prior"])
    if spec["kind"] == "sklearn":
        return SklearnModel(n_classes, spec["family"], spec["features"], ordinal=spec["ordinal"], **spec["params"])
    cfg = set_cfg(spec["arch"], spec["head"], fast, attributes=spec.get("attributes", False),
                  hold_embedding=spec.get("hold_embedding", True))
    return SetNetModel(n_classes, cfg)


def spec_of(model) -> dict:
    if isinstance(model, PriorModel):
        return {"kind": "prior", "prior": model.kind, "name": model.name}
    if isinstance(model, SklearnModel):
        return {"kind": "sklearn", "family": model.family, "features": model.features, "ordinal": model.ordinal,
                "params": model.params, "name": model.name}
    c = model.cfg
    return {"kind": "setnet", "arch": c.arch, "head": c.head, "attributes": c.attributes,
            "hold_embedding": c.hold_embedding, "name": model.name}


# ------------------------------------------------------------------------------------------
# Stage: quality threshold
# ------------------------------------------------------------------------------------------
def label_noise_table(df: pd.DataFrame) -> list[dict]:
    """Setter grade vs community (user) grade on the training side, by repeat count."""
    tr = df[df["side"] == "train"]
    edges = [0, 1, 2, 3, 5, 10, 20, 50, 100, 10**9]
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        s = tr[(tr["repeats"] >= lo) & (tr["repeats"] < hi)]
        u = s[s["user_grade_font"] != ""]
        d = np.array([FONT_INDEX[a] - FONT_INDEX[b] for a, b in zip(u["user_grade_font"], u["grade_font"])])
        rows.append({
            "repeats_from": lo, "repeats_to_excl": hi if hi < 10**9 else None, "n": int(len(s)),
            "n_with_user_grade": int(len(u)),
            "user_equals_setter": float(np.mean(d == 0)) if len(d) else None,
            "mean_abs_diff_grades": float(np.mean(np.abs(d))) if len(d) else None,
            "n_benchmark": int(s["is_benchmark"].sum()),
        })
    return rows


def stage_threshold(fast: bool = False) -> dict:
    print("[threshold] HGB[onehot+geom] trained at each min-repeats threshold, evaluated on validation slices")
    df, board = load_data()
    rows = []
    evals = {f"val_r{t}": subset(df, ("val",), t) for t in THRESHOLDS_EVAL}
    for tt in THRESHOLDS_TRAIN:
        train = subset(df, ("train",), tt)
        model = SklearnModel(N_FONT, "hgb", "onehot+geom", max_iter=120 if fast else 300)
        r = fit_and_eval(model, train, evals, board)
        rows.append({"t_train": tt, "n_train": int(len(train)), "seconds": r.seconds,
                     "metrics": {k: {s: v[s] for s in ("font", "v")} for k, v in r.metrics.items()}})
    key = f"val_r{MAIN_EVAL_T}"
    best = min(rows, key=lambda r: (round(r["metrics"][key]["font"]["mae"], 3), -r["metrics"][key]["font"]["exact_acc"]))
    out = {
        "created_utc": _now(),
        "probe_model": "hgb[onehot+geom] (classification)",
        "main_eval_threshold": MAIN_EVAL_T,
        "selection_rule": f"t_train with the lowest Font MAE on val_r{MAIN_EVAL_T} (tie: higher exact accuracy)",
        "chosen_t_train": best["t_train"],
        "rows": rows,
        "eval_sizes": {k: int(len(v)) for k, v in evals.items()},
        "label_noise": label_noise_table(df),
    }
    write_json(RESULTS / "threshold" / "threshold_metrics.json", out)
    _threshold_markdown(out)
    _threshold_plot(out)
    return out


def _threshold_markdown(out: dict) -> None:
    lines = ["# Próg jakości (min. liczba przejść) — wyniki na walidacji", "",
             f"Model sondujący: {out['probe_model']}. Reguła wyboru: {out['selection_rule']}.",
             f"Wybrany próg dla treningu: **repeats >= {out['chosen_t_train']}**.", "",
             "| trening: min. przejść | n trening | " + " | ".join(
                 f"val >= {t}: exact / ±1 / MAE (n={out['eval_sizes'][f'val_r{t}']})" for t in THRESHOLDS_EVAL) + " |",
             "|---|---|" + "---|" * len(THRESHOLDS_EVAL)]
    for r in out["rows"]:
        cells = []
        for t in THRESHOLDS_EVAL:
            f = r["metrics"][f"val_r{t}"]["font"]
            cells.append(f"{pct(f['exact_acc'])} / {pct(f['within1_acc'])} / {f['mae']:.3f}")
        lines.append(f"| {r['t_train']} | {r['n_train']} | " + " | ".join(cells) + " |")
    lines += ["", "## Szum etykiet: wycena autora vs wycena użytkowników (część treningowa)", "",
              "| przejścia | n | n z user grade | user = autor | śr. |różnica| (stopnie Font) | benchmarki |",
              "|---|---|---|---|---|---|"]
    for r in out["label_noise"]:
        rng = f"{r['repeats_from']}–{r['repeats_to_excl'] - 1}" if r["repeats_to_excl"] else f">= {r['repeats_from']}"
        eq = pct(r["user_equals_setter"]) if r["user_equals_setter"] is not None else "-"
        md = f"{r['mean_abs_diff_grades']:.3f}" if r["mean_abs_diff_grades"] is not None else "-"
        lines.append(f"| {rng} | {r['n']} | {r['n_with_user_grade']} | {eq} | {md} | {r['n_benchmark']} |")
    (RESULTS / "threshold" / "threshold_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _threshold_plot(out: dict) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    xs = [r["t_train"] for r in out["rows"]]
    for ax, metric, title in zip(axes, ("exact_acc", "within1_acc", "mae"), ("exact (Font)", "±1 (Font)", "MAE (Font)")):
        for t in THRESHOLDS_EVAL:
            ax.plot(range(len(xs)), [r["metrics"][f"val_r{t}"]["font"][metric] for r in out["rows"]], marker="o",
                    label=f"val: repeats >= {t}")
        ax.set_xticks(range(len(xs)), [str(x) for x in xs])
        ax.set_xlabel("train: min repeats")
        ax.set_title(title)
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(RESULTS / "threshold" / "threshold_curves.png", dpi=120)
    plt.close(fig)


# ------------------------------------------------------------------------------------------
# Stage: ladder on validation
# ------------------------------------------------------------------------------------------
def stage_ladder(t_train: int, fast: bool = False) -> dict:
    print(f"[ladder] train: repeats >= {t_train}; validation: repeats >= {MAIN_EVAL_T} (+ slices)")
    df, board = load_data()
    train = subset(df, ("train",), t_train)
    evals = _eval_sets(df, ("val",), "val")
    results, preds = [], {}
    for rung, model in ladder_models(N_FONT, fast):
        r = fit_and_eval(model, train, evals, board, keep_predictions=True)
        results.append({"rung": rung, "spec": spec_of(model), "describe": model.describe(),
                        "seconds": r.seconds, "metrics": r.metrics})
        ids, yt, yp, _ = r.predictions["val"]
        preds["problem_id"], preds["y_true"] = ids, yt
        preds[model.name] = yp
    out = {"created_utc": _now(), "t_train": t_train, "n_train": int(len(train)),
           "eval_sizes": {k: int(len(v)) for k, v in evals.items()}, "models": results}
    write_json(RESULTS / "ladder" / "val_metrics.json", out)
    pd.DataFrame(preds).to_csv(RESULTS / "ladder" / "val_predictions.csv", index=False)
    lines = [f"# Drabinka modeli — walidacja (repeats >= {MAIN_EVAL_T}, n={out['eval_sizes']['val']}); "
             f"trening: repeats >= {t_train} (n={out['n_train']})", "", METRICS_HEADER]
    for r in results:
        lines.append(metrics_row(f"{r['rung']}: {r['spec']['name']}", r["metrics"]["val"]))
    lines += ["", f"## Benchmarki w walidacji (n={out['eval_sizes']['val_benchmark']})", "", METRICS_HEADER]
    for r in results:
        if "val_benchmark" in r["metrics"]:
            lines.append(metrics_row(f"{r['rung']}: {r['spec']['name']}", r["metrics"]["val_benchmark"]))
    (RESULTS / "ladder" / "ladder_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def best_of_ladder(ladder: dict) -> dict:
    cands = [m for m in ladder["models"] if m["spec"]["kind"] != "prior"]
    return min(cands, key=lambda m: (round(m["metrics"]["val"]["font"]["mae"], 3), -m["metrics"]["val"]["font"]["exact_acc"]))


# ------------------------------------------------------------------------------------------
# Stage: supervisor's hypothesis (hold type / pull direction features)
# ------------------------------------------------------------------------------------------
def stage_hypothesis(ladder: dict, fast: bool = False) -> dict:
    df, board = load_data()
    t_train = ladder["t_train"]
    train = subset(df, ("train",), t_train)
    val = subset(df, ("val",), MAIN_EVAL_T)
    best = best_of_ladder(ladder)["spec"]
    print(f"[hypothesis] best ladder model on validation: {best['name']}")
    pairs = []
    if best["kind"] == "setnet":
        base = dict(best)
        pairs.append(("best model +/- hold attributes", base, {**base, "attributes": True}))
        pairs.append(("coordinates only (no hold identity) +/- hold attributes",
                      {**base, "hold_embedding": False}, {**base, "hold_embedding": False, "attributes": True}))
    hgb = {"kind": "sklearn", "family": "hgb", "features": "onehot+geom", "ordinal": False,
           "params": {"max_iter": 120 if fast else 400}}
    if best["kind"] == "sklearn":
        hgb = {**best, "params": {**best["params"]}}
    pairs.append(("boosting +/- hold-attribute aggregates and same-direction pair counts",
                  {**hgb}, {**hgb, "features": hgb["features"] + "+attr"}))
    pairs.append(("boosting: geometry only +/- hold attributes (no hold identity)",
                  {**hgb, "features": "geom"}, {**hgb, "features": "geom+attr"}))
    evals = {"val": val}
    rows = []
    cache: dict[str, tuple] = {}
    for title, spec_a, spec_b in pairs:
        outs = []
        for spec in (spec_a, spec_b):
            key = json.dumps(spec, sort_keys=True)
            if key not in cache:
                m = model_from_spec(spec, N_FONT, fast)
                r = fit_and_eval(m, train, evals, board, keep_predictions=True)
                cache[key] = (m.name, r.metrics["val"], r.predictions["val"][2], spec_of(m))
            outs.append(cache[key])
        (na, ma, pa, sa), (nb, mb, pb, sb) = outs
        boot = bootstrap_diff(val["grade_idx"].to_numpy(), pa, pb)
        rows.append({"comparison": title, "a": {"name": na, "spec": sa, "metrics": ma},
                     "b": {"name": nb, "spec": sb, "metrics": mb}, "bootstrap_b_minus_a": boot})
    attrs = sorted({k for h in board.holds for k in h.attrs if k != "source"})
    has_dir = any(h.facing_deg is not None for h in board.holds)
    has_type = any(h.hold_type for h in board.holds)
    main = rows[0]
    improves = main["bootstrap_b_minus_a"]["mae"]["diff"] < 0 and main["bootstrap_b_minus_a"]["mae"]["p_not_better"] < 0.05
    out = {"created_utc": _now(), "t_train": t_train, "n_val": int(len(val)),
           "attributes_available": {"expert_features": attrs, "pull_direction": has_dir, "hold_type": has_type},
           "rows": rows, "adopt_attributes_in_final_model": bool(improves),
           "rule": "adopt the attribute variant only if Font MAE improves with one-sided bootstrap p < 0.05"}
    write_json(RESULTS / "hypothesis" / "hypothesis.json", out)
    lines = ["# Hipoteza opiekuna: czy cechy chwytów (typ, kierunek) poprawiają wynik?", "",
             f"Walidacja: repeats >= {MAIN_EVAL_T}, n={out['n_val']}. Dostępne atrybuty w mapie boardu: "
             f"cechy eksperckie {attrs}, kierunek={has_dir}, typ={has_type}.", "",
             "| porównanie | A | B | exact A → B | ±1 A → B | MAE A → B | ΔMAE (B−A), 95% CI | p(B nie lepszy) |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        a, b, bt = r["a"]["metrics"]["font"], r["b"]["metrics"]["font"], r["bootstrap_b_minus_a"]["mae"]
        lines.append(f"| {r['comparison']} | {r['a']['name']} | {r['b']['name']} | {pct(a['exact_acc'])} → "
                     f"{pct(b['exact_acc'])} | {pct(a['within1_acc'])} → {pct(b['within1_acc'])} | "
                     f"{a['mae']:.3f} → {b['mae']:.3f} | {bt['diff']:+.3f} [{bt['ci95'][0]:+.3f}, {bt['ci95'][1]:+.3f}] | "
                     f"{bt['p_not_better']:.3f} |")
    (RESULTS / "hypothesis" / "hypothesis_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


# ------------------------------------------------------------------------------------------
# Stage: which attribute group carries the signal (validation only, never used for selection)
# ------------------------------------------------------------------------------------------
GROUP_LABELS_PL = {
    "crux": "typ + kierunek chwytu (CruxCoach, etykiety maszynowe) i pary kierunków z nich",
    "gradenet": "cechy eksperckie GradeNet (użyteczność w 6 kierunkach, LH/RH) i pary kierunków z nich",
    "mount": "montaż: oficjalna orientacja + zestaw chwytów",
    "pairs": "tylko pary kolejnych chwytów ciągnących w tę samą / przeciwną stronę",
    "all": "wszystkie grupy razem",
}


def stage_attributes(ladder: dict, fast: bool = False) -> dict:
    """Split the hypothesis-stage signal by attribute group, with the boosting probe, without and with hold
    identity. Validation only; the adoption rule of the hypothesis stage and the selection ignore it."""
    df, board = load_data()
    t_train = ladder["t_train"]
    train = subset(df, ("train",), t_train)
    val = subset(df, ("val",), MAIN_EVAL_T)
    hgb = {"kind": "sklearn", "family": "hgb", "ordinal": False, "params": {"max_iter": 120 if fast else 400}}
    comparisons = [("geom", f"geom+attr:{g}", g) for g in ATTRIBUTE_GROUPS] + [("geom", "geom+attr", "all")]
    comparisons.append(("onehot+geom", "onehot+geom+attr:crux", "crux"))
    cache: dict[str, tuple] = {}

    def run(features: str) -> tuple:
        if features not in cache:
            m = model_from_spec({**hgb, "features": features}, N_FONT, fast)
            r = fit_and_eval(m, train, {"val": val}, board, keep_predictions=True)
            cache[features] = (m.name, r.metrics["val"], r.predictions["val"][2])
        return cache[features]

    y = val["grade_idx"].to_numpy()
    rows = []
    for fa, fb, group in comparisons:
        (na, ma, pa), (nb, mb, pb) = run(fa), run(fb)
        rows.append({"hold_identity": fa.startswith("onehot"), "group": group,
                     "group_description": ATTRIBUTE_GROUPS.get(group, "all attribute groups together"),
                     "a": {"name": na, "metrics": ma}, "b": {"name": nb, "metrics": mb},
                     "bootstrap_b_minus_a": bootstrap_diff(y, pa, pb)})
    out = {"created_utc": _now(), "git_commit": _git_commit(), "t_train": t_train, "n_val": int(len(val)),
           "note": "validation only; not used by the hypothesis adoption rule or the model selection",
           "rows": rows}
    write_json(RESULTS / "hypothesis" / "attribute_groups.json", out)
    lines = ["# Która grupa cech chwytów niesie sygnał? (tylko walidacja)", "",
             f"Model sondujący: hgb (klasyfikacja), trening repeats >= {t_train}, walidacja repeats >= {MAIN_EVAL_T} "
             f"(n={out['n_val']}). Analiza nie wpływa na wybór modelu ani na regułę przyjęcia cech.", "",
             "| tożsamość chwytu w modelu | dodana grupa cech | exact A → B | ±1 A → B | MAE A → B | ΔMAE (B−A), 95% CI | "
             "p(B nie lepszy) |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        a, b, bt = r["a"]["metrics"]["font"], r["b"]["metrics"]["font"], r["bootstrap_b_minus_a"]["mae"]
        lines.append(f"| {'tak (one-hot)' if r['hold_identity'] else 'nie (tylko geometria)'} | "
                     f"{GROUP_LABELS_PL[r['group']]} | {pct(a['exact_acc'])} → {pct(b['exact_acc'])} | "
                     f"{pct(a['within1_acc'])} → {pct(b['within1_acc'])} | {a['mae']:.3f} → {b['mae']:.3f} | "
                     f"{bt['diff']:+.3f} [{bt['ci95'][0]:+.3f}, {bt['ci95'][1]:+.3f}] | {bt['p_not_better']:.3f} |")
    (RESULTS / "hypothesis" / "attribute_groups_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


# ------------------------------------------------------------------------------------------
# Stage: selection (frozen before the test set is touched)
# ------------------------------------------------------------------------------------------
def stage_select(threshold: dict, ladder: dict, hypothesis: dict) -> dict:
    best = best_of_ladder(ladder)
    final_spec = dict(best["spec"])
    if hypothesis.get("adopt_attributes_in_final_model"):
        final_spec = dict(hypothesis["rows"][0]["b"]["spec"])  # the attribute variant of the best model
    # Measured once on test: both priors, the best variant of every other rung (by validation MAE) and the
    # main hypothesis pair (best model with / without hold attributes).
    test_models = [m["spec"] for m in ladder["models"] if m["spec"]["kind"] == "prior"]
    for rung in sorted({m["rung"] for m in ladder["models"] if m["spec"]["kind"] != "prior"}):
        in_rung = [m for m in ladder["models"] if m["rung"] == rung]
        test_models.append(min(in_rung, key=lambda m: (round(m["metrics"]["val"]["font"]["mae"], 3),
                                                       -m["metrics"]["val"]["font"]["exact_acc"]))["spec"])
    for side in ("a", "b"):
        s = hypothesis["rows"][0][side]["spec"]
        if s["name"] not in {t["name"] for t in test_models}:
            test_models.append(s)
    sel = {
        "created_utc": _now(),
        "git_commit": _git_commit(),
        "t_train": threshold["chosen_t_train"],
        "main_eval_threshold": MAIN_EVAL_T,
        "final_model": final_spec,
        "selection_rule": "lowest Font MAE on validation (repeats >= %d) among rungs 2-4; attribute variant only if "
                          "the hypothesis test passes" % MAIN_EVAL_T,
        "final_training_data": "train + val sides, repeats >= t_train",
        "models_measured_on_test": test_models,
        "val_metrics_of_selected": best["metrics"]["val"],
    }
    write_json(RESULTS / "selection.json", sel)
    print(f"[select] final model: {final_spec['name']} (t_train={sel['t_train']})")
    return sel


# ------------------------------------------------------------------------------------------
# Stage: final measurement on the held-out test set (run once per frozen selection)
# ------------------------------------------------------------------------------------------
def stage_final(selection: dict, fast: bool = False) -> dict:
    sel_bytes = (RESULTS / "selection.json").read_bytes()
    (RESULTS / "final").mkdir(parents=True, exist_ok=True)
    df, board = load_data()
    if fast:  # smoke run: never touch the held-out test set; validation stands in for it
        train = subset(df, ("train",), selection["t_train"])
        evals = _eval_sets(df, ("val",), "test")
    else:
        train = subset(df, ("train", "val"), selection["t_train"])
        evals = _eval_sets(df, ("test",), "test")
    print(f"[final] training on train+val (n={len(train)}), measuring once on test (n={len(evals['test'])})")
    rows, final_model, final_res = [], None, None
    for spec in selection["models_measured_on_test"]:
        m = model_from_spec(spec, N_FONT, fast)
        keep = spec["name"] == selection["final_model"]["name"]
        r = fit_and_eval(m, train, evals, board, keep_predictions=True)
        rows.append({"spec": spec_of(m), "metrics": r.metrics, "seconds": r.seconds})
        if keep:
            final_model, final_res = m, r
    if final_model is None:  # the final model is an attribute variant not in the list
        final_model = model_from_spec(selection["final_model"], N_FONT, fast)
        final_res = fit_and_eval(final_model, train, evals, board, keep_predictions=True)
        rows.append({"spec": spec_of(final_model), "metrics": final_res.metrics, "seconds": final_res.seconds})
    _save_final_model(final_model, selection, final_res, len(train))
    ids, yt, yp, proba = final_res.predictions["test"]
    pd.DataFrame({"problem_id": ids, "y_true": [FONT_GRADES[i] for i in yt], "y_pred": [FONT_GRADES[i] for i in yp],
                  **{f"p_{g}": proba[:, k] for k, g in enumerate(FONT_GRADES)}}).to_csv(
        RESULTS / "final" / "test_predictions_final_model.csv", index=False)
    out = {
        "created_utc": _now(),
        "git_commit": _git_commit(),
        "selection_sha256": hashlib.sha256(sel_bytes).hexdigest(),
        "test_ids_sha256": json.loads((SPLIT_DIR / "split_manifest.json").read_text())["sha256"]["test"],
        "n_train_final": int(len(train)),
        "eval_sizes": {k: int(len(v)) for k, v in evals.items()},
        "final_model": selection["final_model"]["name"],
        "rows": rows,
    }
    write_json(RESULTS / "final" / "test_metrics.json", out)
    for name in ("test", "test_benchmark"):
        if name in final_res.metrics:
            plot_confusion(final_res.metrics[name]["confusion_font"]["matrix"], FONT_LABELS,
                           f"{out['final_model']} — {name} (n={out['eval_sizes'][name]})",
                           RESULTS / "final" / f"confusion_{name}.png")
    lines = [f"# Końcowy pomiar na zbiorze testowym (jednorazowy)", "",
             f"Trening: train+val, repeats >= {selection['t_train']} (n={out['n_train_final']}). "
             f"Test: repeats >= {MAIN_EVAL_T} (n={out['eval_sizes']['test']}). Model końcowy: **{out['final_model']}**.",
             f"sha256(test_ids.txt) = `{out['test_ids_sha256']}`; sha256(selection.json) = `{out['selection_sha256']}`.",
             "", METRICS_HEADER]
    for r in rows:
        lines.append(metrics_row(r["spec"]["name"], r["metrics"]["test"]))
    for slice_name in ("test_benchmark", "test_nonbenchmark", "test_r1", "test_r10", "test_r20"):
        lines += ["", f"## {slice_name} (n={out['eval_sizes'][slice_name]})", "", METRICS_HEADER]
        for r in rows:
            if slice_name in r["metrics"]:
                lines.append(metrics_row(r["spec"]["name"], r["metrics"][slice_name]))
    (RESULTS / "final" / "test_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def _save_final_model(model, selection: dict, res, n_train: int) -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    board_ids = load_data()[1].ids
    if isinstance(model, SetNetModel):
        model.save(str(MODELS_DIR / "grade_model"), board_ids, list(FONT_GRADES))
        artifact = "grade_model.pt"
    else:
        import pickle

        with open(MODELS_DIR / "grade_model.pkl", "wb") as f:
            pickle.dump(model, f)
        artifact = "grade_model.pkl"
    card = {
        "artifact": artifact,
        "model": model.describe(),
        "spec": spec_of(model),
        "classes": list(FONT_GRADES),
        "trained_utc": _now(),
        "git_commit": _git_commit(),
        "training_data": {"source": "MoonBoard 2016 (GradeNet scrape), sides train+val",
                          "min_repeats": selection["t_train"], "n": n_train,
                          "problems_csv_sha256": hashlib.sha256(PROBLEMS_CSV.read_bytes()).hexdigest()},
        "validation_metrics": selection["val_metrics_of_selected"],
        "test_metrics": {k: {s: v[s] for s in ("font", "v")} for k, v in res.metrics.items()},
        "board_map": "board/moonboard2016.json",
    }
    write_json(MODELS_DIR / "model_card.json", card)


# ------------------------------------------------------------------------------------------
# Stage: literature comparison on the GradeNet / PointGrade split
# ------------------------------------------------------------------------------------------
def stage_literature(selection: dict, fast: bool = False) -> dict:
    df_all = pd.read_csv(PROBLEMS_CSV, dtype={"problem_id": str, "user_grade_font": str}, keep_default_na=False)
    board = load_data()[1]
    split = json.loads(GRADENET_SPLIT_JSON.read_text())
    if "extra_routes" not in split:
        raise RuntimeError(f"{GRADENET_SPLIT_JSON} predates extra_routes: re-run the prepare stage")
    extra = pd.DataFrame([{"problem_id": pid, **r} for pid, r in split["extra_routes"].items()],
                         columns=["problem_id", "start", "mid", "end"])
    cols = ["problem_id", "start", "mid", "end"]
    by_id = pd.concat([df_all[cols], extra[cols]], ignore_index=True).set_index("problem_id")
    vidx = {g: i for i, g in enumerate(GRADENET_V_CLASSES)}
    parts = {}
    for part in ("train", "dev", "test"):
        absent = [p for p in split[part] if p not in by_id.index]
        if absent:
            raise RuntimeError(f"{len(absent)} {part} problems of the GradeNet split have no route, e.g. {absent[:3]}")
        d = by_id.loc[split[part]].reset_index()
        d["v_idx"] = [vidx[g] for g in split[f"{part}_labels_v"]]
        parts[part] = d
    merged = {k: int(parts[k]["problem_id"].isin(split["extra_routes"]).sum()) for k in parts}
    # leakage check of the published split: a test problem whose holds also form a training problem,
    # once with the start/middle/top roles and once ignoring them
    from climbvision.data.split import hold_key, role_key

    leak = {}
    for name, key in (("with_roles", role_key), ("ignoring_roles", hold_key)):
        train_keys = set(parts["train"].apply(key, axis=1))
        leak[name] = int(parts["test"].apply(key, axis=1).isin(train_keys).sum())
    n_v = len(GRADENET_V_CLASSES)
    final = selection["final_model"]
    specs = [
        {"kind": "prior", "prior": "majority", "name": "prior_majority"},
        {"kind": "sklearn", "family": "hgb", "features": "onehot+geom", "ordinal": False,
         "params": {"max_iter": 120 if fast else 400}, "name": "hgb[onehot+geom]"},
    ]
    if final["kind"] == "setnet":
        for head in ("ce", "coral"):
            specs.append({**final, "head": head, "name": final["name"].rsplit("-", 1)[0] + f"-{head}"})
    elif final not in specs:
        specs.append(final)
    rows = []
    for spec in specs:
        m = model_from_spec(spec, n_v, fast)
        tr = parts["train"]
        m.fit(routes_from_df(tr), tr["v_idx"].to_numpy(), board)
        res = {"spec": spec_of(m)}
        # smoke runs never read the test split: dev stands in for it
        for name, part in (("dev", "dev"), ("test", "dev" if fast else "test")):
            d = parts[part]
            pred = m.predict(routes_from_df(d), board)
            res[name] = evaluate_v_classes(d["v_idx"].to_numpy(), pred, list(GRADENET_V_CLASSES))
        rows.append(res)
        print(f"  [literature] {m.name}: test exact={res['test']['v']['exact_acc']:.4f} "
              f"w1={res['test']['v']['within1_acc']:.4f} f1={res['test']['v']['macro_f1']:.4f}", flush=True)
    published = [
        {"method": "GradeNet (Duh & Chang 2021), as reported in PointGrade Table 1", "test_acc": 0.4778,
         "test_within1": 0.8698, "test_f1": 0.2347},
        {"method": "XGBoost Regressor (PointGrade Table 1)", "test_acc": 0.4465, "test_within1": 0.8570, "test_f1": 0.2016},
        {"method": "PointGrade (Stotz et al. 2026), Table 1 'Ours'", "test_acc": 0.5418, "test_within1": 0.8801,
         "test_f1": 0.2750},
        {"method": "PointGrade 'Ours (No Hold Geometry)', Table 1", "test_acc": 0.5242, "test_within1": 0.8496,
         "test_f1": 0.1900},
    ]
    out = {"created_utc": _now(), "split_sizes": {k: int(len(v)) for k, v in parts.items()},
           "split_source": split["source"],
           "problems_with_merged_hold_entries": merged,
           "test_problems_whose_holds_also_form_a_train_problem": leak,
           "run_after_selection_frozen": True,
           "published_reference": {"source": "https://arxiv.org/abs/2609.17770 (Table 1)", "rows": published},
           "ours": rows}
    write_json(RESULTS / "literature" / "gradenet_split.json", out)
    lines = ["# Porównanie z literaturą na podziale GradeNet/PointGrade (V4–V13, 10 klas)", "",
             f"Podział: train {out['split_sizes']['train']}, dev {out['split_sizes']['dev']}, test "
             f"{out['split_sizes']['test']} (pliki ze {split['source']}). W surowych danych "
             f"{merged['train']} tras train, {merged['dev']} dev i {merged['test']} test ma powtórzony wpis chwytu: "
             f"scalamy powtórzenia, żeby ocenić model na dokładnie tym samym podziale. W teście "
             f"{leak['with_roles']} tras ma ten sam zestaw chwytów z tymi samymi rolami (start/środek/top) co jakaś "
             f"trasa treningowa, a {leak['ignoring_roles']} ten sam zestaw chwytów bez względu na role. Eksperyment "
             f"uruchamiamy po zamrożeniu wyboru modelu (results/selection.json), więc nie wpływa na ten wybór.", "",
             "| metoda | test exact | test ±1 | test F1 (macro) | źródło |", "|---|---|---|---|---|"]
    for p in published:
        lines.append(f"| {p['method']} | {pct(p['test_acc'])} | {pct(p['test_within1'])} | {p['test_f1']:.4f} | "
                     f"arXiv:2609.17770, Tabela 1 |")
    for r in rows:
        t = r["test"]["v"]
        lines.append(f"| nasz: {r['spec']['name']} | {pct(t['exact_acc'])} | {pct(t['within1_acc'])} | "
                     f"{t['macro_f1']:.4f} | results/literature/gradenet_split.json |")
    (RESULTS / "literature" / "literature_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


# ------------------------------------------------------------------------------------------
# Stage: error analysis (validation predictions of the selected model + final test predictions)
# ------------------------------------------------------------------------------------------
def stage_errors(selection: dict) -> dict:
    df, board = load_data()
    vp = pd.read_csv(RESULTS / "ladder" / "val_predictions.csv", dtype={"problem_id": str})
    name = selection["final_model"]["name"]
    col = name if name in vp.columns else selection["final_model"]["name"].replace("+attr", "")
    v = vp[["problem_id", "y_true", col]].rename(columns={col: "y_pred"}).merge(df, on="problem_id")
    v["err"] = v["y_pred"] - v["y_true"]
    v["abs_err"] = v["err"].abs()

    def table(group_col: str, bins=None, labels=None) -> list[dict]:
        g = pd.cut(v[group_col], bins=bins, labels=labels, right=False) if bins is not None else v[group_col]
        rows = []
        for k, s in v.groupby(g, observed=True):
            rows.append({group_col: str(k), "n": int(len(s)), "exact": float((s["err"] == 0).mean()),
                         "within1": float((s["abs_err"] <= 1).mean()), "mae": float(s["abs_err"].mean()),
                         "mean_signed_error": float(s["err"].mean())})
        return rows

    v["true_grade"] = [FONT_GRADES[i] for i in v["y_true"]]
    per_grade = table("true_grade")
    per_grade.sort(key=lambda r: FONT_INDEX[r["true_grade"]])
    out = {
        "model": col,
        "per_true_grade": per_grade,
        "by_n_holds": table("n_holds", bins=[0, 5, 7, 9, 11, 30], labels=["3-4", "5-6", "7-8", "9-10", "11+"]),
        "by_repeats": table("repeats", bins=[5, 10, 20, 50, 100, 10**9], labels=["5-9", "10-19", "20-49", "50-99", "100+"]),
        "by_benchmark": table("is_benchmark"),
        "by_two_start": table("n_start"),
        "worst": v.sort_values("abs_err", ascending=False).head(25)[
            ["problem_id", "name", "url", "true_grade", "y_pred", "repeats", "is_benchmark", "n_holds", "start", "mid", "end"]
        ].assign(y_pred=lambda d: [FONT_GRADES[i] for i in d["y_pred"]]).to_dict("records"),
    }
    with_ug = v[(v["user_grade_font"] != "") & (v["repeats"] >= 20)]
    if len(with_ug):
        ug = np.array([FONT_INDEX[g] for g in with_ug["user_grade_font"]])
        out["vs_user_grade_r20"] = {
            "n": int(len(with_ug)),
            "model_equals_setter_grade": float((with_ug["y_pred"] == with_ug["y_true"]).mean()),
            "model_equals_user_grade": float((with_ug["y_pred"].to_numpy() == ug).mean()),
            "setter_equals_user_grade": float((with_ug["y_true"].to_numpy() == ug).mean()),
            "model_mae_vs_user_grade": float(np.abs(with_ug["y_pred"].to_numpy() - ug).mean()),
            "model_mae_vs_setter_grade": float(np.abs(with_ug["y_pred"] - with_ug["y_true"]).mean()),
        }
    write_json(RESULTS / "error_analysis" / "val_error_analysis.json", out)
    lines = [f"# Analiza błędów — model {col}, walidacja (repeats >= {MAIN_EVAL_T}, n={len(v)})", "",
             "## Według prawdziwej wyceny", "", "| wycena | n | exact | ±1 | MAE | średni błąd ze znakiem |",
             "|---|---|---|---|---|---|"]
    for r in per_grade:
        lines.append(f"| {r['true_grade']} | {r['n']} | {pct(r['exact'])} | {pct(r['within1'])} | {r['mae']:.3f} | "
                     f"{r['mean_signed_error']:+.3f} |")
    for key, title in (("by_n_holds", "Według liczby chwytów"), ("by_repeats", "Według liczby przejść"),
                       ("by_benchmark", "Benchmark"), ("by_two_start", "Liczba chwytów startowych")):
        lines += ["", f"## {title}", "", "| grupa | n | exact | ±1 | MAE | średni błąd ze znakiem |",
                  "|---|---|---|---|---|---|"]
        for r in out[key]:
            k = [x for x in r if x not in ("n", "exact", "within1", "mae", "mean_signed_error")][0]
            lines.append(f"| {r[k]} | {r['n']} | {pct(r['exact'])} | {pct(r['within1'])} | {r['mae']:.3f} | "
                         f"{r['mean_signed_error']:+.3f} |")
    if "vs_user_grade_r20" in out:
        u = out["vs_user_grade_r20"]
        lines += ["", f"## Model a wycena społeczności (trasy z user grade i >= 20 przejść, n={u['n']})", "",
                  f"- model = wycena autora: {pct(u['model_equals_setter_grade'])}",
                  f"- model = wycena użytkowników: {pct(u['model_equals_user_grade'])}",
                  f"- autor = użytkownicy: {pct(u['setter_equals_user_grade'])}",
                  f"- MAE modelu względem autora / użytkowników: {u['model_mae_vs_setter_grade']:.3f} / "
                  f"{u['model_mae_vs_user_grade']:.3f}"]
    lines += ["", "## 25 największych błędów", "", "| id | nazwa | prawda | model | przejścia | benchmark | chwyty |",
              "|---|---|---|---|---|---|---|"]
    for r in out["worst"]:
        holds = f"S: {r['start']} / M: {r['mid']} / T: {r['end']}"
        lines.append(f"| [{r['problem_id']}]({r['url']}) | {r['name']} | {r['true_grade']} | {r['y_pred']} | "
                     f"{r['repeats']} | {r['is_benchmark']} | {holds} |")
    (RESULTS / "error_analysis" / "val_error_analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
