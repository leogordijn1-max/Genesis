"""Simuleert loopproeven (lijf en slurf samen) en meet ze: python tools/rig/gang_reeks.py GANG.json SLURF.json UITMAP PROEFMODULE GANGPROFIEL [01 02 ...] [fps=60] [slurf=0]
Zes processen tegelijk. Per proef een npz op 60 beelden per seconde: T (4x4 per bot), K (gewicht per correctievorm), S (spieren), en per voet de plek, stand, belasting en hoeken."""
import importlib, json, math, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H / "profielen")]
import gang_sim as GS, gang_regie as GR, slurf_sim as SS, terrein as TR
SLURF = dict(krul=6., tonus=.55, traag=.6, zwaar=1., wrijving=.6)          # rustig hangend, de rest komt van het lopen


def x_hoek(A, B, A0, B0): R = (np.linalg.inv(np.linalg.inv(A0) @ B0) @ np.linalg.inv(A) @ B)[:3, :3]; R = R / np.linalg.norm(R, axis=0); return math.degrees(math.atan2(R[2, 1], R[2, 2]))


def een(a):
    gang, slurf, uit, mod, prof, n, o = a; PM, G = importlib.import_module(mod), importlib.import_module(prof); P = importlib.import_module(getattr(G, "LIJF", prof.replace("_gang", ""))); p = PM.P[n]; fps = int(o.get("fps", 60)); dt = 1 / fps; keer = max(fps // 60, 1); w = TR.Wereld(); g = GS.Gang(gang, w); sl = SS.Slurf(slurf) if o.get("slurf", "1") == "1" else None; k = GR.Koers(G, *p["start"]); tl = GR.Tijdlijn(p); t0 = -p.get("aanloop", 0.) - 1.
    if p.get("aanloop"): k.x += 0.          # het begin ligt vast; de aanloop loopt ervoor
    B = list(g.R0); C = [(c, bot, as_, hoek, z) for c, (bot, as_, hoek, *_) in P.CORRECTIES.items() for z in "LR"]; ou = {b: q[0] for b, q in P.BOTTEN.items()}; u = {q: [] for q in ("T", "K", "S", "VP", "VN", "VY", "los", "last", "hk", "koers", "rek", "rol", "P", "dp", "druk", "lijf", "hoogte")}; F0 = int(round(t0 * fps)); tijd = time.time(); r2 = {}
    if t0 < -1.:          # terugrekenen waar het dier moet beginnen om op t=0 bij `start` te zijn
        q = GR.Koers(G, *p["start"]); z = GR.Tijdlijn(p)
        for f in range(F0, 0): t = f * dt; q.stap(dt, **({} if t < t0 + 1 else z.wens(t, q)))
        k.x += p["start"][0] - q.x; k.y += p["start"][1] - q.y
    for f in range(F0, int(round(p["duur"] * fps)) + 1):
        t = f * dt; e = .4; h = (w.grond(k.x - e * math.cos(k.koers), k.y - e * math.sin(k.koers)) - w.grond(k.x + e * math.cos(k.koers), k.y + e * math.sin(k.koers))) / (2 * e); k.stap(dt, **({} if t < t0 + 1 else tl.wens(t, k)), helling=h); g.stap(dt, k.x, k.y, w.grond(k.x, k.y), **k.invoer(), **p.get("extra", {})); M = g.matrices()
        if sl:
            q = sl.g["P"][-1]; vx, vy = -k.v * math.cos(k.koers) * .25, -k.v * math.sin(k.koers) * .25; hz = max(w.hoogte(q.x, q.y), w.hoogte(q.x + vx, q.y + vy)) if f > F0 else w.hoogte(k.x - 2.5 * math.cos(k.koers), k.y - 2.5 * math.sin(k.koers)); gz = gz + (hz - gz) * (1 - math.exp(-dt / .10)) if f > F0 else hz; sl.stap(dt, lambda b: M[b], {**SLURF, **p.get("slurf", {}), "gr_p": (0, 0, gz)}); M.update(sl.matrices())
        if f < 0 or f % keer: continue
        c = [min(max(x_hoek(M[f"{ou_}_{z}"] if f"{ou_}_{z}" in M else M[ou_], M[f"{bot}_{z}"], g.R0[f"{ou_}_{z}"] if f"{ou_}_{z}" in M else g.R0[ou_], g.R0[f"{bot}_{z}"]) / hoek, 0), 1.25) for _, bot, as_, hoek, z in C for ou_ in [ou[bot + "_R"].removesuffix("_R")]]
        u["T"].append([M[b] for b in B]); u["K"].append(c); u["S"].append(list(g.g["gAct"])); u["VP"].append([tuple(q) for q in g.g["gVP"]]); u["VN"].append([tuple(q) for q in g.g["gVN"]]); u["VY"].append(list(g.g["gVY"])); u["los"].append(list(g.g["gLos"])); u["last"].append(list(g.g["gLast"])); u["hk"].append(list(g.g["gHk"])); u["koers"].append([k.x, k.y, k.koers, k.v, k.zij, k.draai]); u["rek"].append(list(g.g["gRek"])); u["rol"].append(list(g.g["gRol"])); u["dp"].append([tuple(q) for q in g.g["gDP"]]); u["druk"].append(list(g.g["gDruk"])); u["lijf"].append([*g.los["gLijf"], g.los["gZak"], g.los["gFase"]]); u["hoogte"].append([w.hoogte(q.x, q.y) for q in g.g["gVP"]])
        if sl: u["P"].append([tuple(q) for q in sl.g["P"]])
    u = {q: np.array(v, np.float32 if q != "T" else np.float64) for q, v in u.items() if v}; np.savez_compressed(Path(uit) / f"{n}.npz", botten=B, sleutels=[f"cor_{c}_{z}" for c, _, _, _, z in C], rust=np.array([g.R0[b] for b in B]), **u); return n, meet(u, B, round((time.time() - tijd) / (int(p["duur"] * fps) - F0) * 1e3, 2))


def meet(u, B, ms):
    L = u["los"] > 0; n = len(L); VP = u["VP"]; ix = {b: i for i, b in enumerate(B)}; r = dict(ms=ms)
    st = ~L[1:] & ~L[:-1]; d = np.linalg.norm(np.diff(VP, axis=0), axis=2); r["schuif_mm"] = round(float((d * st).max() * 1e3), 3); r["los_max"] = int(L.sum(1).max()); r["rek_max"] = round(float((u["rek"] * ~L).max()), 3); r["zak_max_cm"] = round(float(u["lijf"][:, 3].max() * 100), 1)
    # tussenstand in de zwaai mag niet door de grond
    r["zwaai_onder_mm"] = round(float(np.where(L, u["hoogte"] - VP[:, :, 2], -9).max() * 1e3), 1) if L.any() else 0.
    P = u["T"][:, :, :3, 3]; v = np.diff(P, axis=0) * 60; a = np.diff(v, axis=0) * 60; q = np.linalg.norm(a, axis=2); lijf = [ix[b] for b in ("bekken", "borst_1", "borst_3", "kop")]; r["acc_lijf"] = round(float(q[:, lijf].max()), 2); poot = [ix[b] for b in B if b.startswith(("onder", "midden", "boven", "schouderblad"))]; r["acc_poot"] = round(float(q[:, poot].max()), 1); r["acc_waar"] = [B[poot[int(q[:, poot].max(0).argmax())]], round(float(q[:, poot].max(1).argmax() / 60), 2)]
    hk = np.degrees(u["hk"]); r["hoek"] = {k: [round(float(hk[:, i].min())), round(float(hk[:, i].max()))] for k, i in (("knie", (0, 8)), ("elleboog", (4, 12)), ("sprong", (1, 9)), ("pols", (5, 13)), ("heup", (2, 10)), ("schouder", (6, 14)))}
    s = []          # passen
    for i in range(4):
        td = np.flatnonzero(L[:-1, i] & ~L[1:, i]) + 1
        for a_, b_ in zip(td, td[1:]): s.append((i, float(np.linalg.norm((VP[b_] - VP[a_])[i, :2])), (b_ - a_) / 60, 1 - float(L[a_:b_, i].mean())))
    if s: q = np.array(s); r["pas"] = dict(n=len(s), lengte=[round(float(q[:, 1].mean()), 2), round(float(q[:, 1].std()), 3)], tijd=[round(float(q[:, 2].mean()), 2), round(float(q[:, 2].std()), 3)], duty=round(float(q[:, 3].mean()), 2))
    b = 9.
    for i, j, e, f in ((0, 1, "tenen_a_L", "kussen_v_L"), (2, 3, "tenen_a_R", "kussen_v_R")):          # punt van de achtervoet tegen de hiel van de voorvoet, als bollen van 12 en 21 cm
        A, C = u["T"][:, ix[e]], u["T"][:, ix[f]]; ta = A[:, :3, 3] + A[:, :3, 1] / np.linalg.norm(A[:, :3, 1], axis=1)[:, None] * .14; b = min(b, float(np.linalg.norm(ta - C[:, :3, 3], axis=1).min()) - .33)
    r["voet_voet_cm"] = round(b * 100, 1)
    if "P" in u: r["slurf_m_s"] = round(float(np.linalg.norm(np.diff(u["P"], axis=0), axis=2).max() * 60), 2)
    return r


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if "=" not in x]; o = dict(x.split("=") for x in sys.argv[1:] if "=" in x); gang, slurf, uit, mod, prof, *kies = a; Path(uit).mkdir(parents=True, exist_ok=True); PM = importlib.import_module(mod); t = time.time()
    with Pool(8) as pool: R = dict(pool.imap_unordered(een, [(gang, slurf, uit, mod, prof, n, o) for n in PM.P if not kies or any(n.startswith(k) for k in kies)], chunksize=1))
    [print(n, json.dumps(R[n])) for n in sorted(R)]; (Path(uit) / "meting.json").write_text(json.dumps(R, indent=1), encoding="utf8"); print(round(time.time() - t, 1), "s")
