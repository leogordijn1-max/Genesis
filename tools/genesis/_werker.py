"""Rekenprocessen voor vormbouw.py. Los bestand zonder bpy, zodat de kindprocessen licht blijven."""
import importlib, sys
import numpy as np
_m = None


def start(paden, spec, args):
    global _m
    sys.path[:0] = paden; mod, klasse = spec.split(":"); _m = getattr(importlib.import_module(mod), klasse)(*args)


def afstand(P): return _m((P[:, 0], P[:, 1], P[:, 2])).astype(np.float32)


def helling(a):
    P, e = a; d = _m((P[:, 0], P[:, 1], P[:, 2])); g = []
    for i in range(3): Q = P.copy(); Q[:, i] += e; g.append((_m((Q[:, 0], Q[:, 1], Q[:, 2])) - d) / e)
    return np.stack(g, -1), d


def plooien(P): return _m.plooien(P)
