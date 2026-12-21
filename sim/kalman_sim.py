"""
Kalman filter simulation for the ToF Radar Tracker (no hardware needed).

A target moves in 2D in front of the sensor. Once per sweep the radar gives a
noisy centroid measurement (x, y). A constant-velocity Kalman filter estimates
position and velocity, and we compare its RMSE against the raw measurements.

Run:  python3 kalman_sim.py
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ---------- simulation settings ----------
DT = 1.0          # s, one sweep per second (180 deg/s servo)
N = 40            # number of sweeps
SIGMA_MEAS = 45.0 # mm, centroid measurement noise
SIGMA_ACC = 12.0  # mm/s^2, random acceleration of the target

# ---------- true trajectory (constant velocity + small random acceleration) ----------
x_true = np.zeros((N, 4))           # [x, y, vx, vy]
x_true[0] = [-500.0, 600.0, 30.0, 5.0]
F = np.array([[1, 0, DT, 0],
              [0, 1, 0, DT],
              [0, 0, 1, 0],
              [0, 0, 0, 1]], float)
G = np.array([[DT**2 / 2, 0],
              [0, DT**2 / 2],
              [DT, 0],
              [0, DT]])
for k in range(1, N):
    a = rng.normal(0, SIGMA_ACC, 2)
    x_true[k] = F @ x_true[k - 1] + G @ a

# ---------- noisy measurements ----------
H = np.array([[1, 0, 0, 0],
              [0, 1, 0, 0]], float)
z = x_true[:, :2] + rng.normal(0, SIGMA_MEAS, (N, 2))

# ---------- Kalman filter ----------
Q = G @ G.T * SIGMA_ACC**2
R = np.eye(2) * SIGMA_MEAS**2

x = np.array([z[0, 0], z[0, 1], 0.0, 0.0])
P = np.diag([SIGMA_MEAS**2, SIGMA_MEAS**2, 200.0**2, 200.0**2])
est = np.zeros((N, 4))
est[0] = x
for k in range(1, N):
    # predict
    x = F @ x
    P = F @ P @ F.T + Q
    # update
    y = z[k] - H @ x
    S = H @ P @ H.T + R
    K = P @ H.T @ np.linalg.inv(S)
    x = x + K @ y
    P = (np.eye(4) - K @ H) @ P
    est[k] = x

# ---------- evaluation ----------
def rmse(a, b):
    return np.sqrt(np.mean(np.sum((a - b) ** 2, axis=1)))

rmse_raw = rmse(z, x_true[:, :2])
rmse_kf = rmse(est[:, :2], x_true[:, :2])
print(f"RMSE raw measurements : {rmse_raw:6.1f} mm")
print(f"RMSE Kalman estimate  : {rmse_kf:6.1f} mm")
print(f"Improvement           : {100 * (1 - rmse_kf / rmse_raw):5.1f} %")

# ---------- plot ----------
fig, ax = plt.subplots(figsize=(8, 6))
ax.plot(x_true[:, 0], x_true[:, 1], "k-", lw=2, label="True path")
ax.plot(z[:, 0], z[:, 1], "x", color="tab:orange", label="Measured centroid")
ax.plot(est[:, 0], est[:, 1], "-", color="tab:cyan", lw=2, label="Kalman estimate")
ax.plot(0, 0, "s", color="tab:blue", ms=10, label="Sensor")
ax.set_xlabel("x [mm]")
ax.set_ylabel("y [mm]")
ax.set_title(f"Kalman tracking: RMSE {rmse_raw:.0f} mm -> {rmse_kf:.0f} mm")
ax.axis("equal")
ax.grid(alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig("kalman_sim.png", dpi=130)
print("Saved kalman_sim.png")
