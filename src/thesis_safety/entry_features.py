"""Entry-time features and the sampled entry label of the exploratory entry-probability study (methodology sections 3-5).

Pure array functions: no file access. Positions, zone centre and trajectories share one metric frame.
"""
import numpy as np

H_STEPS = 30  # 3 s at 10 Hz


def first_entry_s(xy, c, radius: float = 3.0, dt: float = 0.1):
    """Time of the first sampled position within the zone (sample j is at j*dt, j = 1..), or None."""
    inside = ((np.asarray(xy, float) - c) ** 2).sum(-1) <= radius ** 2
    return round((int(np.argmax(inside)) + 1) * dt, 1) if inside.any() else None


def features(trajectories, probabilities, c, radius: float = 3.0) -> dict:
    x, p = np.asarray(trajectories, float), np.asarray(probabilities, float)
    if x.shape != (6, 60, 2) or p.shape != (6,) or not np.isfinite(x).all() or not np.isfinite(p).all() or (p < 0).any() or p.sum() <= 0:
        raise ValueError("expected six finite 60-step trajectories and nonnegative weights")
    p = p / p.sum()
    inside = ((x - c) ** 2).sum(-1) <= radius ** 2
    early = inside[:, :H_STEPS].any(1)
    late = ~early & inside[:, H_STEPS:].any(1)
    mass = np.array([p[early].sum(), p[late].sum(), p[~(early | late)].sum()])
    m = mass[mass > 0]
    near = x[:, :H_STEPS]
    mu = (p[:, None, None] * near).sum(0)
    return {"f1_entry_mass": float(mass[0]), "f2_entropy": float(-(m * np.log(m)).sum() / np.log(3)) + 0.0,
            "f3_variance_m2": float((p[:, None] * ((near - mu) ** 2).sum(-1)).sum(0).mean()), "f4_max_confidence": float(p.max()),
            "late_mass": float(mass[1]), "no_entry_mass": float(mass[2]),
            "mode_first_entry_s": [first_entry_s(t, c, radius) for t in x], "mode_probabilities": p.tolist()}
