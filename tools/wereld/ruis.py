"""Eigen ruis in numpy. Elke functie krijgt 'cel': de maaswijdte op die plek. Details die kleiner zijn dan het net doven vanzelf uit."""
import numpy as np


def zacht(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def perlin(x, y, zaad=0):
    """Gradientruis, ongeveer -1 tot 1, golflengte 1."""
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64); xi = np.floor(x); yi = np.floor(y); u = (x - xi).astype(np.float32); v = (y - yi).astype(np.float32); xi = xi.astype(np.int64); yi = yi.astype(np.int64)
    def g(a, b, du, dv):
        h = (a * 374761393 + b * 668265263 + zaad * 2147483647) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; w = ((h ^ (h >> 16)) & 0xffff).astype(np.float32) * np.float32(2 * np.pi / 65536); return np.cos(w) * du + np.sin(w) * dv
    f = u * u * u * (u * (u * 6 - 15) + 10); k = v * v * v * (v * (v * 6 - 15) + 10); a = g(xi, yi, u, v); b = g(xi + 1, yi, u - 1, v); c = g(xi, yi + 1, u, v - 1); d = g(xi + 1, yi + 1, u - 1, v - 1)
    a += f * (b - a); c += f * (d - c); return (a + k * (c - a)) * 1.5


def past(golf, cel): return 1. if cel is None else 1 - zacht(np.asarray(cel) / golf, .22, .5)


def fbm(x, y, golf, octaven=5, zaad=0, cel=None, ruw=.5, richel=False):
    """Gestapelde ruis; golf = grootste golflengte (m). richel = scherpe ruggen in plaats van bollen."""
    s = 0.; a = 1.; t = 0.
    for i in range(octaven):
        c, si = np.cos(.6 * i + zaad), np.sin(.6 * i + zaad); w = past(golf, cel)
        if np.max(w) > 0: n = perlin((x * c - y * si) / golf + 17.3 * i, (x * si + y * c) / golf - 9.1 * i, zaad + i); s = s + a * w * ((1 - 2 * np.abs(n)) if richel else n)
        t += a; a *= ruw; golf /= 2.03
    return s / t
