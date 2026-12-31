"""Draait gang_kern.py buiten Unreal: voor proeven, metingen en het bakken van bewegingen in Blender. Alleen numpy."""
import json, math
from pathlib import Path
import numpy as np
import gang_kern as K, slurf_sim as SS
from slurf_kern import V, Q
RUST = dict(gVar=1., gKopX=0., gKopZ=0., gSpier=1., gVeer=1., gHoog=0., gAdem=0., gLeef=0., gOorL=0., gOorR=0., gStaart=0.)


# maten die na fase 8B zijn bijgekomen, met de waarde waarbij de kern precies doet wat hij toen deed
LATER = dict(vorm=0., op_v=.35, neer_v=.45, op_a=.35, neer_a=.45, duur=0., af_t=.5, af_p=1.8, zr_a=.34, zr_b=.38, zr_c=.96, vrij_a=0., vrij_v=0., vrij_l=0., Px=0., voorlast=0., wacht=0.)


def aanvullen(J):
    """Een gegevensbestand van een oudere kern bruikbaar houden."""
    J["gMaat"] = list(J["gMaat"]) + [LATER[k] for k in K.MAAT[len(J["gMaat"]):]]; J.setdefault("gZK", [0] * len(J["gZO"])); return J


class Gang:
    def __init__(s, gegevens, terrein, maat=None):
        s.J = J = aanvullen(json.loads(Path(gegevens).read_text(encoding="utf8"))); s.t = terrein; s.vast = {k: ([V(*q) for q in J[k]] if t[0] == "V" else list(J[k])) for k, t in K.GVAST.items()}; s.nz = len(J["gZO"])
        for k, v in (maat or {}).items(): s.vast["gMaat"][K.MAAT.index(k)] = v
        o = lambda n: [V(0., 0., 0.) for _ in range(n)]; e = lambda n: [Q(0., 0., 0., 1.)] * n; nz = s.nz
        s.g = dict(gLos=[0] * 4, gS=[0.] * 4, gT=[.5] * 4, gTel=[0] * 4, gVP=o(4), gVN=o(4), gVY=[0.] * 4, gAP=o(4), gAN=o(4), gAY=[0.] * 4, gDP=o(4), gDN=o(4), gDY=[0.] * 4, gHo=[0.] * 4, gRol=[0.] * 4, gRl=[0.] * 4, gLast=[0.] * 4, gDruk=[1.] * 4, gRek=[0.] * 4, gUit=[0.] * 4, gDF=o(4), gDV=o(4), gRP=o(9), gRQ=e(9), gPP=o(24), gPQ=e(24), gSC=o(4), gZX=o(nz), gZV=o(nz), gZR=e(nz), gZB=o(nz), gHk=[0.] * 16, gAct=[0.] * 16)
        s.los = {k: (V(0., 0., 0.) if t == "V" else 0.) for k, t in K.GGEHEUGEN.items() if not t.endswith("[]")}; s.R0 = {b: np.array(q["M"]) for b, q in J["rust"].items()}
        assert [k for k, t in K.GGEHEUGEN.items() if t.endswith("[]")] == list(s.g)
    def stap(s, dt, x, y, z=0., **w):
        K.bodem_z = lambda p: s.t.hoogte(p.x, p.y); K.bodem_n = lambda p: V(*s.t.normaal(p.x, p.y)); w = {**RUST, **w}
        u = K.gang(gDt=dt, gPlek=V(x, y, z), gNZ=s.nz, **{k: w[k] for k in list(K.GINVOER)[2:-1]}, **s.vast, **s.los, **s.g); s.los = dict(zip(s.los, u))
    def matrices(s):
        """4x4 per bot in de wereld. Botten die de kern niet zelf zet gaan mee met hun ouder: kaak, ogen en slurf met de kop."""
        U = {}; g = s.g
        def zet(b, p, q, sc=None): M = np.eye(4); R = SS.mat(q); M[:3, :3] = R @ s.R0[b][:3, :3] * (1 if sc is None else np.array(list(sc))); M[:3, 3] = list(p); U[b] = M; return R
        for b, p, q in zip(s.J["romp"], g["gRP"], g["gRQ"]): zet(b, p, q)
        D = dict(zip(s.J["romp"], g["gRQ"]))
        for i, pt in enumerate(s.J["poten"]):
            for j, b in enumerate(pt["botten"]):
                if b: zet(b, g["gPP"][i * 6 + j], g["gPQ"][i * 6 + j], g["gSC"][i] if j == 5 else None); D[b] = g["gPQ"][i * 6 + j]
            for n, bo, on in pt["half"]: q = K.norm(K.half(kort(D[on] * K.inv(D[bo]))) * D[bo]); zet(n, U[on][:3, 3] + SS.mat(D[on]) @ (s.R0[n][:3, 3] - s.R0[on][:3, 3]), q)
        for j, b in enumerate(s.J["veren"]):
            if j == 0: k = s.J["gZO"][0]; p = np.array(list(g["gRP"][k])) + SS.mat(g["gRQ"][k]) @ (np.array(s.J["gZP"][0]) - s.J["gWer"][k]); r = p + SS.mat(g["gRQ"][k]) @ (np.array(s.J["gZT"][0]) - s.J["gZP"][0]); zet(b, p + np.array(list(g["gZX"][0])) - r, g["gRQ"][k])
            else: k = s.J["gZO"][j]; q = g["gZR"][j]; p = np.array(list(g["gZX"][k - 100])) if k >= 100 else np.array(list(g["gRP"][k])) + SS.mat(g["gRQ"][k]) @ (np.array(s.J["gZP"][j]) - s.J["gWer"][k]); zet(b, p, q)
        kop = U["kop"] @ np.linalg.inv(s.R0["kop"]); U["wortel"] = np.eye(4)
        for b in s.R0:
            if b not in U: U[b] = kop @ s.R0[b]
        return U


def kort(q): return Q(-q.x, -q.y, -q.z, -q.w) if q.w < 0 else q
