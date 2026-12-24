# record_background.py
"""Record sweeps of the empty room and save them to background.json."""
import json
from config import PORT
from sweeps import read_sweeps

N = 25
port = "sim-empty" if PORT == "sim" else PORT   # the simulator has an empty-room mode
sweeps = []
for s in read_sweeps(port):
    sweeps.append(s)
    print(f"sweep {len(sweeps)}/{N}")
    if len(sweeps) == N:
        break

if not any(d > 0 for s in sweeps for d in s.values()):
    print("WARNING: no valid distance in any sweep. Check the sensor, unless the room is empty up to 1.2 m.")

with open("background.json", "w") as f:
    json.dump([{str(a): d for a, d in s.items()} for s in sweeps], f)
print("saved background.json")
