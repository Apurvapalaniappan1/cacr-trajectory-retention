"""SYNTHETIC scene used by the quick start and the demo viewer. No real driving data is involved.

Everything here is invented: an ego vehicle (the AV) creeping forward at 2 m/s, and six forecast modes for a vehicle
(the "focal agent") that approaches from behind in the adjacent lane and may or may not cut in. The numbers are chosen so that the six-to-two retention problem is visible:

  * the two most confident modes (2 and 3) stay more than 5 m from the ego's constant-velocity reference,
  * a low-confidence mode (0) comes within 5 m of it inside the 3 s window, so confidence-only Top-2 discards it.

All values are in the ego frame (metres, seconds): origin = ego position at the present, +x = ego heading, 0.1 s sampling.
"""
import numpy as np

DT = 0.1
CONFIDENCE = np.array([0.08, 0.17, 0.27, 0.24, 0.06, 0.18])   # sums to 1.00 (a softmax output in the real pipeline)
# (speed m/s, acceleration m/s^2, lateral drift in m at t = 6 s) per mode; the focal agent starts in the adjacent lane at (-18, 4.0)
_SPEC = {0: (6.5, 0.10, -6.5), 1: (4.8, 0.0, 1.5), 2: (5.5, 0.0, -0.5), 3: (6.0, 0.0, -2.5), 4: (4.2, 0.1, 3.0), 5: (6.3, 0.0, -3.0)}
FOCAL_START = np.array([-18.0, 4.0])


def make_scene():
    """Return (modes (6, 60, 2), probabilities (6,), ego_history (50, 2)); deterministic, no random numbers."""
    t_hist = np.arange(-49, 1) * DT                       # -4.9 .. 0.0 s, 50 observed samples
    ego_history = np.stack([2.0 * t_hist, np.zeros(50)], axis=1)
    t = np.arange(1, 61) * DT                             # 0.1 .. 6.0 s, 60 forecast steps
    modes = np.zeros((6, 60, 2))
    for k, (v, a, drift) in _SPEC.items():
        modes[k, :, 0] = FOCAL_START[0] + v * t + 0.5 * a * t ** 2
        modes[k, :, 1] = FOCAL_START[1] + drift * (t / 6.0) ** 2 + 0.3 * np.sin(0.8 * t + k)
    return modes, CONFIDENCE.copy(), ego_history
