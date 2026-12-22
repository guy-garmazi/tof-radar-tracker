# measure_sigma.py
"""Measurement noise: spread of the centroid of a target that does not move."""
import numpy as np
from config import PORT
from sweeps import read_sweeps
from detect import load_background, detect

angles, bg, bg_std = load_background()
cs = []
for s in read_sweeps(PORT):
    c = detect(s, angles, bg, bg_std)
    if c is not None:
        cs.append(c)
    if len(cs) == 30:
        break
print("sigma x, y [cm]:", np.array(cs).std(axis=0, ddof=1).round(2))
