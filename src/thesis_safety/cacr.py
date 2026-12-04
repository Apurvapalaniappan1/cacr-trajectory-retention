"""Confidence-Anchored Conflict Rescue (CACR): fixed-budget selection of K=2 of M=6 forecast modes.

Implements CACR_Full_Algorithm.pdf (Algorithm 1). Observation-only: the ego reference is extrapolated from the observed history
(constant velocity over the last w = 0.5 s); recorded future positions are never inputs. The conflict flag is a geometric
proximity flag (synchronized centre distance strictly below delta over the first H = 3 s), not a collision claim.
Provisional experimental settings (the specification states that the thresholds and horizon are provisional).

Reuses `ego_reference.constant_velocity_reference` and `ranking.synchronized_separation`, `ranking.check_probabilities`,
`ranking.rank_order` (descending confidence, ascending mode index on ties).
"""

from dataclasses import dataclass

import numpy as np

from thesis_safety.ego_reference import constant_velocity_reference
from thesis_safety.ranking import check_probabilities, rank_order, synchronized_separation
from thesis_safety.scenario import DT_S, FUT_LEN


@dataclass(frozen=True)
class CACRParameters:
    horizon_s: float = 3.0       # H
    window_s: float = 0.5        # w, ego velocity estimation window
    delta_m: float = 5.0         # centre-to-centre proximity threshold, strict (d < delta)
    alpha: float = 0.1           # relative confidence gate, inclusive (p >= alpha * p_anchor)
    modes: int = 6               # M
    keep: int = 2                # K (fixed by the algorithm)

    def steps(self) -> tuple[int, int]:
        """(L, q) = (H/dt, w/dt); both must be positive integers."""
        out = []
        for name, v in (("horizon_s", self.horizon_s), ("window_s", self.window_s)):
            n = round(v / DT_S)
            if n < 1 or abs(n * DT_S - v) > 1e-9:
                raise ValueError(f"{name}={v} is not a positive integer number of {DT_S} s samples")
            out.append(n)
        if out[0] > FUT_LEN:
            raise ValueError("horizon exceeds the forecast length")
        if self.keep != 2 or self.modes != 6:
            raise ValueError("CACR is specified for M=6, K=2")
        if not (self.delta_m > 0 and 0 <= self.alpha <= 1):
            raise ValueError("delta_m must be positive and alpha in [0, 1]")
        return out[0], out[1]


@dataclass(frozen=True)
class CACRResult:
    selected: tuple              # (anchor a, second slot): original mode indices
    trajectories: np.ndarray     # (2, 60, 2) unchanged full trajectories of the selected modes
    confidences: np.ndarray      # (2,) original confidences (not renormalized)
    top2: tuple                  # S0 = (a, b), the confidence baseline
    min_distance_m: np.ndarray   # (6,) d_k
    closest_time_s: np.ndarray   # (6,) t*_k, diagnostic only (earliest tie)
    conflict: np.ndarray         # (6,) bool c_k
    rescued: bool
    delta_p: float               # confidence mass given up, >= 0 (a fraction, not percent)


def select(trajectories, probabilities, ego_history, parameters: CACRParameters = CACRParameters()) -> CACRResult:
    """trajectories (6, 60, 2) and probabilities (6,) of the focal modes; ego_history (50, 2) observed ego positions up to t=0,
    all in one frame, metric units, 0.1 s sampling."""
    horizon_steps, window_steps = parameters.steps()
    p = check_probabilities(probabilities, parameters.modes)
    tau = np.array(trajectories, dtype=np.float64)
    if tau.shape != (parameters.modes, FUT_LEN, 2) or not np.isfinite(tau).all():
        raise ValueError(f"trajectories must be finite with shape ({parameters.modes}, {FUT_LEN}, 2), got {tau.shape}")
    ref = constant_velocity_reference(ego_history, window_steps=window_steps)  # rejects anything but 50 observed samples
    D = synchronized_separation(tau[:, :horizon_steps], ref.positions[:horizon_steps])  # (6, L); column j-1 is t_j = j*dt
    j_star = np.argmin(D, axis=1)  # earliest index on ties
    d = D[np.arange(parameters.modes), j_star]
    conflict = d < parameters.delta_m
    order = rank_order(p)
    a, b = int(order[0]), int(order[1])
    second, rescued = b, False
    if not conflict[a] and not conflict[b]:
        eligible = [int(k) for k in order[2:] if conflict[k] and p[k] >= parameters.alpha * p[a]]
        if eligible:
            second = max(eligible, key=lambda k: (p[k], -k))  # highest confidence, smaller index on ties
            rescued = True
    sel = (a, second)
    return CACRResult(sel, tau[list(sel)].copy(), p[list(sel)].copy(), (a, b), d, (j_star + 1) * DT_S, conflict, rescued,
                      float(p[a] + p[b] - p[list(sel)].sum()))
