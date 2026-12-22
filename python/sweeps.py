# sweeps.py
"""Read full sweeps from the board (or from the simulator)."""


def read_sweeps(port, baud=115200):
    """Yield one full sweep at a time as a dict {angle: distance_cm}.

    port = "sim" or "sim-empty" uses the simulator (with / without a target).
    """
    if port in ("sim", "sim-empty"):
        from simulator import simulated_sweeps
        yield from simulated_sweeps(target=(port == "sim"))
        return

    import serial
    ser = serial.Serial(port, baud, timeout=1)
    sweep, last_angle, direction = {}, None, 0
    while True:
        line = ser.readline().decode(errors="ignore").strip()
        try:
            a_str, d_str = line.split(",")
            angle, dist = int(a_str), float(d_str)
        except ValueError:
            continue                         # skip lines that are not "angle,distance"
        if last_angle is not None and angle != last_angle:
            new_dir = 1 if angle > last_angle else -1
            if direction and new_dir != direction and sweep:
                yield sweep                  # direction flipped: sweep finished
                sweep = {}
            direction = new_dir
        sweep[angle] = dist
        last_angle = angle
