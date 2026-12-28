"""Rekenwerk in losse processen. Threads helpen hier nauwelijks: de vorm bestaat uit veel kleine numpy-stappen
die op elkaars Python-slot wachten. De processen draaien op de Python die bij Blender zit, zonder bpy."""
import multiprocessing as mp, sys
from pathlib import Path
import numpy as np
_m = None


def _start(stand, asym):
    global _m
    from vorm import Mammoet
    _m = Mammoet(stand, asym)


def afstand(P):
    return _m((P[:, 0], P[:, 1], P[:, 2])).astype(np.float32)


def helling(P, e=.35):
    d = _m((P[:, 0], P[:, 1], P[:, 2])); g = []
    for i in range(3):
        Q = P.copy(); Q[:, i] += e; g.append((_m((Q[:, 0], Q[:, 1], Q[:, 2])) - d) / e)
    return np.stack(g, -1), d


def werkers(stand, asym, n=6):
    exe = next((p for p in (Path(sys.prefix) / "bin/python.exe", Path(sys.prefix) / "bin/python3", Path(sys.prefix) / "bin/python") if p.is_file()), None)
    ctx = mp.get_context("spawn")
    if exe: ctx.set_executable(str(exe))
    hoofd = sys.modules["__main__"]; oud = hoofd.__dict__.pop("__file__", None)   # kindprocessen hoeven bouw.py niet te laden
    try: return ctx.Pool(n, _start, (stand, asym))
    finally:
        if oud: hoofd.__file__ = oud
