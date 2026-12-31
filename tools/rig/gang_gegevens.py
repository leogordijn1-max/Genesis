"""Maakt de vaste gegevens voor gang_kern.py uit de ruststand van een rig: python tools/rig/gang_gegevens.py UIT.json LIJF.npz PROFIEL GANGPROFIEL"""
import importlib, json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H / "profielen")]
import gang_kern as K, slurf_sim as SS
ROMP = ["bekken", "lende_1", "lende_2", "borst_1", "borst_2", "borst_3", "nek_1", "nek_2", "kop"]


def maak(lijf, P, G):
    L = np.load(lijf); B = [str(b) for b in L["botten"]]; M = dict(zip(B, L["rust"].astype(float))); h = lambda b: M[b][:3, 3].tolist(); tail = {b: np.array(P.BOTTEN[b][2]) for b in P.BOTTEN if b in M}; J = dict(gMaat=[float(G.GANG[k]) for k in K.MAAT], gWer=[h(b) for b in ROMP] + [list(P.BOTTEN["kop"][2])], gAand=[0., .12, .34, .60, .86, 1., .30, .65, 1.])
    # wat de kern als plek van de voet ziet: het punt op de zool recht onder enkel of pols
    poten = [("achter", "L"), ("voor", "L"), ("achter", "R"), ("voor", "R")]; r = {k: [] for k in ("gHeup", "gKnie", "gEnkel", "gBal", "gTeen", "gHiel", "gTop", "gLa", "gLb", "gThuis", "gPool", "gKus")}; J["poten"] = []
    for w, k in poten:
        q = P.POTEN[w]; y = q["y"] * (1 if k == "R" else -1); a, b, c, d, e = (np.array(h(f"{q[n]}_{k}")) for n in ("boven", "onder", "voet", "tenen", "kussen")); l = (c - a) / np.linalg.norm(c - a); p = (b - a) - l * ((b - a) @ l); la, lb = np.linalg.norm(b - a), np.linalg.norm(c - b)
        r["gHeup"].append(a.tolist()); r["gKnie"].append(b.tolist()); r["gEnkel"].append(c.tolist()); r["gBal"].append(d.tolist()); r["gTeen"].append([q["teen_x"], y, 0.]); r["gHiel"].append([q["hiel_x"], y, 0.]); r["gTop"].append(h(f"{q['blad']}_{k}") if q["blad"] else a.tolist()); r["gLa"].append(la); r["gLb"].append(lb); r["gThuis"].append([c[0], y, 0.]); r["gPool"].append((p / np.linalg.norm(p)).tolist()); r["gKus"].append(e.tolist())
        J["poten"].append(dict(naam=f"{w}_{k}", botten=[f"{q['blad']}_{k}" if q["blad"] else None] + [f"{q[n]}_{k}" for n in ("boven", "onder", "voet", "tenen", "kussen")], half=[[n + "_" + k, (bo + ("" if bo in M else "_" + k)), on + "_" + k] for n, (bo, on) in P.HALF.items() if on + "_" + k in [f"{q[z]}_{k}" for z in ("boven", "onder", "voet")]]))
    J.update(r); Z = G.VEREN; V = list(Z); J["veren"] = V; pt = {f"staart_{i + 1:02d}": P.STAART["punten"][i + 1] for i in range(6)}
    J["gZP"] = [h(b) for b in V]; J["gZT"] = [list(pt[b]) if b in pt else (np.array(h(b)) + M[b][:3, 1] * np.linalg.norm(np.subtract(P.BOTTEN[b[:-1] + "R" if b[-1] in "LR" else b][2], P.BOTTEN[b[:-1] + "R" if b[-1] in "LR" else b][1]))).tolist() for b in V]
    J["gZO"] = [ROMP.index(Z[b][0]) if Z[b][0] in ROMP else 100 + V.index(Z[b][0]) for b in V]; J["gZF"] = [Z[b][1] * 2 * np.pi for b in V]; J["gZD"] = [Z[b][2] for b in V]; J["gZM"] = [Z[b][3] for b in V]; J["gZG"] = [Z[b][4] if len(Z[b]) > 4 else 0. for b in V]; J["gZK"] = [{"oor_1_L": 1, "oor_1_R": 2, "staart_01": 3}.get(b, 0) for b in V]
    J["romp"] = ROMP; J["rust"] = {b: dict(p=h(b), q=list(SS.quat(M[b][:3, :3])), M=M[b].tolist()) for b in B}; J["ouder"] = {}
    return J


if __name__ == "__main__":
    uit, lijf, p, g = sys.argv[1:]; J = maak(lijf, importlib.import_module(p), importlib.import_module(g)); Path(uit).write_text(json.dumps(J), encoding="utf8"); print("GANG gegevens", uit, "poot", [round(a + b, 3) for a, b in zip(J["gLa"], J["gLb"])])
