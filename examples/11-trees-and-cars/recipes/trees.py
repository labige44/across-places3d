#!/usr/bin/env python3
"""The recipe of the trees: run it again, or make them better and give them the next number. CC0-1.0.

  python3 trees.py plane_tree 1 plane_tree-v1.glb     a ball on a stick
  python3 trees.py plane_tree 2 plane_tree-v2.glb     a trunk, branches, leaves in clumps
  python3 trees.py lime_tree 1 lime_tree-v1.glb       taller and narrower
  python3 trees.py cherry_tree 1 cherry_tree-v1.glb   in blossom
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from shapes import Model, ball, fitted, tube  # noqa: E402

KINDS = {
    # size, foot of the leaves, bark, three greens, clumps, seed
    "plane_tree": ((7, 10, 7), 0.33, "#a59c86", ("#5d8a45", "#6f9c50", "#86b061"), 19, 5),
    "lime_tree": ((5.2, 11, 5.2), 0.24, "#6e5f4c", ("#4f7f3f", "#5f9149", "#79a65a"), 18, 8),
    "cherry_tree": ((6, 6, 6), 0.36, "#5b4138", ("#e79ab4", "#f2b6c9", "#f9d5df"), 17, 3),
}


def build(kind, version):
    size, foot, bark, greens, clumps, seed = KINDS[kind]
    m, dice = Model(), random.Random(seed)
    if kind == "plane_tree" and version == 1:
        m.material("bark", "#7a5b3f")
        m.material("leaves", "#6f9a55")
        trunk = tube([(0, 0, 0), (0, 4.2, 0)], [0.2, 0.18], 8)
        ring = lambda r, y: [(r * math.cos(i * math.pi / 4), y, r * math.sin(i * math.pi / 4)) for i in range(8)]
        from shapes import loft
        leaves = loft([ring(3.2, 3.5)[::-1], ring(3.5, 5)[::-1], ring(3.5, 7.4)[::-1], ring(2.5, 9.2)[::-1], ring(0.4, 10)[::-1]])
        trunk, leaves = fitted([trunk, leaves], size)
        m.add("trunk", "bark", trunk)
        m.add("leaves", "leaves", leaves)
        return m
    m.material("bark", bark, 0.95)
    for n, green in enumerate(greens):
        m.material(f"leaves_{n + 1}", green, 0.85)
    w, h = size[0] / 2, size[1]
    low = h * foot
    fork = low * 1.05
    wood = tube([(0, 0, 0), (0.03, 0.35, 0), (0.05, fork * 0.6, 0.03), (0, fork, 0)], [0.036 * h, 0.026 * h, 0.022 * h, 0.02 * h], 8)
    heads = []
    for i in range(clumps):  # clumps of leaves, around and up, the last ones on top
        turn, level = i * 2.4 + dice.uniform(-0.3, 0.3), i / (clumps - 1)
        far = w * (0.74 if level < 0.5 else 0.74 - (level - 0.5) * 1.3) * dice.uniform(0.8, 1.08)
        r = w * (0.39 - 0.06 * level) * dice.uniform(0.85, 1.2)
        heads.append((far * math.cos(turn), low + (h - low) * (0.14 + 0.72 * level) + dice.uniform(-0.25, 0.25), far * math.sin(turn), r))
    for x, y, z, r in heads[:7]:
        wood += tube([(0, fork * 0.85, 0), (x * 0.45, (fork + y) / 2 - 0.1, z * 0.45), (x * 0.85, y, z * 0.85)], [0.015 * h, 0.01 * h, 0.005 * h], 5)
    groups = [wood, [], [], []]
    for n, (x, y, z, r) in enumerate(heads + [(0, low + (h - low) * 0.42, 0, w * 0.68)]):
        shade = 1 if n == len(heads) else 1 + min(2, max(0, round((y - low) / (h - low) * 2.6 - 0.4 + dice.uniform(-0.5, 0.5))))
        groups[shade] += ball((x, y, z), (r, r * (0.86 if n < len(heads) else 1.1), r), 1, 0.1, seed * 100 + n)
    groups = fitted(groups, size)
    m.add("trunk", "bark", groups[0], smooth=True)
    for n in (1, 2, 3):
        m.add("leaves", f"leaves_{n}", groups[n])
    return m


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2])).write(sys.argv[3], sys.argv[1].replace("_", " "), "Across Places 3D (CC0-1.0)")
