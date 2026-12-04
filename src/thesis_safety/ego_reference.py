"""Observation-only constant-velocity ego reference (provisional).

    ref(t) = p_ego(49) + v * (t - 49) * dt,      t = 50 .. 109

Row 0 of the output is timestep 50, i.e. 0.1 s after the present. The functions
accept exactly the 50 observed samples and reject anything longer, so recorded
future positions cannot be passed in by accident.

Velocity estimate (an open methodological choice, see PROGRESS.md):
  window_steps=w  ->  v = (p(49) - p(49-w)) / (w * dt)
The default w=1 follows upstream's constant-velocity baseline.
"""

from dataclasses import dataclass

import numpy as np

from thesis_safety.scenario import DT_S, FUT_LEN, OBS_LEN, REFERENCE_STEP

DEFAULT_WINDOW_STEPS = 1


@dataclass(frozen=True)
class EgoReference:
    positions: np.ndarray  # (60, 2) m, in the same frame as the input history
    velocity: np.ndarray  # (2,) m/s, same frame
    timesteps: np.ndarray  # (60,) 50 .. 109
    time_offsets_s: np.ndarray  # (60,) 0.1 .. 6.0 s after t=49


def _check_history(positions) -> np.ndarray:
    history = np.asarray(positions, dtype=np.float64)
    if history.shape != (OBS_LEN, 2):
        raise ValueError(f"expected observed history of shape ({OBS_LEN}, 2), got {history.shape}")
    return history


def velocity_from_positions(positions, window_steps: int = DEFAULT_WINDOW_STEPS) -> np.ndarray:
    """Average velocity (m/s) over the last `window_steps` observed intervals."""
    history = _check_history(positions)
    if not 1 <= window_steps <= REFERENCE_STEP:
        raise ValueError(f"window_steps must be in 1..{REFERENCE_STEP}")
    endpoints = history[[REFERENCE_STEP - window_steps, REFERENCE_STEP]]
    if not np.isfinite(endpoints).all():
        raise ValueError("history is unobserved at a step needed for the velocity estimate")
    return (endpoints[1] - endpoints[0]) / (window_steps * DT_S)


def constant_velocity_reference(positions, velocity=None, window_steps: int = DEFAULT_WINDOW_STEPS) -> EgoReference:
    """Extrapolate from the position at t=49.

    `velocity` (m/s, same frame as `positions`) overrides the position-difference
    estimate; it exists to compare against the dataset's velocity column.
    """
    history = _check_history(positions)
    if velocity is None:
        velocity = velocity_from_positions(history, window_steps)
    velocity = np.array(velocity, dtype=np.float64)
    present = history[REFERENCE_STEP]
    if velocity.shape != (2,) or not np.isfinite(velocity).all() or not np.isfinite(present).all():
        raise ValueError("present position and velocity must each be 2 finite values")
    timesteps = np.arange(OBS_LEN, OBS_LEN + FUT_LEN)
    offsets = (timesteps - REFERENCE_STEP) * DT_S
    return EgoReference(present + offsets[:, None] * velocity, velocity, timesteps, offsets)
