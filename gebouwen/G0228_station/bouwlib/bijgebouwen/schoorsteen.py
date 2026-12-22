"""Fabrieksschoorsteen van het ketelhuis (D3.2), naar HUA 959-3215. Nu nog een kale ronde schacht."""


def fabrieksschoorsteen(B, s):
    """Bouwt verder in het gekozen bouwdeel (ketelhuis)."""
    x, y, h, r0, r1 = s["x_m"], s["y_m"], s["hoogte_m"], s["straal_voet_m"], s["straal_top_m"]
    B.doos("baksteen", x - r0 - 0.3, y - r0 - 0.3, 0, x + r0 + 0.3, y + r0 + 0.3, 3.0)
    B.ring("baksteen", x, y, r0, 3.0, r1, h, 12)
    B.ring("natuursteen", x, y, r1 + 0.12, h - 0.5, r1 + 0.12, h, 12)
    B.schijf("roet", x, y, r1 - 0.15, h - 0.05, 12)
