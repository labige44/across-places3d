#!/usr/bin/env python3
"""The recipe of the cars: run it again, or make them better and give them the next number. CC0-1.0.

  python3 cars.py car_white 1 car_white-v1.glb     two boxes and four wheels
  python3 cars.py car_white 2 car_white-v2.glb     a real outline, windows, lights, wheels that can turn
  python3 cars.py car_white 2 car_white-v2-light.glb light     the same car from far: ten times fewer triangles

No brand: this is nobody's car. Front towards +Z, 1.8 x 1.5 x 4.3 m. The four wheels keep their names, so that a game can turn them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from shapes import Model, box, disc, loft, quad  # noqa: E402

PAINTS = {"car_white": "#e9e9ea", "car_dark": "#2f3338", "car_red": "#b3352b", "car_blue": "#2f5d8c", "taxi": "#17191c"}
WHEELS = {"wheel_front_left": (0.8, 1.32), "wheel_front_right": (-0.8, 1.32), "wheel_back_left": (0.8, -1.28), "wheel_back_right": (-0.8, -1.28)}


def oval(z, wide, low, high, square=0.42, points=16):
    """A slice of the body: a rectangle with soft corners."""
    soft = lambda v: math.copysign(abs(v) ** square, v)
    turn = [2 * math.pi * (i + 0.5) / points for i in range(points)]
    return [(wide * soft(math.cos(a)), (low + high) / 2 + (high - low) / 2 * soft(math.sin(a)), z) for a in turn]


def far(m, name):
    """The light quality of version 2: the same outline and the same colours. The wheels are still there, and still turn."""
    m.add("body", "paint", loft([oval(*s, points=8) for s in ((-2.13, 0.7, 0.4, 0.88), (-1.75, 0.89, 0.24, 1.0), (0.2, 0.93, 0.22, 0.96), (1.55, 0.89, 0.24, 0.85), (2.1, 0.7, 0.35, 0.67))]), smooth=True)
    foot, top = [(-0.8, 0.9, -1.77), (0.8, 0.9, -1.77), (0.82, 0.9, 1.0), (-0.82, 0.9, 1.0)], [(-0.62, 1.42, -1.22), (0.62, 1.42, -1.22), (0.62, 1.42, 0.2), (-0.62, 1.42, 0.2)]
    crown = [(x * 0.86, 1.5, z * 0.86 - 0.05) for x, _, z in top]
    m.add("windows", "glass", [f for i in range(4) for f in quad(foot[i], top[i], top[(i + 1) % 4], foot[(i + 1) % 4])])
    m.add("body", "paint", [f for i in range(4) for f in quad(top[i], crown[i], crown[(i + 1) % 4], top[(i + 1) % 4])] + quad(*crown[::-1]))
    for x in (0.55, -0.55):
        m.add("headlights", "front_light", quad((x - 0.13, 0.5, 2.115), (x + 0.13, 0.5, 2.115), (x + 0.13, 0.64, 2.115), (x - 0.13, 0.64, 2.115)))
        m.add("tail_lights", "rear_light", quad((x + 0.1, 0.62, -2.145), (x - 0.1, 0.62, -2.145), (x - 0.1, 0.76, -2.145), (x + 0.1, 0.76, -2.145)))
    for wheel, (x, z) in WHEELS.items():
        ring = lambda side: [(x + side * 0.1, 0.31 + 0.31 * math.cos(a), z + 0.31 * math.sin(a)) for a in (2 * math.pi * i / 8 for i in range(8))]
        m.add(wheel, "tyre", loft([ring(-1), ring(1)]))
    if name == "taxi":
        m.material("sign", "#f2f4f0", 0.5, glow="#4d6b4f")
        m.add("sign", "sign", box((0, 1.49, -0.35), (0.5, 0.14, 0.16)))
    return m


def build(name, version, quality="normal"):
    m = Model()
    m.material("paint", PAINTS[name], 0.35 if version > 1 else 0.9, 0.1 if version > 1 else 0)
    m.material("glass", "#1f2830", 0.15 if version > 1 else 0.9)
    m.material("tyre", "#1b1c1e", 0.95)
    m.material("front_light", "#fff7d6", 0.3, glow="#6b6450" if version > 1 else None)
    m.material("rear_light", "#d3201f", 0.4, glow="#4a0808" if version > 1 else None)
    if quality == "light":
        return far(m, name)
    if version == 1:
        m.add("body", "paint", box((0, 0.25, 0), (1.8, 0.75, 4.3)))
        m.add("windows", "glass", box((0, 1, -0.25), (1.6, 0.5, 2.3)))
        for key, z in (("front_light", 2.13), ("rear_light", -2.13)):
            m.add("headlights" if z > 0 else "tail_lights", key, box((-0.6, 0.65, z), (0.4, 0.18, 0.04)) + box((0.6, 0.65, z), (0.4, 0.18, 0.04)))
        for wheel, (x, z) in WHEELS.items():
            m.add(wheel, "tyre", box((x, 0, z), (0.2, 0.6, 0.6)))
    else:
        m.material("rim", "#b9bdc2", 0.35, 0.6)
        m.material("trim", "#26282b", 0.8)
        m.add("body", "paint", loft([oval(*s) for s in ((-2.13, 0.66, 0.42, 0.86), (-2.05, 0.8, 0.3, 0.97), (-1.75, 0.87, 0.25, 1.0), (-1.0, 0.9, 0.22, 0.98), (0.2, 0.9, 0.22, 0.95),
                                                        (0.95, 0.9, 0.22, 0.93), (1.55, 0.87, 0.24, 0.84), (1.95, 0.8, 0.28, 0.75), (2.1, 0.68, 0.36, 0.66))]), smooth=True)
        # the cabin: windows all around, a painted roof, four pillars
        low, high = [(-0.78, -1.75), (0.78, -1.75), (0.8, 0.98), (-0.8, 0.98)], [(-0.6, -1.2), (0.6, -1.2), (0.6, 0.18), (-0.6, 0.18)]
        foot, top = [(x, 0.9, z) for x, z in low], [(x, 1.42, z) for x, z in high]
        m.add("windows", "glass", [f for i in range(4) for f in quad(foot[i], top[i], top[(i + 1) % 4], foot[(i + 1) % 4])])
        roof = [(x * 1.04, 1.4, z * 1.03) for x, z in high]
        crown = [(x * 0.86, 1.5, z * 0.86 - 0.05) for x, z in high]
        m.add("body", "paint", [f for i in range(4) for f in quad(roof[i], crown[i], crown[(i + 1) % 4], roof[(i + 1) % 4])] + quad(*crown[::-1]))
        for i in range(4):
            (x, y, z), (u, v, w) = foot[i], top[i]
            for t, wide in ((0, 0.05),):
                a, b = (x * 1.012, y, z * 1.006), (u * 1.03, v, w * 1.03)
                m.add("body", "paint", loft([[(p[0] + dx, p[1], p[2] + dz) for dx, dz in ((wide, wide), (wide, -wide), (-wide, -wide), (-wide, wide))] for p in (a, b)]))
        for side in (1, -1):  # between the doors, the mirrors, the arches of the wheels
            m.add("body", "paint", loft([[(side * x + dx, y, -0.42 + dz) for dx, dz in ((0.03, 0.05), (0.03, -0.05), (-0.03, -0.05), (-0.03, 0.05))] for x, y in ((0.79, 0.93), (0.61, 1.42))]))
            m.add("body", "paint", box((side * 0.86, 0.92, 0.62), (0.08, 0.13, 0.16)))
            for _, z in list(WHEELS.values())[::2]:
                m.add("trim", "trim", disc((side * 0.83, 0.36, z), 0, 0.36, 0.13, 20))
            m.add("trim", "trim", box((side * 0.88, 0.24, 0.02), (0.035, 0.09, 1.85)))
            m.add("headlights", "front_light", disc((side * 0.55, 0.64, 2.06), 2, 0.115, 0.1, 12, 0.08))
            m.add("tail_lights", "rear_light", box((side * 0.58, 0.72, -2.1), (0.26, 0.13, 0.08)))
        m.add("trim", "trim", box((0, 0.36, 2.06), (0.9, 0.14, 0.1)) + box((0, 0.34, -2.09), (1.1, 0.12, 0.09)))
        m.add("trim", "rim", box((0, 0.44, 2.115), (0.46, 0.1, 0.02)) + box((0, 0.52, -2.14), (0.46, 0.1, 0.02)))
        for wheel, (x, z) in WHEELS.items():
            m.add(wheel, "tyre", disc((x, 0.31, z), 0, 0.31, 0.2, 20, 0.28))
            out = math.copysign(1, x)
            m.add(wheel, "rim", disc((x + out * 0.088, 0.31, z), 0, 0.19, 0.045, 14, 0.15))
    if name == "taxi":
        m.material("sign", "#f2f4f0", 0.5, glow="#4d6b4f" if version > 1 else None)
        m.add("sign", "sign", box((0, 1.49, -0.35), (0.5, 0.14, 0.16)))
    return m


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]), *sys.argv[4:5]).write(sys.argv[3], sys.argv[1].replace("_", " "), "Across Places 3D (CC0-1.0)")
