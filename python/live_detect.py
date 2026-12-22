# live_detect.py
"""Live map: scan points in gray, detected target centroid as a red X."""
import numpy as np
import matplotlib.pyplot as plt
from config import PORT
from sweeps import read_sweeps
from detect import load_background, detect

angles, bg, bg_std = load_background()

plt.ion()
fig, ax = plt.subplots()
for s in read_sweeps(PORT):
    c = detect(s, angles, bg, bg_std)
    pts = [(d * np.cos(np.radians(a)), d * np.sin(np.radians(a)))
           for a, d in s.items() if d > 0]
    ax.cla()
    if pts:
        ax.scatter(*zip(*pts), s=6, c="gray")
    if c is not None:
        ax.plot(c[0], c[1], "rx", ms=12, mew=3)
    ax.set_xlim(-120, 120)
    ax.set_ylim(0, 120)
    ax.set_aspect("equal")
    plt.pause(0.001)
