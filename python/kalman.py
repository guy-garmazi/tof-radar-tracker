# kalman.py
"""Constant-velocity Kalman filter for 2D tracking. State: [px, py, vx, vy]."""
import numpy as np


class KalmanTracker:
    def __init__(self, dt, q=1.0, sigma=2.0):
        self.x = np.zeros(4)                    # [px, py, vx, vy]
        self.P = np.eye(4) * 500.0              # large initial uncertainty
        self.F = np.array([[1, 0, dt, 0],
                           [0, 1, 0, dt],
                           [0, 0, 1, 0],
                           [0, 0, 0, 1]], dtype=float)
        self.H = np.array([[1, 0, 0, 0],
                           [0, 1, 0, 0]], dtype=float)
        self.Q = np.eye(4) * q
        self.R = np.eye(2) * sigma**2

    def set_dt(self, dt):
        self.F[0, 2] = self.F[1, 3] = dt

    def predict(self):
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q
        return self.x[:2]

    def update(self, z):
        y = np.asarray(z, dtype=float) - self.H @ self.x
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x = self.x + K @ y
        self.P = (np.eye(4) - K @ self.H) @ self.P
        return self.x[:2]
