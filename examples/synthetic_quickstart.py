#!/usr/bin/env python3
"""Quick start: run the CACR selector on a SYNTHETIC scene and plot the result.

    python examples/synthetic_quickstart.py [--out DIR]

Runs `thesis_safety.cacr.select` (the vendored selector, unmodified), prints the six modes, the Top-2 and CACR selections and the
confidence mass given up, checks the expected result, and writes `quickstart_plot.png` into DIR (default: ./quickstart_out).
The scene is invented (see synthetic_scene.py); it contains no real data.
"""
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE))

import numpy as np                                    # noqa: E402
from thesis_safety.cacr import CACRParameters, select  # noqa: E402
from thesis_safety.ranking import rank_order           # noqa: E402
from synthetic_scene import DT, FOCAL_START, make_scene  # noqa: E402

COL = {"kept": "#0072B2", "drop": "#D55E00", "add": "#009E73", "other": "#8c8c8c"}


def run():
    modes, p, ego_history = make_scene()
    params = CACRParameters()                           # H = 3 s, w = 0.5 s, delta = 5 m (strict), alpha = 0.1, M = 6, K = 2
    return modes, p, ego_history, params, select(modes, p, ego_history, params)


def report(p, params, res):
    order = [int(k) for k in rank_order(p)]
    lines = ["SYNTHETIC EXAMPLE (invented numbers, no real data)",
             f"CACR parameters: horizon {params.horizon_s} s, window {params.window_s} s, delta {params.delta_m} m (strict <), alpha {params.alpha}, M={params.modes}, K={params.keep}",
             "", "mode  confidence  rank  min distance (m)  closest at (s)  flagged  Top-2  CACR"]
    for k in range(6):
        lines.append(f"  {k}      {p[k]:.3f}      {order.index(k) + 1}        {res.min_distance_m[k]:6.2f}            {res.closest_time_s[k]:.1f}        "
                     f"{'yes' if res.conflict[k] else 'no ':3s}    {'keep' if k in res.top2 else '-   '}   {'keep' if k in res.selected else '-'}")
    dropped = [k for k in res.top2 if k not in res.selected]
    added = [k for k in res.selected if k not in res.top2]
    lines += ["", f"Top-2 (confidence only): {list(res.top2)}",
              f"CACR                   : {list(res.selected)}   rescued = {res.rescued}",
              f"mode {res.selected[0]} stays; mode {dropped[0]} is replaced by mode {added[0]}" if dropped else "no swap",
              f"confidence mass given up: {res.delta_p:.4f} (Top-2 mass {p[list(res.top2)].sum():.4f} -> CACR mass {res.confidences.sum():.4f})"]
    return "\n".join(lines)


def check(res):
    """The synthetic scene is built so that this is the result; fail loudly if the selector ever disagrees."""
    assert res.top2 == (2, 3), res.top2
    assert res.selected == (2, 0), res.selected
    assert res.rescued and res.conflict.tolist() == [True, False, False, False, False, False]
    assert abs(res.delta_p - 0.16) < 1e-9, res.delta_p


def plot(modes, p, ego_history, params, res, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from thesis_safety.ego_reference import constant_velocity_reference
    ref = constant_velocity_reference(ego_history, window_steps=round(params.window_s / DT)).positions
    role = {k: ("kept" if k in res.top2 and k in res.selected else "drop" if k in res.top2 else "add" if k in res.selected else "other") for k in range(6)}
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.5, 1]})
    ax.plot(ego_history[:, 0], ego_history[:, 1], color="#222", lw=2.5, label="ego observed")
    ax.plot(ref[:, 0], ref[:, 1], color="#222", lw=1.2, ls=":", label="ego reference (constant velocity)")
    steps = round(params.horizon_s / DT)
    for k in range(6):
        c = COL[role[k]]
        ax.plot(modes[k, :, 0], modes[k, :, 1], color=c, lw=2.8 if role[k] != "other" else 1.4, ls="--" if role[k] == "drop" else "-", alpha=0.9 if role[k] != "other" else 0.6)
        j = int(round(res.closest_time_s[k] / DT)) - 1
        ax.plot(*modes[k, j], "o", mfc="none", mec=c, ms=9, mew=1.8)
        ax.plot([], [], color=c, lw=2.8 if role[k] != "other" else 1.4, ls="--" if role[k] == "drop" else "-",
                label=f"mode {k}  p={p[k]:.2f}  d_min={res.min_distance_m[k]:.1f} m" + {"kept": "  (Top-2 and CACR)", "drop": "  (Top-2, dropped by CACR)", "add": "  (added by CACR)", "other": ""}[role[k]])
    r3 = ref[steps - 1]
    ax.add_patch(plt.Circle(r3, params.delta_m, fill=False, ls="--", ec="#444", lw=1.3))
    ax.plot(*r3, "s", color="#222", ms=7)
    ax.text(r3[0], r3[1] + params.delta_m + 0.5, "5 m around the ego reference at t = 3 s", ha="center", fontsize=8.5, color="#444")
    ax.plot(*FOCAL_START, "D", mfc="white", mec="#555", ms=7)
    ax.annotate("focal agent at t = 0", tuple(FOCAL_START), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8.5)
    ax.set_aspect("equal"); ax.set_xlabel("ego-frame x (m)"); ax.set_ylabel("ego-frame y (m)"); ax.set_ylim(-13, 8); ax.set_xlim(-24, 26)
    ax.set_title(f"SYNTHETIC: Top-2 {list(res.top2)} vs CACR {list(res.selected)}  (blue stays, orange dashed dropped, green added)", fontsize=9.5)
    ax.legend(loc="lower left", fontsize=7.5, frameon=False); ax.grid(alpha=0.25)
    t = np.arange(1, 61) * DT
    d = np.linalg.norm(modes - ref[None], axis=2)
    bx.axvspan(0, params.horizon_s, color="#0072B2", alpha=0.08, label="3 s CACR window")
    for k in range(6):
        bx.plot(t, d[k], color=COL[role[k]], lw=2.4 if role[k] != "other" else 1.2, ls="--" if role[k] == "drop" else "-", label=f"m{k}")
    bx.axhline(params.delta_m, color="#222", ls="--", lw=1); bx.text(0.15, params.delta_m + 0.3, "5 m threshold", ha="left", fontsize=8.5)
    bx.set_xlabel("time since the present (s)"); bx.set_ylabel("distance to ego reference (m)"); bx.set_ylim(0, 20); bx.set_xlim(0, 6)
    bx.legend(ncol=3, fontsize=8, frameon=False, loc="upper right"); bx.grid(alpha=0.25); bx.set_title("distance to the ego reference", fontsize=9.5)
    fig.tight_layout(); fig.savefig(out_png, dpi=130); plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path("quickstart_out"), help="output directory (default ./quickstart_out)")
    args = ap.parse_args(argv)
    modes, p, ego_history, params, res = run()
    print(report(p, params, res))
    check(res)
    args.out.mkdir(parents=True, exist_ok=True)
    plot(modes, p, ego_history, params, res, args.out / "quickstart_plot.png")
    print(f"\nchecks passed; plot written to {args.out / 'quickstart_plot.png'}")


if __name__ == "__main__":
    main()
