"""Observation-only loader for one AV2 Motion Forecasting scenario.

Leakage rule: only timesteps 0-49 may influence anything built from this module.
The parquet read applies a `timestep < 50` filter, so recorded future rows are
dropped inside the Arrow read and never reach any returned array. Evaluation
code that needs future labels (Step 5) must use a separate loader.
"""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from thesis_safety.frames import Frame2D

OBS_LEN = 50
FUT_LEN = 60
NUM_TIMESTEPS = OBS_LEN + FUT_LEN
DT_S = 0.1  # 10 Hz
REFERENCE_STEP = OBS_LEN - 1  # t=49, "the present"
AV_TRACK_ID = "AV"

_COLUMNS = [
    "observed", "track_id", "object_type", "object_category", "timestep",
    "position_x", "position_y", "heading", "velocity_x", "velocity_y",
    "scenario_id", "focal_track_id", "city",
]


@dataclass(frozen=True)
class ObservedScenario:
    scenario_id: str
    city: str
    focal_track_id: str
    track_ids: list[str]  # only tracks seen at least once in t=0..49
    object_types: list[str]
    positions: np.ndarray  # (N, 50, 2) float64 m, world; NaN where unobserved
    headings: np.ndarray  # (N, 50) float64 rad, world; NaN where unobserved
    velocities: np.ndarray  # (N, 50, 2) float64 m/s, world; NaN where unobserved
    mask: np.ndarray  # (N, 50) bool, True where a row exists
    lane_centerlines: list[np.ndarray]  # each (P_i, 2) float64 m, world
    lane_is_intersection: np.ndarray  # (L,) bool

    def index_of(self, track_id: str) -> int:
        return self.track_ids.index(track_id)

    @property
    def av_index(self) -> int:
        return self.index_of(AV_TRACK_ID)

    @property
    def focal_index(self) -> int:
        return self.index_of(self.focal_track_id)

    def frame_of(self, track_id: str) -> Frame2D:
        """Frame at the track's pose at t=49."""
        i = self.index_of(track_id)
        if not self.mask[i, REFERENCE_STEP]:
            raise ValueError(f"track {track_id!r} is not observed at t={REFERENCE_STEP}")
        return Frame2D(self.positions[i, REFERENCE_STEP], self.headings[i, REFERENCE_STEP])

    def ego_frame(self) -> Frame2D:
        return self.frame_of(AV_TRACK_ID)

    def focal_frame(self) -> Frame2D:
        return self.frame_of(self.focal_track_id)


def scenario_files(scenario_dir: Path) -> tuple[Path, Path]:
    """Return (parquet, map json) for a directory named after its scenario ID."""
    scenario_dir = Path(scenario_dir)
    sid = scenario_dir.name
    paths = (
        scenario_dir / f"scenario_{sid}.parquet",
        scenario_dir / f"log_map_archive_{sid}.json",
    )
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    return paths


def _single_value(column: np.ndarray, name: str) -> str:
    values = set(column.tolist())
    if len(values) != 1:
        raise ValueError(f"expected one {name}, found {len(values)}")
    return str(values.pop())


def load_lanes(map_path: Path) -> tuple[list[np.ndarray], np.ndarray]:
    """Static lane centerlines (x, y only; z is ignored, as upstream does)."""
    with open(map_path) as handle:
        segments = json.load(handle)["lane_segments"].values()
    centerlines, is_intersection = [], []
    for segment in segments:
        line = np.array([[p["x"], p["y"]] for p in segment["centerline"]], dtype=np.float64)
        if line.ndim != 2 or len(line) < 2 or not np.isfinite(line).all():
            raise ValueError(f"invalid centerline in lane segment {segment.get('id')}")
        centerlines.append(line)
        is_intersection.append(bool(segment["is_intersection"]))
    return centerlines, np.array(is_intersection, dtype=bool)


def load_observed_scenario(scenario_dir: Path) -> ObservedScenario:
    """Load t=0..49 and validate the AV and focal tracks."""
    parquet_path, map_path = scenario_files(scenario_dir)
    table = pq.read_table(parquet_path, columns=_COLUMNS, filters=[("timestep", "<", OBS_LEN)])
    if table.num_rows == 0:
        raise ValueError("no observed rows")
    cols = {name: table.column(name).to_numpy(zero_copy_only=False) for name in _COLUMNS}

    scenario_id = _single_value(cols["scenario_id"], "scenario_id")
    if scenario_id != Path(scenario_dir).name:
        raise ValueError(f"scenario_id {scenario_id} does not match directory name")
    focal_id = _single_value(cols["focal_track_id"], "focal_track_id")
    city = _single_value(cols["city"], "city")

    steps = cols["timestep"].astype(np.float64)
    if not (np.isfinite(steps).all() and (steps == np.round(steps)).all() and steps.min() >= 0):
        raise ValueError("timesteps must be non-negative integers")
    steps = steps.astype(np.int64)
    if not cols["observed"].astype(bool).all():
        raise ValueError("a row with timestep < 50 is not flagged as observed")

    row_ids = [str(t) for t in cols["track_id"]]
    track_ids = list(dict.fromkeys(row_ids))  # first-appearance order
    index = {tid: i for i, tid in enumerate(track_ids)}
    rows = np.array([index[t] for t in row_ids])
    if len(set(zip(rows.tolist(), steps.tolist()))) != len(rows):
        raise ValueError("duplicate (track_id, timestep) rows")

    n = len(track_ids)
    positions = np.full((n, OBS_LEN, 2), np.nan)
    headings = np.full((n, OBS_LEN), np.nan)
    velocities = np.full((n, OBS_LEN, 2), np.nan)
    mask = np.zeros((n, OBS_LEN), dtype=bool)
    positions[rows, steps] = np.stack([cols["position_x"], cols["position_y"]], axis=-1)
    headings[rows, steps] = cols["heading"]
    velocities[rows, steps] = np.stack([cols["velocity_x"], cols["velocity_y"]], axis=-1)
    mask[rows, steps] = True

    # A row that exists but holds NaN/inf is corrupt data, not an unobserved step.
    for name, values in (("position", positions), ("heading", headings), ("velocity", velocities)):
        if not np.isfinite(values[mask]).all():
            raise ValueError(f"non-finite {name} in an observed row")

    if focal_id == AV_TRACK_ID:
        raise ValueError("focal track is the AV; distinct tracks are required")
    for tid in (AV_TRACK_ID, focal_id):
        if tid not in index:
            raise ValueError(f"track {tid!r} is absent from the observed window")
        missing = np.flatnonzero(~mask[index[tid]])
        if missing.size:
            raise ValueError(f"track {tid!r} is missing observed timesteps {missing.tolist()}")

    object_types = [""] * n
    for row, object_type in zip(rows, cols["object_type"]):
        object_types[row] = str(object_type)

    centerlines, is_intersection = load_lanes(map_path)
    return ObservedScenario(
        scenario_id=scenario_id, city=city, focal_track_id=focal_id,
        track_ids=track_ids, object_types=object_types,
        positions=positions, headings=headings, velocities=velocities, mask=mask,
        lane_centerlines=centerlines, lane_is_intersection=is_intersection,
    )
