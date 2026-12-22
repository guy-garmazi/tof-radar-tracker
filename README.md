# ToF Radar Tracker

A small "radar" built on an **Arduino UNO R4 WiFi**: a laser Time-of-Flight distance sensor on a servo sweeps the room, and a Python pipeline on the PC **detects**, **tracks** (Kalman filter) and **classifies** (Random Forest) moving targets.


▶️ **[Watch the full project overview video (76 s)](media/ToF_Radar_Tracker_overview.mp4)**


![Radar demo (simulation)](media/radar_demo.gif)

> Status: hardware on order. The demo above and the Kalman results below come from a simulation; real measurements will replace them.

## How it works

```
VL53L4CD ToF sensor ──► servo sweep 0–180° ──► UNO R4 WiFi ──USB serial──► Python on PC
                                                                    │
                    scan ─► background subtraction ─► centroid ─► Kalman filter ─► Random Forest
```

1. **Scan.** The servo sweeps 0–180°. Every 1° the Modulino Distance (VL53L4CD, 0–1.2 m) measures range. Each reading is a polar point (r, θ).
2. **Detect.** An empty-room scan gives a background model per angle (median and standard deviation). A point is a target if r < background − max(3σ, 5 cm).
3. **Track.** Each sweep gives the centroid of the target points. A constant-velocity Kalman filter with state [x, y, vx, vy] smooths it and estimates velocity.
4. **Classify.** Features per track (width, distance, depth spread, speed) go into a Random Forest, evaluated on held-out recording sessions.

## Kalman filter simulation

`sim/kalman_sim.py` runs the tracker on a synthetic target with noisy centroid measurements (no hardware needed):

```bash
cd sim
python3 kalman_sim.py
```

Result on the simulated track: position RMSE drops from about 60 mm (raw centroids) to about 41 mm with the Kalman filter.

## Hardware

- Arduino UNO R4 WiFi (Arduino Starter Kit R4)
- Modulino Distance – VL53L4CD ToF sensor, Qwiic/I²C (Arduino Plug and Make Kit)
- Micro servo, jumper wires, breadboard
- Schematic: [docs/schematic.pdf](docs/schematic.pdf), drawn in KiCad

## Repository layout

```
sim/      Python simulation (Kalman tracking)
media/    demo video and GIF
docs/     KiCad schematic (PDF)
```

Planned: `firmware/` (Arduino sketch), `python/` (live radar plot, detection, tracking, classification), `data/` (recorded sessions).

## Author

Guy Garmazi – Electrical Engineering & Applied Physics student, Hebrew University of Jerusalem.
