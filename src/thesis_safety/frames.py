"""Rigid 2D frames: AV2 city ("world") coordinates <-> agent-centric coordinates.

Convention (identical to upstream `trajpred.geometry`): the frame origin is an
agent's position at a reference timestep, local +x points along that agent's
heading, local +y points to its left. Lengths are metres, angles are radians,
counter-clockwise positive. NaNs (unobserved positions) pass through.

Two frames are used and must not be confused:
  * focal frame: focal agent at t=49. This is the pretrained model's input frame.
  * ego frame:   track "AV" at t=49. Used only for safety assessment.
"""

from dataclasses import dataclass

import numpy as np


def wrap_angle(angle):
    """Wrap radians to [-pi, pi)."""
    return (np.asarray(angle) + np.pi) % (2.0 * np.pi) - np.pi


def _as_xy(values) -> np.ndarray:
    arr = np.asarray(values, dtype=np.float64)
    if arr.ndim == 0 or arr.shape[-1] != 2:
        raise ValueError(f"expected (..., 2) coordinates, got shape {arr.shape}")
    return arr


@dataclass(frozen=True)
class Frame2D:
    """A local frame described by its pose in world coordinates."""

    origin: np.ndarray  # (2,) metres, world
    heading: float  # radians, world direction of local +x

    def __post_init__(self):
        origin = np.array(self.origin, dtype=np.float64)  # private copy
        if origin.shape != (2,) or not np.isfinite(origin).all():
            raise ValueError(f"frame origin must be 2 finite values, got {origin}")
        if not np.isfinite(self.heading):
            raise ValueError(f"frame heading must be finite, got {self.heading}")
        origin.setflags(write=False)
        object.__setattr__(self, "origin", origin)
        object.__setattr__(self, "heading", float(self.heading))

    @property
    def rotation(self) -> np.ndarray:
        """2x2 matrix whose columns are the local axes expressed in world coordinates."""
        c, s = np.cos(self.heading), np.sin(self.heading)
        return np.array([[c, -s], [s, c]])

    # Row-vector convention: p @ R applies R^T (world -> local), p @ R.T applies R.
    def vectors_to_local(self, vectors) -> np.ndarray:
        """Rotate free vectors such as velocities (no translation)."""
        return _as_xy(vectors) @ self.rotation

    def vectors_to_world(self, vectors) -> np.ndarray:
        return _as_xy(vectors) @ self.rotation.T

    def points_to_local(self, points) -> np.ndarray:
        return self.vectors_to_local(_as_xy(points) - self.origin)

    def points_to_world(self, points) -> np.ndarray:
        return self.vectors_to_world(points) + self.origin

    def heading_to_local(self, heading):
        return wrap_angle(np.asarray(heading) - self.heading)

    def heading_to_world(self, heading):
        return wrap_angle(np.asarray(heading) + self.heading)


def reframe_points(points, source: Frame2D, target: Frame2D) -> np.ndarray:
    """Express points given in `source` coordinates in `target` coordinates.

    Intended use from Step 3: focal-frame predictions -> ego assessment frame.
    """
    return target.points_to_local(source.points_to_world(points))


def assert_reference_pose(frame: Frame2D, position, heading: float, atol: float = 1e-9) -> tuple[float, float]:
    """Check that an agent pose is the origin of `frame` with zero relative heading.

    Returns (position residual in metres, heading residual in radians).
    Raises AssertionError explicitly so the check survives `python -O`.
    """
    position_error = float(np.linalg.norm(frame.points_to_local(position)))
    heading_error = float(abs(frame.heading_to_local(heading)))
    if not position_error <= atol:
        raise AssertionError(f"reference position is {position_error} m from the frame origin")
    if not heading_error <= atol:
        raise AssertionError(f"reference relative heading is {heading_error} rad, not 0")
    return position_error, heading_error
