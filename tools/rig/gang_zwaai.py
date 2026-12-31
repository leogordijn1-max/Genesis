"""Meet hoe een voet door de lucht gaat: duur, pieksnelheid, versnelling, ruk en stilvallen halverwege. Zonder Blender.

python tools/rig/gang_zwaai.py GEGEVENS.json [PROFIELMODULE] [gang=A|B|C] [MAAT=waarde ...]
Pieksnelheid / gemiddelde: 1,0 = overal even snel; een mens zit rond 1,5; 1,9 is een wiskundige rust-tot-rust-kromme.
"""
import importlib, json, sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "profielen")]
import gang_sim as GS, gang_regie as GR


class Vlak:
    def hoogte(s, x, y): return 0.
    grond = hoogte
    def normaal(s, x, y): return 0., 0., 1.


def meet(gegevens, PG, v, maat=None, duur=16., fps=120, **wens):
    g = GS.Gang(gegevens, Vlak(), maat); k = GR.Koers(PG); E, L, T, X, S = [], [], [], [], []; dt = 1 / fps
    for f in range(int(duur * fps)): k.stap(dt, v=v, **wens); g.stap(dt, k.x, k.y, 0., **k.invoer()); E.append([tuple(g.g["gPP"][i * 6 + 3]) for i in range(4)]); T.append([tuple(q) for q in g.g["gVP"]]); L.append(list(g.g["gLos"])); X.append(k.v); S.append(list(g.g["gRol"]))
    n0 = int(6 * fps); E, T, L, R = np.array(E)[n0:], np.array(T)[n0:], np.array(L)[n0:] > 0, np.array(S)[n0:]; vt = np.linalg.norm(np.diff(T, axis=0), axis=2)[:, :] * fps; ve = np.linalg.norm(np.diff(E, axis=0), axis=2) * fps; ae = np.linalg.norm(np.diff(E, 2, axis=0), axis=2) * fps ** 2; je = np.linalg.norm(np.diff(E, 3, axis=0), axis=2) * fps ** 3; r = {}
    for naam, idx in (("achter", (0, 2)), ("voor", (1, 3))):
        d, p, q, stil, voorbij = [], [], [], [], []
        for i in idx:
            op = np.flatnonzero(~L[:-1, i] & L[1:, i]) + 1; neer = np.flatnonzero(L[:-1, i] & ~L[1:, i]) + 1
            for a in op:
                b = neer[neer > a]
                if not len(b) or b[0] >= len(vt): continue
                b = b[0]; u = vt[a:b, i]; d.append((b - a) / fps); p.append(u.max()); q.append(u.max() / u.mean()); n = b - a; m = u[n // 5:4 * n // 5]; stil.append(m.min() / u.max())
                h = np.flatnonzero(R[max(a - int(1.5 * fps), 0):a, i] < .06); voorbij.append((min(a, int(1.5 * fps)) - h[-1]) / fps if len(h) else 0.)
        r[naam] = dict(zwaai_s=round(float(np.mean(d)), 2), hiel_voor_los_s=round(float(np.mean(voorbij)), 2), piek=round(float(np.mean(p)), 2), piek_gem=round(float(np.mean(q)), 2), dal_midden=round(float(np.min(stil)), 2), enkel_piek=round(float(ve[:, idx].max()), 2), enkel_acc=round(float(ae[:, idx].max()), 1), enkel_ruk=round(float(je[:, idx].max())), steun=round(float(1 - L[:, idx].mean()), 2)) if d else None
    r["los"] = np.bincount(L.sum(1), minlength=5)[:4] / len(L); return r


if __name__ == "__main__":
    a = sys.argv[1:]; PG = importlib.import_module(a[1] if len(a) > 1 and "=" not in a[1] else "mammoet_leeft"); m = dict(q.split("=") for q in a[1:] if "=" in q); v = m.pop("gang", None); m = {**({**importlib.import_module("mammoet_gang").GANG, **PG.VARIANTEN[v]} if v else {}), **{k: float(q) for k, q in m.items()}}
    for n, v in PG.SNELHEID.items():
        r = meet(a[0], PG, v, m); print(f"{n:14s}", *(f"{k}: " + " ".join(f"{b}={c}" for b, c in r[k].items()) + " |" for k in ("achter", "voor")), "los", np.round(r["los"], 2))
