"""Raken de poten elkaar op de echte, vervormde huid? Snijdt de onderpoten met elkaar en meet de kleinste ruimte ertussen.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/gang_huidbots.py -- UIT.json SIMMAP [12 13 14 ...] [stap=4]
gang_bots.py rekent met capsules om de botten en is veel sneller; dit is de controle daarop. SIMMAP komt van gang_reeks.py.
Een onderpoot is alle huid die voor meer dan de helft aan de botten onder elleboog of knie hangt. raak = beelden waarin driehoeken elkaar snijden.
"""
import json, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import gang_huid as GH
POTEN = dict(LA="a_L", LV="v_L", RA="a_R", RV="v_R"); PAREN = [("LA", "RA"), ("LV", "RV"), ("LA", "LV"), ("RA", "RV"), ("LA", "RV"), ("RA", "LV")]


def deel(H, k):
    """Punten en vlakken van een onderpoot: alle botten onder elleboog of knie."""
    z = k[-1]; b = [H.ix[n] for n in (f"tenen_{k}", f"kussen_{k}", *((f"onderbeen_{z}", f"middenvoet_{z}", f"sprong_h_{z}") if k[0] == "a" else (f"onderarm_{z}", f"middenhand_{z}", f"pols_h_{z}")))]; m = H.W[:, b].sum(1) > .5; F = H.F[m[H.F].all(1)]; i = np.unique(F); om = np.full(len(m), -1); om[i] = np.arange(len(i)); return i, om[F], [n for n, j in H.ix.items() if j in b]


def main():
    a = sys.argv[sys.argv.index("--") + 1:]; o = dict(x.split("=") for x in a if "=" in x); a = [x for x in a if "=" not in x]; H = GH.Huid(a[1]); D = {n: deel(H, k) for n, k in POTEN.items()}; print("BOTTEN", {n: (len(d[0]), d[2]) for n, d in D.items()}, flush=True); R = {}
    for p in sorted(Path(a[1]).glob("*.npz")):
        n = p.stem
        if a[2:] and not any(n.startswith(k) for k in a[2:]): continue
        N = H.laad(n); t = time.time(); raak = {}; ruim = {}; T = 0; erg = (0, 0., "")
        for f in range(0, N, int(o.get("stap", 4))):
            V = H.punten(f); T += 1; B = {}; geraakt = False
            for i, j in PAREN:
                P, Q = V[D[i][0]], V[D[j][0]]; g = float(np.maximum(P.min(0) - Q.max(0), Q.min(0) - P.max(0)).max())
                if g > .25: continue
                for k, X in ((i, P), (j, Q)):
                    if k not in B: B[k] = BVHTree.FromPolygons(X.tolist(), D[k][1].tolist())
                s = len(B[i].overlap(B[j])); kd = np.inf
                if not s:
                    for x in P[:: 3]:
                        r = B[j].find_nearest(x.tolist(), .3)
                        if r[3] is not None: kd = min(kd, r[3])
                w = f"{i}-{j}"; ruim[w] = min(ruim.get(w, 9.), 0. if s else kd)
                if s: raak[w] = raak.get(w, 0) + 1; geraakt = True; erg = max(erg, (s, round(f / 60, 2), w))
        R[n] = dict(beelden=T, raak={k: round(100 * v / T, 1) for k, v in raak.items()}, ruimte_cm={k: round(v * 100, 1) for k, v in ruim.items() if v < 9}, ergst=erg); print(f"{n:24s} {time.time() - t:4.0f} s", json.dumps(R[n]), flush=True)
    Path(a[0]).write_text(json.dumps(R, indent=1), encoding="utf8"); print("KLAAR", sum(bool(r["raak"]) for r in R.values()), "van", len(R), "proeven met rakende poten")


main()
