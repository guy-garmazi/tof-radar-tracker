# live_track.py
"""Live tracking: raw centroids (orange) and the Kalman track (teal).
Press Ctrl+C to stop; the measurements are saved to raw.npy and est.npy."""
import time
import numpy as np
import matplotlib.pyplot as plt
from config import PORT
from sweeps import read_sweeps
from detect import load_background, detect
from kalman import KalmanTracker

SIGMA = 2.0      # from measure_sigma.py
Q = 1.0          # tuning parameter

angles, bg, bg_std = load_background()
kf, t_prev, raw, est = None, None, [], []
plt.ion()
fig, ax = plt.subplots()
try:
    for s in read_sweeps(PORT):
        t = time.time()
        dt = t - t_prev if t_prev else 1.0
        t_prev = t
        c = detect(s, angles, bg, bg_std)
        if kf is None:                      # start tracking at the first detection
            if c is None:
                continue
            kf = KalmanTracker(dt, q=Q, sigma=SIGMA)
            kf.x[:2] = c
        kf.set_dt(dt)
        kf.predict()
        if c is not None:
            kf.update(c)
            raw.append(c)
        est.append(kf.x[:2].copy())

        ax.cla()
        if raw:
            r = np.array(raw[-30:])
            ax.plot(r[:, 0], r[:, 1], "x", color="orange", label="measured")
        e = np.array(est[-30:])
        ax.plot(e[:, 0], e[:, 1], "-", color="teal", lw=2, label="Kalman")
        ax.set_xlim(-120, 120)
        ax.set_ylim(0, 120)
        ax.set_aspect("equal")
        ax.legend(loc="upper right")
        plt.pause(0.001)
except KeyboardInterrupt:
    np.save("raw.npy", np.array(raw))
    np.save("est.npy", np.array(est))
    print("saved raw.npy and est.npy")
