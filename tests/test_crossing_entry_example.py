"""Tests for the synthetic crossing-entry example and the vendored entry modules. Synthetic data only; no real data, no network."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "examples"))

import numpy as np                                          # noqa: E402
from thesis_safety.entry_evaluate import brier, paired_difference   # noqa: E402
from thesis_safety.entry_features import features           # noqa: E402
from thesis_safety.entry_models import fit_logistic, predict_logistic, time_to_zone  # noqa: E402


def _paths(n_enter):
    """Six straight paths towards a zone at the origin; the first n_enter reach it within 3 s."""
    t = np.arange(1, 61)[:, None] * 0.1
    start = np.array([20.0, 0.0])
    return np.stack([start + t * np.array([-(8.0 if k < n_enter else 1.0), 0.0]) for k in range(6)])


def test_raw_entry_mass_is_summed_confidence_of_entering_paths():
    p = np.array([0.30, 0.25, 0.15, 0.10, 0.10, 0.10])
    f = features(_paths(2), p, np.zeros(2))
    assert abs(f["f1_entry_mass"] - 0.55) < 1e-12
    assert abs(f["f1_entry_mass"] + f["late_mass"] + f["no_entry_mass"] - 1.0) < 1e-12


def test_time_to_zone_encoding():
    assert time_to_zone(23.0, 5.0) == 4.0
    assert time_to_zone(23.0, 0.0) == 10.0 and time_to_zone(23.0, -3.0) == 10.0


def test_logistic_fit_is_deterministic_and_calibrated_on_easy_data():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(400, 1))
    y = (x[:, 0] + rng.normal(scale=0.5, size=400) > 0).astype(float)
    a, b = fit_logistic(x, y), fit_logistic(x, y)
    assert a == b
    p = predict_logistic(a, x)
    assert brier(p, y) < 0.15 and ((p > 0.5) == (y > 0.5)).mean() > 0.8


def test_paired_difference_is_zero_for_identical_predictions():
    y = np.array([0, 1, 0, 1, 1, 0.0])
    p = np.array([0.2, 0.7, 0.1, 0.9, 0.6, 0.3])
    r = paired_difference(p, p, y, np.array([0, 0, 1, 1, 2, 2]))
    assert r["difference"] == 0.0 and r["ci95"] == [0.0, 0.0]


def test_example_script_runs_and_is_labelled_synthetic():
    out = subprocess.run([sys.executable, "-B", str(ROOT / "examples" / "synthetic_crossing_entry.py")],
                         capture_output=True, text=True, check=True).stdout
    assert out.startswith("SYNTHETIC EXAMPLE") and "checks passed" in out
    expected = (ROOT / "examples" / "expected_output" / "crossing_entry_output.txt").read_text()
    assert out == expected
