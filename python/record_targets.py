# record_targets.py
"""Record labeled feature rows for classification.
Usage: python3 record_targets.py <label> <session>   e.g.  python3 record_targets.py person 1"""
import csv
import os
import sys
import time
import numpy as np
from config import PORT
from sweeps import read_sweeps
from detect import load_background, detect_points, extract_features
from kalman import KalmanTracker

LABEL, SESSION, N = sys.argv[1], int(sys.argv[2]), 50
if PORT == "sim":
    os.environ["SIM_TARGET"] = LABEL    # the simulator draws this kind of target

angles, bg, bg_std = load_background()
new_file = not os.path.exists("targets.csv")
kf, t_prev, count = None, None, 0
with open("targets.csv", "a", newline="") as f:
    w = csv.writer(f)
    if new_file:
        w.writerow(["width", "dist", "depth_std", "speed", "label", "session"])
    for s in read_sweeps(PORT):
        pts = detect_points(s, angles, bg, bg_std)
        if pts is None:
            continue
        t = time.time()
        c = np.mean(pts, axis=0)
        if kf is None:
            kf = KalmanTracker(dt=1.0)
            kf.x[:2] = c
        else:
            kf.set_dt(t - t_prev)           # real time since the last detection, so speed is in cm/s
        t_prev = t
        kf.predict()
        kf.update(c)
        w.writerow(extract_features(pts, kf) + [LABEL, SESSION])
        count += 1
        print(f"{LABEL}: {count}/{N}")
        if count == N:
            break
