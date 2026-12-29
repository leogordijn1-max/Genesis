"""Natuurlijke staande houding als extra vormsleutel 'houding' op alle onderdelen. De neutrale vorm verandert niet: waarde 0 is v014, waarde 1 de houding.

blender -b models/local/mammoth-v014.blend --python-exit-code 1 -P tools/mammoet/houding.py -- models/local/mammoth-v014-houding.blend

Geen rig en geen simulatie. Een vaste vervorming in drie stappen: slurf (keten van kleine draaiingen), kop (draaiing om de nek), romp en poten (verschuiving).
Ogen, slagtanden en nagels liggen geheel in een gebied met gewicht 1 en blijven dus star.
"""
import sys
from pathlib import Path
import bpy, numpy as np

KOP = dict(draai=13., knik=-3.5, kantel=3.)                        # graden: naar de linkerkant (y < 0), omlaag, scheef
SLURF_OPZIJ = ((1.85, 1.35, -9.), (1.35, .78, 17.))              # hoogte van, tot, totale draaiing in graden
SLURF_VOOR = ((1.85, 1.40, -5.), (1.25, .78, 13.))
ROMP = np.array([-.045, -.075, -.018])                              # gewicht naar links voor (m)
POTEN = (((-1.42, -.30), 1, -.21), ((.70, 1.80), -1, .17))         # bereik in x, zijde (1 = rechts), stap in x (m)


def zacht(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def draai(P, as_, punt, hoek):
    """Rodrigues, met een hoek (radialen) per punt."""
    a = np.array(as_, float); q = P - punt; c, s = np.cos(hoek)[:, None], np.sin(hoek)[:, None]; return q * c + np.cross(a, q) * s + a * (q @ a)[:, None] * (1 - c) + punt


def warp(R, slurf):
    """R = punten in de rusthouding. slurf = alleen de huid buigt mee met de slurf, slagtanden niet."""
    x, y, z = R.T; P = R.copy(); kop = np.maximum(zacht(-x + .6 * (np.minimum(z, 2.4) - 2.4), .85, 1.42), zacht(-x, 1.60, 1.80))
    if slurf:
        m = zacht(-x, 1.98, 2.08); H = []
        for as_, reeks in (((1, 0, 0), SLURF_OPZIJ), ((0, 1, 0), SLURF_VOOR)):
            for van, tot, hoek in reeks: H += [(h, as_, hoek / 10) for h in np.linspace(van, tot, 10)]
        for h, as_, hoek in sorted(H): P = draai(P, as_, np.array([-2.40, -.08, h]), np.radians(hoek) * zacht(h - z, -.09, .09) * m)      # van onder naar boven, elk om zijn plek in rust
    nek = np.array([-1.12, 0, 2.50])
    for as_, g in (((0, 1, 0), KOP["knik"]), ((1, 0, 0), KOP["kantel"]), ((0, 0, 1), KOP["draai"])): P = draai(P, as_, nek, np.radians(g) * kop)
    P += ROMP * np.maximum(zacht(z, .16, 1.30), kop)[:, None]
    for (a, b), zij, stap in POTEN: P[:, 0] += stap * (1 - zacht(z, .24, 1.50)) * zacht(x, a - .10, a + .08) * (1 - zacht(x, b - .08, b + .10)) * zacht(y * zij, .0, .14) * (1 - kop)
    return P


def main():
    uit = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    if uit.exists() and "werk" not in uit.stem: raise SystemExit(f"{uit.name} bestaat al")
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        n = len(o.data.vertices); k = o.data.shape_keys; bron = k.reference_key.data if k else o.data.vertices; v = np.empty(n * 3); bron.foreach_get("co", v); M = np.array(o.matrix_world); W = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        Q = (warp(W, not o.name.startswith("slagtand")) - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T
        if not k: o.shape_key_add(name="rust", from_mix=False)
        s = o.shape_key_add(name="houding", from_mix=False); s.data.foreach_set("co", Q.astype(np.float32).ravel()); s.value = 1.
        terug = np.empty(n * 3); o.data.shape_keys.reference_key.data.foreach_get("co", terug); print("HOUDING", o.name, "max cm", round(float(np.nanmax(np.linalg.norm(Q - v.reshape(-1, 3), axis=1)) * 100), 1), "neutraal gelijk", bool(np.allclose(terug, v, atol=1e-6, equal_nan=True)))
    bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); print("KLAAR", uit.name)


if __name__ == "__main__": main()
