# simulator.py
"""Simulated scanner: produces the same sweeps as the real board, without hardware.

A room with a curved wall, a box and a chair leg, plus one target (a person
seen from above) walking left and right in front of the sensor.
"""
import math
import os
import random
import time

STEP = 3                      # degrees per measurement, like sweep(15, 165, 3)
A_MIN, A_MAX = 15, 165
NOISE_CM = 1.0                # standard deviation of the range noise
TARGET_R = 12.0               # target radius seen from above, cm
FAST = os.environ.get("SIM_FAST") == "1"   # skip the real-time wait (for tests)

last_truth = None             # true (x, y) of the target in the last sweep, cm


def background_cm(angle):
    """Distance to the empty room at this angle, cm."""
    a = math.radians(angle)
    d = 105 + 7 * math.sin(3 * a)          # slightly curved wall
    if 30 <= angle <= 44:
        d = 72                             # a box
    if 132 <= angle <= 140:
        d = 90                             # a chair leg
    return min(d, 119)


def target_xy(t, kind="person"):
    """True target position at time t (seconds), cm. A person walks, objects drift slowly."""
    speed = 0.25 if kind == "person" else 0.08
    return 45 * math.sin(speed * t), 60 + 8 * math.sin(2 * speed * t)


def target_circles(tx, ty, kind):
    """The target as circles (x, y, r) seen from above, cm."""
    if kind == "box":
        return [(tx, ty, 9.0)]                              # small, solid
    if kind == "chair":
        return [(tx - 15, ty, 2.5), (tx + 15, ty, 2.5)]     # two legs
    return [(tx, ty, TARGET_R)]                             # person


def ray_hit(angle, tx, ty, r):
    """Distance along the beam to the target circle, or None if the beam misses it."""
    th = math.radians(angle)
    dx, dy = math.cos(th), math.sin(th)
    b = dx * tx + dy * ty
    c = tx * tx + ty * ty - r * r
    disc = b * b - c
    if disc < 0:
        return None
    d = b - math.sqrt(disc)
    return d if d > 0 else None


def simulated_sweeps(target=True, sweep_time=1.0):
    """Yield sweeps as dicts {angle: distance_cm}, alternating direction.

    The target kind comes from the SIM_TARGET environment variable:
    person (default), box or chair.
    """
    global last_truth
    kind = os.environ.get("SIM_TARGET", "person")
    t, direction = 0.0, 1
    while True:
        if direction > 0:
            angles = range(A_MIN, A_MAX + 1, STEP)
        else:
            angles = range(A_MAX, A_MIN - 1, -STEP)
        tx, ty = target_xy(t, kind)
        circles = target_circles(tx, ty, kind)
        sweep = {}
        for a in angles:
            d = background_cm(a)
            if target:
                for cx, cy, r in circles:
                    h = ray_hit(a, cx, cy, r)
                    if h is not None and h < d:
                        d = h
            sweep[a] = round(d + random.gauss(0, NOISE_CM), 1)
        last_truth = (tx, ty) if target else None
        if not FAST:
            time.sleep(sweep_time)
        t += sweep_time
        direction = -direction
        yield sweep
