"""Simuleert slurfproeven met de rekenkern en meet ze: python tools/rig/slurf_reeks.py GEGEVENS.json LIJF.npz UITMAP PROEFMODULE [01 02 ...] [om=1] [ronden=6]
Zes processen tegelijk. Per proef een npz met de slurfstand, de dingen en de stuurwaarden per beeld (60 per seconde)."""
import importlib, json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import slurf_sim as SS, slurf_regie as RG


def een(a):
    geg, lijf, uit, mod, n, extra = a; PM = importlib.import_module(mod); L = np.load(lijf); B = [str(b) for b in L["botten"]]; M = L["M_" + n].astype(float); p = PM.P[n]; S = SS.Slurf(geg); N = S.N; R = S.vast["R"]; G = RG.Regie(p, {k: (tuple(v) if hasattr(v, "x") else v) for k, v in SS.STANDAARD.items()}, N); ix = {b: i for i, b in enumerate(B)}; J = S.J; u = dict(P=[], T=[], doel=[], hoek=[], raak=[], DR=[], ding=[], QS=[], SCH=[]); dt = 1 / 60; t0 = time.time(); eind = len(M)
    for f in range(-60, eind):          # een seconde inzwaaien op de beginstand
        m = M[max(f, 0)]; t = max(f, 0) * dt; w, obs, ding = G.voor(t); S.stap(dt, lambda b: m[ix[b]], {**w, **extra}, obs, ding); q = [tuple(x) for x in S.g["P"]]
        if f < 0: continue
        G.na(t, dt, q, [tuple(x) for x in S.g["QS"]], R, S.v["RAAK"]); T = S.matrices(); u["P"].append(q); u["T"].append([T[b] for b in J["botten"] + J["vingerbotten"]]); u["doel"].append([*w.get("doel", (0, 0, 0)), w.get("doel_kracht", 0.)]); u["hoek"].append(list(S.v["HOEK"])); u["raak"].append(list(S.v["RAAK"])); u["DR"].append(list(S.g["DR"])); u["ding"].append([[*d["a"], *d["b"]] for d in G.d.values()]); u["QS"].append([tuple(x) for x in S.g["QS"]]); u["SCH"].append([tuple(x) for x in S.g["SCH"]])
    s = time.time() - t0; u = {k: np.array(v, np.float32) for k, v in u.items()}; np.savez_compressed(Path(uit) / f"{n}.npz", **u); P = u["P"].astype(float); v = np.diff(P, axis=0) / dt; j = np.diff(v, axis=0); gr = P[..., 2] - np.array(R); d = u["doel"]; vol = d[:, 3] > .98; lg = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1) / sum(J["L0"])
    diep = dict(vloer=0., tand=0., poot=0., lijf=0., ding=0., helling=0.)
    for f in range(0, eind, 2):
        for c in J["caps"]:
            A = M[f][ix[c["bot"]]]; a, b = (A[:3, :3] @ np.array(c[k]) + A[:3, 3] for k in "ab"); k = b - a; w = P[f][c["vanaf"]:] - a; af = np.linalg.norm(w - np.clip(w @ k / max(k @ k, 1e-9), 0, 1)[:, None] * k, axis=1) - np.array(R)[c["vanaf"]:] - c["r"]; s_ = "poot" if "poot" in c["bot"] or "arm" in c["bot"] or "_" in c["bot"] and c["bot"][-1] in "LR" else ("tand" if c["bot"] == J["kop"] else "lijf"); diep[s_] = max(diep[s_], -af.min())
    diep["vloer"] = float(max(0, -gr[:, 1:-1].min()))
    if "helling" in p: hp, hn = map(np.array, p["helling"]); diep["helling"] = float(max(0, -((P - hp) @ hn - np.array(R))[:, 1:-1].min()))
    e = np.linalg.norm(P[:, -1] - d[:, :3], axis=1); m = dict(doelfout_mm=[round(1e3 * float(x), 1) for x in np.quantile(e[vol], [.1, .5, .95])] if vol.any() else None, diep_mm={k: round(1e3 * float(x), 1) for k, x in diep.items() if x > 5e-4}, snelheid_max=round(float(np.linalg.norm(v, axis=2).max()), 2), schok_max=round(float(np.linalg.norm(j[2:], axis=2).max()), 3), schok_p99=round(float(np.quantile(np.linalg.norm(j[2:], axis=2).max(1), .99)), 3), lengte=[round(float(lg.min()), 3), round(float(lg.max()), 3)], log=G.log, ms=round(1e3 * s / eind, 1)); return n, m


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if "=" not in x]; extra = {k: (float(v) if "." in v else int(v)) for k, v in (x.split("=") for x in sys.argv[1:] if "=" in x)}; geg, lijf, uit, mod, *kies = a; Path(uit).mkdir(parents=True, exist_ok=True); PM = importlib.import_module(mod); t = time.time()
    with Pool(6) as pool:
        R = dict(pool.map(een, [(geg, lijf, uit, mod, n, extra) for n in PM.P if not kies or n[:2] in kies], chunksize=1))
    [print(n, json.dumps(m)) for n, m in R.items()]; (Path(uit) / "meting.json").write_text(json.dumps(R, indent=1), encoding="utf8"); print(round(time.time() - t, 1), "s")
