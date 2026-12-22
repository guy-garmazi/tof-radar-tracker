# detect.py
"""Background subtraction: find a new object in the scan."""
import numpy as np

MAX_RANGE_CM = 120


def build_background(sweeps):
    """sweeps: list of dicts {angle: distance_cm} recorded in an empty room."""
    angles = sorted(sweeps[0])
    data = np.array([[s.get(a, -1) for a in angles] for s in sweeps], dtype=float)
    data[~(data > 0)] = MAX_RANGE_CM        # no reading = far away
    return angles, np.median(data, axis=0), np.std(data, axis=0)


def detect_points(sweep, angles, bg, bg_std, k=3.0, min_diff=5.0):
    """Return the list of target points (x, y) in cm, or None."""
    points = []
    for a, b, s in zip(angles, bg, bg_std):
        d = sweep.get(a, -1)
        if not d > 0:                       # no reading (or NaN)
            d = MAX_RANGE_CM
        if abs(d - b) > max(k * s, min_diff):
            th = np.radians(a)
            points.append((d * np.cos(th), d * np.sin(th)))
    return points if len(points) >= 2 else None   # a single angle is usually noise


def detect(sweep, angles, bg, bg_std, k=3.0, min_diff=5.0):
    """Return the target centroid (x, y) in cm, or None."""
    points = detect_points(sweep, angles, bg, bg_std, k, min_diff)
    return None if points is None else np.mean(points, axis=0)


def extract_features(points_xy, tracker):
    """Features for classification: width, mean distance, depth spread, speed."""
    pts = np.asarray(points_xy)
    d = np.hypot(pts[:, 0], pts[:, 1])
    ang = np.arctan2(pts[:, 1], pts[:, 0])
    width = d.mean() * (ang.max() - ang.min())
    speed = np.hypot(tracker.x[2], tracker.x[3])
    return [width, d.mean(), d.std(), speed]


def load_background(path="background.json"):
    """Load the sweeps saved by record_background.py and build the model."""
    import json
    with open(path) as f:
        sweeps = [{int(a): d for a, d in s.items()} for s in json.load(f)]
    return build_background(sweeps)
