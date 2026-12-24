# sweeps.py
"""Read full sweeps from the board (or from the simulator)."""

ANGLES = range(15, 166, 3)      # A_MIN, A_MAX and STEP in scanner.ino
MIN_ANGLES = 45                 # a sweep with fewer angles is partial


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
        if line.startswith("ERROR"):
            print("board:", line)            # e.g. the sensor is not connected
        try:
            a_str, d_str = line.split(",")
            angle, dist = int(a_str), float(d_str)
        except ValueError:
            continue                         # skip lines that are not "angle,distance"
        if angle not in ANGLES:
            continue                         # damaged line
        if last_angle is not None and angle != last_angle:
            new_dir = 1 if angle > last_angle else -1
            if direction and new_dir != direction:   # direction flipped: sweep finished
                if len(sweep) >= MIN_ANGLES:
                    yield sweep
                sweep = {last_angle: sweep[last_angle]}   # the end angle starts the next sweep
            direction = new_dir
        sweep[angle] = dist
        last_angle = angle
