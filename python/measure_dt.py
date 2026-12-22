# measure_dt.py
"""Measure how long one sweep takes (the dt of the Kalman filter)."""
import time
from config import PORT
from sweeps import read_sweeps

t_prev = None
for i, s in enumerate(read_sweeps(PORT)):
    t = time.time()
    if t_prev:
        print(f"sweep time {t - t_prev:.2f} s, {len(s)} angles")
    t_prev = t
    if i == 10:
        break
