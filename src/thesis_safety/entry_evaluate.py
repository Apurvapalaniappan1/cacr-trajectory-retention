"""Metrics, paired cluster bootstrap, operational floors (G1, G2) and expected precision (G3). Pure functions."""
import math

import numpy as np

SMALLEST_DIFFERENCE = 0.02
FLOOR_DEV_SCENES, FLOOR_TEST_SCENES, FLOOR_DEV_RARER, FLOOR_DEV_RARER_UNQUALIFIED, FLOOR_TEST_RARER = 100, 100, 20, 40, 10
LOG_CLIP = 1e-6


def brier(p, y) -> float:
    return float(np.mean((np.asarray(p, float) - np.asarray(y, float)) ** 2))


def log_loss(p, y) -> float:
    p, y = np.clip(np.asarray(p, float), LOG_CLIP, 1 - LOG_CLIP), np.asarray(y, float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def auroc(p, y):
    p, y = np.asarray(p, float), np.asarray(y, int)
    pos, neg = p[y == 1], p[y == 0]
    if not len(pos) or not len(neg):
        return None
    return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg)))


def average_precision(p, y):
    """Step-wise average precision over distinct score thresholds (tied scores enter together)."""
    p, y = np.asarray(p, float), np.asarray(y, int)
    if not y.sum():
        return None
    ap, last = 0.0, 0.0
    for t in sorted(set(p.tolist()), reverse=True):
        sel = p >= t
        recall = y[sel].sum() / y.sum()
        ap += (recall - last) * y[sel].mean()
        last = recall
    return float(ap)


def reliability(p, y, bins: int = 10) -> dict:
    p, y = np.asarray(p, float), np.asarray(y, float)
    idx = np.minimum((bins * p).astype(int), bins - 1)
    rows = [{"bin": b, "n": int((idx == b).sum()), "mean_p": float(p[idx == b].mean()), "event_rate": float(y[idx == b].mean())}
            for b in range(bins) if (idx == b).any()]
    return {"bins": rows, "ece": float(sum(r["n"] * abs(r["event_rate"] - r["mean_p"]) for r in rows) / len(y))}


def paired_difference(p_ref, p_new, y, groups, replicates: int = 2000, seed: int = 42) -> dict:
    """Mean of (p_ref - y)^2 - (p_new - y)^2; positive favours p_new. Whole groups are resampled."""
    y = np.asarray(y, float)
    d = (np.asarray(p_ref, float) - y) ** 2 - (np.asarray(p_new, float) - y) ** 2
    names, inverse = np.unique(np.asarray(groups), return_inverse=True)
    totals, sizes = np.bincount(inverse, weights=d), np.bincount(inverse)
    pick = np.random.default_rng(seed).integers(0, len(names), size=(replicates, len(names)))
    boot = totals[pick].sum(1) / sizes[pick].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"difference": float(d.mean()), "ci95": [float(lo), float(hi)], "sd_per_scene": float(d.std(ddof=1)) if len(d) > 1 else 0.0,
            "scenes": len(d), "groups": len(names), "scenes_with_nonzero_difference": int(np.sum(np.abs(d) > 1e-12))}


# ---- planning --------------------------------------------------------------------------------------------------------------------

def half_width(sd: float, n: int, design_effect: float = 1.0) -> float:
    return 1.96 * sd * math.sqrt(design_effect / n)


def scenes_for_half_width(sd: float, target: float, design_effect: float = 1.0) -> int:
    return int(math.ceil(design_effect * (1.96 * sd / target) ** 2))


def gate1(n_development: int, n_test: int) -> dict:
    """Operational floor on eligible counts only. Passing says nothing about precision."""
    ok = n_development >= FLOOR_DEV_SCENES and n_test >= FLOOR_TEST_SCENES
    return {"gate": "G1", "proceed": ok, "development": n_development, "test": n_test}


def gate2(y_development) -> dict:
    """Operational floor on development outcomes."""
    y = np.asarray(y_development, int)
    rarer = int(min(y.sum(), len(y) - y.sum()))
    return {"gate": "G2", "proceed": rarer >= FLOOR_DEV_RARER, "rarer_class": rarer,
            "primary_label": "as planned" if rarer >= FLOOR_DEV_RARER_UNQUALIFIED else "exploratory"}


def gate3(sd_per_scene: float, n_test: int, design_effect: float = 1.0) -> dict:
    """Expected precision of the primary comparison; informs the reader and does not block."""
    hw = half_width(sd_per_scene, n_test, design_effect)
    return {"gate": "G3", "expected_half_width": hw, "target": SMALLEST_DIFFERENCE, "precision_target_expected": hw <= SMALLEST_DIFFERENCE,
            "scenes_needed_for_target": scenes_for_half_width(sd_per_scene, SMALLEST_DIFFERENCE, design_effect)}


def evaluate(rows, y, predictions: dict, groups) -> dict:
    """rows: population rows (for strata); predictions: name -> array aligned with y."""
    y = np.asarray(y, int)
    metrics = {name: {"brier": brier(p, y), "log_loss": log_loss(p, y), "auroc": auroc(p, y), "average_precision": average_precision(p, y),
                      "reliability": reliability(p, y)} for name, p in predictions.items() if name != "R"}
    contrasts = {f"{a}_minus_{b}": paired_difference(predictions[a], predictions[b], y, groups)
                 for a, b in (("M2", "M3"), ("B", "M2"), ("M1", "M2"))}
    rule = predictions["R"].astype(int)
    t = lambda r: r["t_zone_s"]
    strata = {"t_zone < 2 s": lambda r: t(r) is not None and t(r) < 2, "2-4 s": lambda r: t(r) is not None and 2 <= t(r) <= 4,
              "> 4 s": lambda r: t(r) is not None and t(r) > 4, "not approaching": lambda r: t(r) is None,
              "mass 0 or 1": lambda r: r["f1_entry_mass"] <= 1e-9 or r["f1_entry_mass"] >= 1 - 1e-9,
              "strict zone": lambda r: r["strict_sensitivity"], "without turn-ahead flag": lambda r: not r["turn_ahead_flag"]}
    sub = {}
    for name, keep in strata.items():
        i = np.array([bool(keep(r)) for r in rows])
        sub[name] = {"n": int(i.sum()), "entries": int(y[i].sum()),
                     "brier": {m: brier(p[i], y[i]) for m, p in predictions.items() if m != "R"} if i.any() else None}
    rarer = int(min(y.sum(), len(y) - y.sum()))
    return {"n": len(y), "entries": int(y.sum()), "status": "primary" if rarer >= FLOOR_TEST_RARER else "descriptive only: too few of one class",
            "primary": contrasts["M2_minus_M3"], "contrasts": contrasts, "metrics": metrics, "strata": sub,
            "rule_R_descriptive": {"agree": int((rule == y).sum()), "true_yes": int((rule & y).sum()), "false_yes": int((rule & (1 - y)).sum()),
                                   "false_no": int(((1 - rule) & y).sum()), "true_no": int(((1 - rule) & (1 - y)).sum())}}
