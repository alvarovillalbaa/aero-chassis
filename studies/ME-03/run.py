"""Reproducible computational pilot. Only --capture writes, once."""
import argparse
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    protocol = ROOT / "protocol.json"
    spec = json.loads(protocol.read_bytes())
    inputs = {path.name: digest(path) for path in ROOT.glob("ME-*.json")}
    require(inputs == spec.get("inputs_sha256", {}), "exchange fixture mismatch")
    result = {
        "id": spec["id"], "version": spec["version"], "evidence": spec["evidence"],
        "protocol_sha256": digest(protocol), "code_sha256": digest(Path(__file__)),
        "inputs_sha256": inputs, **experiment(),
    }
    output = ROOT / "result.json"
    data = encode(result)
    if args.capture:
        with output.open("x", encoding="utf-8") as file:
            file.write(data)
    else:
        require(output.read_bytes() == data.encode(), "result mismatch")
    print(encode(result["summary"]), end="")


def filter_gain(freq, tau):
    return 1 / (1 + 2j * math.pi * freq * tau)


def reference(freq):
    return 0.65 * filter_gain(freq, 0.018) + 0.35 * filter_gain(freq, 0.10)


def response(setup, speed, freq, gain):
    # Positive axle displacement points down. The load sensitivity softens the springs.
    m, inertia, half = 1300, 1900, 1.4
    kf, kr, damping = setup
    w = 2 * math.pi * freq
    scale = (speed / 50) ** 2
    ff = kf + 1j*w*damping - scale * 12000 * gain
    rr = kr + 1j*w*damping - scale * 9000 * gain
    diag = (m + inertia / half**2) / 4
    off = (m - inertia / half**2) / 4
    a, b, d = ff - diag*w*w, -off*w*w, rr - diag*w*w
    # 300 N front and 220 N rear sinusoidal disturbances separated by wheel travel time.
    phase = 2 * half * w / speed
    front, rear = 300, 220 * complex(math.cos(phase), -math.sin(phase))
    determinant = a*d - b*b
    zf = (d*front - b*rear) / determinant
    zr = (a*rear - b*front) / determinant
    heave, pitch = (zf + zr) / 2, (zf - zr) / (2 * half)
    body = front + rear - ff*zf - rr*zr + m*w*w*heave
    moment = half * (front - rear - ff*zf + rr*zr) + inertia*w*w*pitch
    require(abs(body) < 1e-8 and abs(moment) < 1e-8, "rigid-body residual")
    return max(abs(zf), abs(zr)) * 1000, abs(heave) * 1000, abs(pitch) * 1000


def experiment():
    train = (0.25, 0.5, 0.75)
    test = (1.15, 1.7, 2.2, 3.8, 5.2)
    grid = [(45000, 54000, 4200), (60000, 60000, 3200), (72000, 63000, 3800)]
    tau = min((i/1000 for i in range(101)),
              key=lambda t: sum(abs(filter_gain(f, t) - reference(f))**2 for f in train))
    summary, cases = {"fitted_lag_ms": round(tau * 1000)}, []
    require(reference(0) == filter_gain(0, tau) == 1, "static limit")
    for mode, delay in (("static", 0), ("lag", tau)):
        errors, misses = [], 0
        for speed in (25, 40, 55, 70):
            for freq in test:
                target = [response(s, speed, freq, reference(freq)) for s in grid]
                pred = [response(s, speed, freq, filter_gain(freq, delay)) for s in grid]
                optimal = min(range(3), key=lambda i: target[i][0])
                choice = min(range(3), key=lambda i: pred[i][0])
                misses += optimal != choice
                errors.extend(abs(x[0]-y[0]) for x, y in zip(target, pred))
                cases.append({"mode": mode, "speed_m_s": speed, "frequency_Hz": freq,
                              "best_reference": optimal, "choice": choice,
                              "target": target, "predicted": pred})
        summary[mode + "_MAE_mm"] = round(sum(errors) / len(errors), 6)
        summary[mode + "_wrong_selections"] = misses
    return {"summary": summary, "cases": cases,
            "checks": {"static_limit": True, "heave_pitch_balance": True,
                       "setup_grid": grid, "held_out_decisions_per_arm": 20}}



if __name__ == "__main__":
    main()
