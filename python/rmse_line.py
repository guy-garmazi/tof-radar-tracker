# rmse_line.py
"""RMSE of raw centroids vs Kalman estimates, for a target moved along a line y = Y0."""
import numpy as np

Y0 = 70.0                          # distance of the tape line from the sensor, cm
raw = np.load("raw.npy")
est = np.load("est.npy")


def rmse(points):
    return np.sqrt(np.mean((points[:, 1] - Y0) ** 2))


r_raw, r_kf = rmse(raw), rmse(est)
print(f"RMSE raw {r_raw:.1f} cm, Kalman {r_kf:.1f} cm, improvement {100 * (1 - r_kf / r_raw):.0f}%")
