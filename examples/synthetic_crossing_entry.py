#!/usr/bin/env python3
"""Synthetic crossing-entry example: features, fitting and scoring on INVENTED scenes.

    python examples/synthetic_crossing_entry.py

Runs the vendored `entry_features`, `entry_models` and `entry_evaluate` modules (unmodified) end to end on random synthetic
scenes: six forecast paths per scene, a crossing zone, a raw entry mass, calibration fits on a development set and scoring on a
separate test set. Everything is generated from a fixed seed. It contains no Argoverse 2 data, and its numbers say nothing
about the held-out results in docs/crossing-entry.md: the synthetic scenes are built so the forecasts are informative.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np                                                   # noqa: E402
from thesis_safety.entry_evaluate import evaluate, gate1, gate2       # noqa: E402
from thesis_safety.entry_features import features                    # noqa: E402
from thesis_safety.entry_models import fit_all, predict_all           # noqa: E402

SEED, DT, RADIUS_M = 42, 0.1, 3.0
ZONE = np.zeros(2)                                                   # zone centre; the focal vehicle starts on the +x axis


def make_scene(rng, group):
    """One invented scene: a vehicle heading for the zone at an observed speed; six forecast paths with their own speeds."""
    distance = rng.uniform(8.0, 60.0)
    speed = rng.choice([0.0, rng.uniform(1.0, 10.0)], p=[0.2, 0.8])          # observed closing speed (m/s); 0 = stationary
    start = np.array([distance, 0.0])
    t = np.arange(1, 61) * DT
    mode_speed = np.maximum(speed * (1.0 + rng.normal(0.0, 0.25, 6)), 0.0)
    modes = np.stack([start + np.outer(t, [-s, 0.0]) + np.c_[np.zeros(60), 0.4 * np.sin(t + k)] for k, s in enumerate(mode_speed)])
    conf = rng.dirichlet(np.full(6, 2.0))
    true_speed = max(speed * (1.0 + rng.normal(0.0, 0.25)), 0.0)             # the "real" future, drawn the same way as one mode
    entered = float(true_speed > 0 and (distance - RADIUS_M) / true_speed <= 3.0)
    f = features(modes, conf, ZONE, RADIUS_M)
    t_zone = (distance - RADIUS_M) / speed if speed > 0.1 else None
    row = {"focal_distance_m": distance, "approach_speed_mps": speed, "t_zone_s": t_zone, "strict_sensitivity": False,
           "turn_ahead_flag": False, **{k: f[k] for k in ("f1_entry_mass", "f2_entropy", "f3_variance_m2", "f4_max_confidence")}}
    return row, entered, group


def make_set(rng, n, n_groups):
    out = [make_scene(rng, int(rng.integers(n_groups))) for _ in range(n)]
    return [r for r, _, _ in out], np.array([y for _, y, _ in out]), np.array([g for _, _, g in out])


def main():
    rng = np.random.default_rng(SEED)
    dev_rows, dev_y, _ = make_set(rng, 200, 40)
    test_rows, test_y, test_groups = make_set(rng, 300, 60)
    print("SYNTHETIC EXAMPLE (invented scenes, no real data; not the AV2 results)")
    print(f"development: {len(dev_y)} scenes, {int(dev_y.sum())} entries | test: {len(test_y)} scenes, {int(test_y.sum())} entries")
    assert gate1(len(dev_y), len(test_y))["proceed"] and gate2(dev_y)["proceed"]

    bundle = fit_all(dev_rows, dev_y)                                # fitted on development scenes only
    preds = predict_all(bundle, test_rows)                            # B, B2, M1 (raw mass), M2, M3, prevalence, R
    res = evaluate(test_rows, test_y, preds, test_groups)

    names = {"B": "observed motion", "M1": "raw entry mass", "M2": "mass-only calibration", "M3": "four-feature model", "prevalence": "constant prevalence"}
    print("\nmodel       description              Brier   log loss  AUROC   (lower Brier and log loss are better)")
    for k, label in names.items():
        m = res["metrics"][k]
        print(f"{k:<11} {label:<24} {m['brier']:.4f}  {m['log_loss']:.3f}     {m['auroc']:.3f}")
    p = res["primary"]
    print(f"\nBrier(M2) - Brier(M3), positive favours the four-feature model: {p['difference']:+.4f}  "
          f"95% interval over {p['groups']} location groups [{p['ci95'][0]:+.4f}, {p['ci95'][1]:+.4f}]")

    # checks: the plumbing behaves, not a scientific claim
    assert res["n"] == 300 and np.isfinite([m["brier"] for m in res["metrics"].values()]).all()
    assert res["metrics"]["M1"]["brier"] < res["metrics"]["prevalence"]["brier"]
    assert res["metrics"]["M2"]["brier"] < res["metrics"]["prevalence"]["brier"]
    assert all(0.0 <= v <= 1.0 for v in preds["M2"])
    print("\nchecks passed (synthetic data: these numbers do not describe real driving)")


if __name__ == "__main__":
    main()
