"""Tests for the synthetic quick start. They run the vendored selector; no real data and no network."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "examples"))

import numpy as np                                    # noqa: E402
from thesis_safety.cacr import CACRParameters, select  # noqa: E402
from synthetic_scene import make_scene                  # noqa: E402


def test_selection_on_synthetic_scene():
    modes, p, hist = make_scene()
    res = select(modes, p, hist, CACRParameters())
    assert res.top2 == (2, 3)
    assert res.selected == (2, 0)
    assert res.rescued
    assert res.conflict.tolist() == [True, False, False, False, False, False]
    assert abs(res.delta_p - 0.16) < 1e-9
    assert res.trajectories.shape == (2, 60, 2)


def test_scene_is_deterministic():
    a, b = make_scene(), make_scene()
    assert all(np.array_equal(x, y) for x, y in zip(a, b))


def test_without_a_flagged_low_mode_cacr_equals_top2():
    modes, p, hist = make_scene()
    modes = modes.copy()
    modes[0] += np.array([0.0, 20.0])                   # move mode 0 far away: nothing to rescue
    res = select(modes, p, hist)
    assert not res.rescued and res.selected == res.top2 == (2, 3) and res.delta_p == 0.0


def test_quickstart_script_runs_and_writes_plot(tmp_path):
    out = subprocess.run([sys.executable, "-B", str(ROOT / "examples" / "synthetic_quickstart.py"), "--out", str(tmp_path)],
                         capture_output=True, text=True, check=True).stdout
    assert "SYNTHETIC EXAMPLE" in out and "CACR                   : [2, 0]" in out
    assert (tmp_path / "quickstart_plot.png").stat().st_size > 10_000
