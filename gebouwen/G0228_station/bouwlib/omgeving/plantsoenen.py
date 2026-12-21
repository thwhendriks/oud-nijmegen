"""E2. Plantsoenen en bomen."""
import math


def boom(B, x, y, h=9.0, r=2.6):
    B.paal("stam", x, y, 0, h * 0.5, 0.16, 6, r1=0.1)
    zc = h * 0.68
    lagen = 5
    for i in range(lagen):
        a0 = -math.pi / 2 + math.pi * i / lagen
        a1 = -math.pi / 2 + math.pi * (i + 1) / lagen
        B.ring("blad", x, y, max(0.0, r * math.cos(a0)), zc + h * 0.32 * math.sin(a0), max(0.0, r * math.cos(a1)), zc + h * 0.32 * math.sin(a1), 9)


def bouw_plantsoenen(B, o):
    for (x, y) in o.get("bomen", []):
        boom(B, x, y)
