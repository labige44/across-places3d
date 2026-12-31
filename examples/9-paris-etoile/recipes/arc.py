#!/usr/bin/env python3
"""The recipe of the Arc de Triomphe: run it again, or make it better and give it the next number. CC0-1.0.

  python3 arc.py 2 arc-v2.glb     the shape: real vaults, cornice, sculptures. One colour, as version 1
  python3 arc.py 3 arc-v3.glb     the materials: blocks of stone, on the very same shape
  python3 arc.py 3 arc-v3-light.glb light         the same Arc from far: the vaults, the cornice, the stone
  python3 arc.py 3 arc-v3-detailed.glb detailed   the same Arc from near: rounder vaults, real figures on the friezes

Width along X, front (+Z) towards the Champs-Élysées. The outside comes from the map: 50.4 x 28.2 m at the cornice, 50 m high.
The two vaults are the published ones: 29.19 x 14.62 m and 18.68 x 8.44 m (French Wikipedia, 2026-12-31).
The sculptures and the reliefs are only suggested: they are drawn, not measured.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from shapes import Model, ball, band, box, disc, loft, moved, picture, sheet, tube  # noqa: E402

W, D, TOP = 23.7, 12.2, 38.0  # half width, half depth, bottom of the cornice
GREAT, SMALL = (14.62 / 2, 29.19), (8.44 / 2, 18.68)  # half width and height of the vaults


def vault(half, high, steps):
    """The outline of a way through, from the foot on the left to the foot on the right, over the top."""
    spring = high - half
    return [(-half, 0)] + [(-half * math.cos(math.pi * i / steps), spring + half * math.sin(math.pi * i / steps)) for i in range(steps + 1)] + [(half, 0)]


def pierced(half, top, hole):
    """A wall with its way through, anticlockwise."""
    return [(-half, 0)] + hole + [(half, 0), (half, top), (-half, top)]


def arch_band(half, high, wide, steps):
    """The moulding around a vault: (inner line, outer line), from left to right."""
    spring = high - half
    line = lambda r: [(-r * math.cos(math.pi * i / steps), spring + r * math.sin(math.pi * i / steps)) for i in range(steps + 1)]
    return line(half), line(half + wide)


def build(version, quality="normal"):
    m, dice = Model(), random.Random(1836)
    light, rich = quality == "light", quality == "detailed"
    if version < 3:
        for name in ("stone", "pale", "dark", "relief", "vault"):
            m.material(name, "#e2d8c6")
    else:
        courses = 5  # of 0.8 m each, on a picture of 8 x 4 m

        def blocks(x, y):
            row, inside = divmod(y, 256 // courses)
            shift = 0 if row % 2 else 51
            column, along = divmod((x + shift) % 512, 102)
            joint = inside < 2 or along < 2
            tone = random.Random(row * 31 + column * 7).uniform(-9, 9)
            grain = random.Random(x * 7919 + y).uniform(-3, 3)
            return [v + tone + grain - (46 if joint else 0) for v in (238, 233, 222)]
        m.material("stone", "#e6dbc4", 0.92, image=picture(256, 128, lambda x, y: blocks(x * 2, y * 2)) if light else picture(512, 255, blocks), span=(8, 4))
        m.material("pale", "#efe6d3", 0.85)
        m.material("dark", "#b7a88e", 0.95)
        m.material("relief", "#d8cbb0", 0.8)
        m.material("vault", "#cfc2a8", 0.95)
    round_great, round_small = (10, 8) if light else (48, 32) if rich else (24, 16)
    great, small = vault(*GREAT, round_great), vault(*SMALL, round_small)
    # the body: four walls, each with its way through
    front = lambda s: lambda u, v: (u * s, v, D * s)
    side = lambda s: lambda u, v: (W * s, v, -u * s)
    for s in (1, -1):
        m.add("body", "stone", sheet(pierced(W, TOP, great), front(s)) + sheet(pierced(D, TOP, small), side(s)))
    # inside: the walls of the great way are pierced by the small one
    for s in (1, -1):
        m.add("body", "vault", sheet(pierced(D, GREAT[1] - GREAT[0], small), lambda u, v: (GREAT[0] * s, v, u * s)))
        for low, high in ((GREAT[0], W),):
            m.add("body", "vault", band(small, lambda u, v, d: (d * s, v, u * s), low, high))
    m.add("body", "vault", band(great[1:-1], lambda u, v, d: (u, v, d), D, -D))
    if light:
        return far(m)
    # mouldings
    pale = []
    for half, high, wide, steps, put in [(*GREAT, 1.7, round_great, lambda s: lambda u, v, d: (u * s, v, (D + d) * s)), (*SMALL, 1.1, round_small, lambda s: lambda u, v, d: ((W + d) * s, v, -u * s))]:
        inner, outer = arch_band(half, high, wide, steps)
        for s in (1, -1):
            place = put(s)
            for i in range(steps):
                pale += sheet([inner[i + 1], inner[i], outer[i], outer[i + 1]], lambda u, v: place(u, v, 0.4))
            pale += band(outer, place, 0.4, 0) + band(inner, place, 0, 0.4)
    for s in (1, -1):
        for x in (-1, 1):
            pale += box((x * (GREAT[0] + W) / 2, GREAT[1] - GREAT[0] - 0.9, s * (D + 0.15)), (W - GREAT[0], 0.9, 0.3))
        for z in (-1, 1):
            pale += box((s * (W + 0.15), SMALL[1] - SMALL[0] - 0.7, z * (SMALL[0] + D) / 2), (0.3, 0.7, D - SMALL[0]))
            pale += box((s * (GREAT[0] + W) / 2, 0, z * (D + SMALL[0]) / 2), (W - GREAT[0] + 0.7, 2.2, D - SMALL[0] + 0.7))
        pale += box((0, GREAT[1] - 1.2, s * (D + 0.35)), (1.9, 3.2, 0.9)) + box((s * (W + 0.3), SMALL[1] - 0.8, 0), (0.8, 2.2, 1.4))
    m.add("mouldings", "pale", pale)
    # under the cornice: a long frieze of small figures
    m.add("frieze", "pale", box((0, 32.6, 0), (2 * W + 0.7, 0.7, 2 * D + 0.7)))
    figures = []
    for s in (1, -1):
        for half, place in ((W, lambda u: (u, s * D)), (D, lambda u: (s * W, u))):
            u = -half + 0.6
            while u < half - 0.4:
                tall, wide = dice.uniform(1.8, 2.5), dice.uniform(0.45, 0.8)
                x, z = place(u)
                if rich:  # someone instead of a block
                    figures += moved(person((dice.uniform(-0.6, 1), dice.uniform(-0.6, 1))), (x, 33.5, z), (0 if s > 0 else 180) if half == W else s * 90, (tall * 1.25, tall * 1.12, tall * 1.6))
                else:
                    figures += box((x, 33.6, z), (wide, tall, 0.5) if half == W else (0.5, tall, wide))
                u += wide + dice.uniform(0.12, 0.4)
    m.add("frieze", "relief", figures, smooth=rich)
    m.add("cornice", "pale", box((0, 36.6, 0), (2 * W + 0.5, 1.4, 2 * D + 0.5)) + box((0, TOP, 0), (2 * W + 1.4, 0.9, 2 * D + 1.4)) + box((0, 39.6, 0), (50.4, 1.4, 28.2)))
    teeth = []
    for s in (1, -1):
        teeth += [f for i in range(-22, 23) for f in box((i * 1.08, 38.9, s * (D + 1.15)), (0.55, 0.7, 0.9))]
        teeth += [f for i in range(-11, 12) for f in box((s * (W + 0.85), 38.9, i * 1.08), (0.6, 0.7, 0.55))]
    m.add("cornice", "pale", teeth)
    # the attic, with its shields
    m.add("attic", "stone", box((0, 41, 0), (47.4, 6, 24.4)))
    m.add("attic", "pale", box((0, 41, 0), (47.9, 0.8, 24.9)) + box((0, 46.2, 0), (48.4, 0.8, 25.4)))
    shields = []
    for s in (1, -1):
        for i in range(10):
            x = -20.7 + i * 4.6
            shields += disc((x, 44, s * 12.3), 2, 1.25, 0.5, 28 if rich else 14, 0.8)
        for i in range(5):
            shields += disc((s * 23.8, 44, -9.2 + i * 4.6), 0, 1.25, 0.5, 28 if rich else 14, 0.8)
    m.add("attic", "relief", shields)
    m.add("roof", "dark", box((0, 47, 0), (22.7, 2, 13.5)))
    m.add("roof", "pale", box((0, 49, 0), (16.4, 1, 12.2)))
    # four groups of statues, on the piers, and six reliefs above
    for s in (1, -1):
        for x in (-15.5, 15.5):
            m.add("sculptures", "pale", box((x, 0, s * (D + 0.75)), (8.2, 6, 1.5)))
            lumps = []
            lumps += box((x, 6, s * (D + 0.4)), (6.6, 0.8, 1.2)) + box((x - 0.2, 6.8, s * (D + 0.25)), (4.2, 2.6, 0.9))
            for dx, foot, out, tall, arms in ((-2.5, 6.8, 0.75, 4.6, (0.5, -0.3)), (-0.9, 6.8, 0.95, 5.2, (-0.2, 0.9)), (0.9, 6.8, 0.95, 5.3, (1.0, -0.2)), (2.5, 6.8, 0.75, 4.5, (-0.3, 0.6)), (-1.5, 9.4, 0.4, 4.6, (0.9, 0.1)), (0.2, 9.4, 0.5, 5.0, (0.3, 1.0)), (1.7, 9.4, 0.4, 4.4, (0.8, 0.4))):
                lumps += moved(person(arms, rich), (x + dx, foot, s * (D + out)), 0 if s > 0 else 180, (tall, tall, tall))
            top = moved(person((1.0, 0.8), rich), (x, 12.6, s * (D + 0.75)), 0 if s > 0 else 180, (5.4, 5.4, 5.4))
            for side in (1, -1):  # the wings of the figure above
                wing = [(0.2, 15.2), (1.5, 15.0), (2.9, 16.6), (3.3, 18.6), (1.7, 17.6), (0.3, 16.6)]
                wing = [(u * side, v) for u, v in wing][::side]
                top += sheet(wing, lambda u, v: (x + u * s, v, s * (D + 0.65))) + band((wing + wing[:1])[::-1], lambda u, v, d: (x + u * s, v, s * (D + d)), 0, 0.65)
            m.add("sculptures", "relief", lumps + top, smooth=rich)
            m.add("reliefs", "pale", frame(8.6, 4.8, lambda u, v, d: (x + u * s, 26.6 + v, s * (D + d))))
            m.add("reliefs", "relief", crowd(dice, lambda u: (x + u, 24.7, s * (D + 0.1)), (0.55, 0.5), 7.6, (0 if s > 0 else 180) if rich else None), smooth=rich)
        m.add("reliefs", "pale", frame(8.6, 4.8, lambda u, v, d: (s * (W + d), 26.6 + v, -u * s)))
        m.add("reliefs", "relief", crowd(dice, lambda u: (s * (W + 0.1), 24.7, u), (0.5, 0.55), 7.6, s * 90 if rich else None), smooth=rich)
    return m


def far(m):
    """The light quality: what one still sees from the other end of the avenue."""
    m.add("mouldings", "pale", [f for s in (1, -1) for x in (-1, 1) for f in box((x * (GREAT[0] + W) / 2, 0, s * (D + 0.75)), (8.2, 6, 1.5))])
    m.add("frieze", "relief", box((0, 33.3, 0), (2 * W + 0.4, 2.6, 2 * D + 0.4)))
    m.add("cornice", "pale", box((0, 32.6, 0), (2 * W + 0.7, 0.7, 2 * D + 0.7)) + box((0, 36.6, 0), (2 * W + 1.4, 2.3, 2 * D + 1.4)) + box((0, 38.9, 0), (50.4, 2.1, 28.2)))
    m.add("attic", "stone", box((0, 41, 0), (47.4, 5.2, 24.4)))
    m.add("attic", "pale", box((0, 46.2, 0), (48.4, 0.8, 25.4)))
    m.add("roof", "dark", box((0, 47, 0), (22.7, 2, 13.5)))
    m.add("roof", "pale", box((0, 49, 0), (16.4, 1, 12.2)))
    slab = lambda u, v, w, h: [(u - w / 2, v), (u + w / 2, v), (u + w / 2, v + h), (u - w / 2, v + h)]
    for s in (1, -1):
        for x in (-15.5, 15.5):  # each group of statues is one stone, narrower at the top
            ring = lambda y, w, d: [(x - w, y, s * (D - 0.1)), (x + w, y, s * (D - 0.1)), (x + w, y, s * (D + d)), (x - w, y, s * (D + d))][::-s]
            m.add("sculptures", "relief", loft([ring(6, 3.2, 1.1), ring(11, 2.9, 1.0), ring(14, 1.6, 0.8), ring(18.2, 0.9, 0.5)]))
            m.add("reliefs", "relief", sheet(slab(x, 24.6, 7.9, 4), lambda u, v: (u if s > 0 else 2 * x - u, v, s * (D + 0.12))))
        m.add("reliefs", "relief", sheet(slab(0, 24.6, 7.9, 4), lambda u, v: (s * (W + 0.12), v, -u * s)))
    return m


def person(arms, rich=False):
    """Someone standing, 1 high, in a long coat. arms: how high each hand goes, from -1 to 1."""
    around = 16 if rich else 8
    ring = lambda y, w, d: [(w * math.cos(a), y, -d * math.sin(a)) for a in (2 * math.pi * i / around for i in range(around))]
    out = loft([ring(0, 0.15, 0.1), ring(0.22, 0.12, 0.09), ring(0.48, 0.1, 0.075), ring(0.6, 0.095, 0.07), ring(0.76, 0.135, 0.08), ring(0.83, 0.1, 0.06), ring(0.87, 0.035, 0.035)])
    out += ball((0, 0.93, 0.01), (0.055, 0.072, 0.062), 2 if rich else 1)
    for side, high in zip((1, -1), arms):
        out += tube([(side * 0.12, 0.79, 0), (side * 0.21, 0.72 + 0.1 * high, 0.05), (side * (0.24 - 0.06 * abs(high)), 0.68 + 0.36 * high, 0.09)], [0.035, 0.03, 0.022], 10 if rich else 6)
    return out


def frame(wide, tall, place):
    """The border of a relief."""
    w, h, b, d = wide / 2, tall / 2, 0.35, 0.35
    out = []
    for u0, u1, v0, v1 in ((-w, w, h - b, h), (-w, w, -h, b - h), (-w, b - w, b - h, h - b), (w - b, w, b - h, h - b)):
        out += sheet([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], lambda u, v: place(u, v, d))
        out += band([(u0, v0), (u0, v1), (u1, v1), (u1, v0), (u0, v0)], place, d, 0)
    return out


def crowd(dice, place, thick, wide, turn=None):
    """The people of a relief: blocks with a head or, with turn, real figures that look this way."""
    out, u = [], -wide / 2
    while u < wide / 2:
        tall = dice.uniform(2.0, 3.3)
        x, y, z = place(u)
        out += moved(person((dice.uniform(-0.8, 1), dice.uniform(-0.8, 1))), (x, y - 0.1, z), turn, (tall * 1.15, tall * 1.18, tall * 1.5)) if turn is not None else box((x, y, z), (thick[0], tall, thick[1])) + moved(ball((0, 0, 0), (0.27, 0.33, 0.27), 0), (x, y + tall + 0.2, z))
        u += 0.72
    return out


if __name__ == "__main__":
    build(int(sys.argv[1]), *sys.argv[3:4]).write(sys.argv[2], "Arc de Triomphe", "Across Places 3D (CC0-1.0); OpenStreetMap contributors (ODbL-1.0)")
