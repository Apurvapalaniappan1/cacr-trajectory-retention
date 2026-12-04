"""Provisional safety-aware ranking of frozen multimodal forecasts.

    d_k(t)  = || y_k(t) - ego_ref(t) ||          same future timestep
    d_min_k = min_t d_k(t)
    t_min_k = time of d_min_k                    earliest time if it recurs
    C_k     = exp(-d_min_k / sigma_d) * exp(-t_min_k / sigma_t)
    s_k     = log(p_k + epsilon) + beta * C_k

C_k is a PROVISIONAL CONSEQUENCE PROXY, not a collision probability.
s_k is a PRIORITY SCORE, not a calibrated probability.

Distances are between point positions (no vehicle extent, velocity or
uncertainty). Both rankings are descending; exact ties are broken by the lower
original mode index. Nothing here reads files, runs a model or sees recorded
future positions, and inputs are never modified.
"""

from dataclasses import dataclass, fields

import numpy as np

PROBABILITY_SUM_TOLERANCE = 1e-5  # model probabilities are float32 softmax output


@dataclass(frozen=True)
class SafetyParameters:
    """All values must be given explicitly; there are deliberately no defaults."""

    sigma_d_m: float
    sigma_t_s: float
    beta: float
    epsilon: float

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not np.isfinite(value):
                raise ValueError(f"{field.name} must be a finite number, got {value!r}")
            object.__setattr__(self, field.name, float(value))
        for name in ("sigma_d_m", "sigma_t_s", "epsilon"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        if self.beta < 0:
            raise ValueError("beta must be non-negative")


@dataclass(frozen=True)
class Assessment:
    """Per-mode results, indexed by ORIGINAL mode ID. Arrays are read-only."""

    parameters: SafetyParameters
    probability: np.ndarray  # (K,)
    separation_m: np.ndarray  # (K, T) d_k(t)
    time_offsets_s: np.ndarray  # (T,)
    min_separation_m: np.ndarray  # (K,)
    min_index: np.ndarray  # (K,) index into the horizon
    min_time_s: np.ndarray  # (K,)
    spatial_component: np.ndarray  # (K,) exp(-d_min / sigma_d)
    temporal_component: np.ndarray  # (K,) exp(-t_min / sigma_t)
    consequence: np.ndarray  # (K,) C_k
    priority: np.ndarray  # (K,) s_k
    probability_order: np.ndarray  # mode IDs, first = highest probability
    safety_order: np.ndarray  # mode IDs, first = highest priority
    probability_rank: np.ndarray  # (K,) 1 = first
    safety_rank: np.ndarray  # (K,) 1 = first

    @property
    def rank_change(self) -> np.ndarray:
        """probability_rank - safety_rank: positive means the mode moved up."""
        return self.probability_rank - self.safety_rank


def _finite_array(values, name: str, ndim: int) -> np.ndarray:
    array = np.array(values, dtype=np.float64)  # always a private copy
    if array.ndim != ndim or array.size == 0:
        raise ValueError(f"{name} must be a non-empty {ndim}-D array, got shape {array.shape}")
    if not np.isfinite(array).all():
        raise ValueError(f"{name} contains non-finite values")
    return array


def check_probabilities(probabilities, modes: int | None = None) -> np.ndarray:
    p = _finite_array(probabilities, "probabilities", 1)
    if modes is not None and len(p) != modes:
        raise ValueError(f"expected {modes} probabilities, got {len(p)}")
    if (p < 0).any() or (p > 1).any():
        raise ValueError("probabilities must lie in [0, 1]")
    if abs(p.sum() - 1.0) > PROBABILITY_SUM_TOLERANCE:
        raise ValueError(f"probabilities must sum to 1, got {p.sum()}")
    return p


def synchronized_separation(trajectories, reference) -> np.ndarray:
    """(K, T, 2) modes and (T, 2) reference in the SAME frame -> (K, T) metres."""
    y = _finite_array(trajectories, "trajectories", 3)
    ref = _finite_array(reference, "reference", 2)
    if y.shape[-1] != 2 or ref.shape != y.shape[1:]:
        raise ValueError(f"shapes {y.shape} and {ref.shape} are not (K, T, 2) and (T, 2)")
    return np.linalg.norm(y - ref[None], axis=-1)


def rank_order(scores) -> np.ndarray:
    """Mode IDs sorted by descending score, then ascending mode ID."""
    s = _finite_array(scores, "scores", 1)
    return np.lexsort((np.arange(len(s)), -s))  # last key is primary


def ranks_from_order(order: np.ndarray) -> np.ndarray:
    ranks = np.empty(len(order), dtype=np.int64)
    ranks[order] = np.arange(1, len(order) + 1)
    return ranks


def retained_modes(order: np.ndarray, k: int) -> list[int]:
    """Original mode IDs kept by top-k selection, in rank order."""
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)) or not 1 <= k <= len(order):
        raise ValueError(f"k must be an integer in 1..{len(order)}, got {k!r}")
    return [int(m) for m in order[:k]]


def assess(trajectories, probabilities, reference, time_offsets_s, parameters: SafetyParameters) -> Assessment:
    """Compute both rankings for one set of K modes over T synchronized steps."""
    if not isinstance(parameters, SafetyParameters):
        raise ValueError("parameters must be a SafetyParameters instance")
    separation = synchronized_separation(trajectories, reference)
    modes, steps = separation.shape
    p = check_probabilities(probabilities, modes)
    times = _finite_array(time_offsets_s, "time_offsets_s", 1)
    if len(times) != steps or times[0] <= 0 or (np.diff(times) <= 0).any():
        raise ValueError("time offsets must be positive, strictly increasing and match the horizon")

    index = separation.argmin(axis=1)  # first occurrence = earliest time
    d_min = separation[np.arange(modes), index]
    t_min = times[index]
    spatial = np.exp(-d_min / parameters.sigma_d_m)
    temporal = np.exp(-t_min / parameters.sigma_t_s)
    consequence = spatial * temporal
    priority = np.log(p + parameters.epsilon) + parameters.beta * consequence
    probability_order, safety_order = rank_order(p), rank_order(priority)

    arrays = {
        "probability": p, "separation_m": separation, "time_offsets_s": times,
        "min_separation_m": d_min, "min_index": index, "min_time_s": t_min,
        "spatial_component": spatial, "temporal_component": temporal,
        "consequence": consequence, "priority": priority,
        "probability_order": probability_order, "safety_order": safety_order,
        "probability_rank": ranks_from_order(probability_order),
        "safety_rank": ranks_from_order(safety_order),
    }
    for array in arrays.values():
        array.setflags(write=False)
    return Assessment(parameters=parameters, **arrays)
