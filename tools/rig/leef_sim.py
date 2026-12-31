"""Laat een dier zelfstandig leven zonder beeld, met lijf, slurf en gedrag volledig doorgerekend, en zoekt naar fouten.

python tools/rig/leef_sim.py GANG.json SLURF.json [zaden=0-7] [duur=120] [begin=gedrag] [uit=MAP]
Meet per zaad: poten door elkaar, voeten onder de grond, rek van de poten, slurf in de grond of in een voorwerp, snelheid van de slurfpunt, gepakt, verloren, afstand tot de bek, sprongen in lijf en kop, en per fout het tijdstip, de plek en het gedrag.
uit=MAP bewaart per zaad een npz (T, P, K, S, krom) die leef_huid.py en gang_huid.py lezen.
"""
import collections, importlib, json, math, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H / "profielen")]
import gang_sim as GS, gang_regie as GR, slurf_sim as SS, leefwereld as W, route, leefdier, individu


class Wereldproef:
    """Een dier in de leefwereld, stap voor stap."""
    def __init__(s, gang, slurf, zaad, prof="mammoet_leeft", geest="mammoet_geest", start=None, los=True):
        s.G = importlib.import_module(prof); s.kaart = route.Kaart(W); s.w = s.kaart.w; e = individu.maak(zaad); s.g = GS.Gang(gang, s.w); s.sl = SS.Slurf(slurf); x, y, k = start or (0., 0., 0.); s.k = GR.Koers(s.G, x, y, k); s.d = leefdier.Leefdier(s.G, importlib.import_module(geest), W, s.kaart, s.sl.N, zaad, e, L=s.sl.vast["L0"][-2]); s.t = 0.; s.hel = 0.; s.gz = s.w.hoogte(x - 2.5 * math.cos(k), y - 2.5 * math.sin(k)); s.u = None
    def kaak(s, M, h):
        """Kaak open in de proef, net als in het spel: draait om zijn eigen plek in de ruimte van het lichaam."""
        q = np.array(tuple(s.g.g["gRQ"][8])); R = SS.mat(q); y = h[1]; D = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]); M["kaak"] = M["kaak"].copy(); M["kaak"][:3, :3] = R @ D @ R.T @ M["kaak"][:3, :3]
    def stap(s, dt=1 / 60):
        k, w = s.k, s.w; s.t += dt; pr = []; b = W.bewegend(s.t); q = W.geluid(s.t); b[3] and pr.append(("beweging", *b[:2])); q and pr.append(("geluid", *q)); u = s.u = s.d.voor(dt, k.x, k.y, w.grond(k.x, k.y), k.koers, k.v, pr, max(s.hel, 0.) * 3); c, n = math.cos(k.koers), math.sin(k.koers); h = (w.grond(k.x - .4 * c, k.y - .4 * n) - w.grond(k.x + .4 * c, k.y + .4 * n)) / .8; s.hel += (h - s.hel) * min(dt / .25, 1.); k.stap(dt, **u["wens"], helling=s.hel); s.duw = 0.
        for d in (-.9, 1.): dx, dy = W.vrij(k.x + d * math.cos(k.koers), k.y + d * math.sin(k.koers), .80); s.duw = max(s.duw, math.hypot(dx, dy)); k.x += dx * min(6 * dt, 1.); k.y += dy * min(6 * dt, 1.)
        s.g.stap(dt, k.x, k.y, w.grond(k.x, k.y), **k.invoer(), **u["gang"]); M = s.M = s.g.matrices(); s.kaak(M, u["hoek"]["kaak"]); p = s.sl.g["P"][-1] if s.t > dt * 1.5 else None; hz = w.hoogte(p.x, p.y) if p else s.gz; s.gz += (hz - s.gz) * (1 - math.exp(-dt / .10)); s.sl.stap(dt, lambda b: M[b], {**u["slurf"], "gr_p": (0, 0, s.gz)}, u["obstakels"], u["grijp"]); M.update(s.sl.matrices()); s.d.na(dt, [tuple(q) for q in s.sl.g["P"]], [tuple(q) for q in s.sl.g["QS"]], s.sl.v["RAAK"], (tuple(s.g.g["gRP"][8]), tuple(s.g.g["gRQ"][8]))); return M


def af(a, b, c, d):
    """Kleinste afstand tussen twee lijnstukken."""
    a, b, c, d = map(np.asarray, (a, b, c, d)); u, v, w = b - a, d - c, a - c; A, B, C, D, E = u @ u, u @ v, v @ v, u @ w, v @ w; n = A * C - B * B; t = np.clip((B * E - C * D) / n, 0, 1) if n > 1e-9 else 0.; r = np.clip((B * t + E) / max(C, 1e-9), 0, 1); t = np.clip((B * r - D) / max(A, 1e-9), 0, 1); return float(np.linalg.norm(w + u * t - v * r))


POOT = {("achter", "boven"): .24, ("achter", "onder"): .20, ("voor", "boven"): .20, ("voor", "onder"): .17}          # straal van de huid, iets krap, m


def tanden(W_, M, V_):
    """Kleinste ruimte (m) tussen de slagtanden en het harde spul (rotsen en palen, geen struiken). Min = erin. V_: punten (n, 4) in de ruimte van het kopbot, met straal."""
    K = M["kop"]; Q = V_[:, :3] @ K[:3, :3].T + K[:3, 3]; d = 9.
    for bx, by, r, h in W.ROTSEN + W.PALEN:
        if math.hypot(Q[0, 0] - bx, Q[0, 1] - by) > r + 5: continue
        z0 = W_.w.grond(bx, by); a = np.clip((Q[:, 2] - z0) / h, 0, 1.2); vorm = np.where(a < 1, 1. if r < .4 else np.sqrt(np.maximum(1 - a ** 3.2, 0)) * (1 - .18 * a), -9.); d = min(d, float((np.hypot(Q[:, 0] - bx, Q[:, 1] - by) - r * vorm - V_[:, 3]).min()))
    return d


def een(a):
    gang, slurf, zaad, o = a; W_ = Wereldproef(gang, slurf, zaad, start=tuple(map(float, o["start"].split(","))) if "start" in o else None); g, d = W_.g, W_.d; dt = 1 / 60; F = []; laatst = {}; t0 = time.time(); m = collections.defaultdict(float); m["poot_cm"] = m["slurf_grond_mm"] = 99.; vorig = None; T = []; R = W_.sl.vast["R"]; TAND = np.array([[*(np.array(c["a"]) * (1 - u) + np.array(c["b"]) * u), c["r"]] for c in W_.sl.J["caps"] if c["bot"] == "kop" for u in (0., .33, .67, 1.)]); m["tand_cm"] = 99.; W_.d.brein.nood.update({q: float(v) for q, v in (r.split(":") for r in o.get("nood", "").split(",") if r)}); rec = collections.defaultdict(list)
    def fout(wat, hoeveel):
        if W_.t - laatst.get(wat, -9) > 3: F.append(dict(t=round(W_.t, 2), wat=wat, hoeveel=round(float(hoeveel), 3), x=round(W_.k.x, 1), y=round(W_.k.y, 1), gedrag=d.brein.stapnaam, zaad=zaad))
        laatst[wat] = W_.t
    for f in range(int(float(o.get("duur", 120)) * 60)):
        M = W_.stap(dt); P = np.array([tuple(q) for q in W_.sl.g["P"]]); B = np.array([tuple(q) for q in g.g["gRP"]])
        if f > 60:
            los = g.g["gLos"]; r = max(q for q, l in zip(g.g["gRek"], los) if not l); m["rek"] = max(m["rek"], r); r > 1.06 and fout("poot te kort", r); G_ = np.array([tuple(q) for q in g.g["gPP"]]).reshape(4, 6, 3)
            if f % 4 == 0:
                e = tanden(W_, M, TAND); m["tand_cm"] = min(m["tand_cm"], e * 100); e < -.02 and fout("slagtand in voorwerp", e)
                for i, j, w in ((0, 2, "achter"), (1, 3, "voor")):
                    e = min(af(G_[i, 2], G_[i, 3], G_[j, 2], G_[j, 3]) - 2 * POOT[w, "onder"], af(G_[i, 3], G_[i, 5], G_[j, 3], G_[j, 5]) - 2 * POOT[w, "onder"] - .04); m["poot_cm"] = min(m["poot_cm"], e * 100); e < -.03 and fout("poten raken", e)
                for i, q in enumerate(g.g["gVP"]): z = W_.w.hoogte(q.x, q.y) - q.z; m["voet_onder_mm"] = max(m["voet_onder_mm"], z * 1e3); z > .03 and fout("voet onder grond", z)
                z = min(p[2] - r_ - W_.w.hoogte(p[0], p[1]) for p, r_ in zip(P[6:-1], R[6:-1])); m["slurf_grond_mm"] = min(m["slurf_grond_mm"], z * 1e3); z < -.035 and fout("slurf in grond", z)
            v = np.linalg.norm(P[-1] - vorig[0][-1]) / dt; m["slurf_ms"] = max(m["slurf_ms"], v); v > 3.4 and fout("slurf zwiept", v); s = np.linalg.norm(B[[0, 5, 8]] - vorig[1][[0, 5, 8]], axis=1); a_ = np.linalg.norm((B - vorig[1]) - vorig[2], axis=1)[[0, 5, 8]].max() / dt / dt; m["acc_lijf"] = max(m["acc_lijf"], a_); a_ > 14 and fout("schok in lijf", a_); m["duw_m"] = max(m["duw_m"], W_.duw)
        vorig = (P, B, B - vorig[1] if vorig else B * 0)
        if "uit" in o: rec["T"].append([M[b] for b in g.R0]); rec["P"].append(P); rec["S"].append(list(g.g["gAct"])); rec["krom"].append(list(W_.u["krom"].values())); rec["koers"].append((W_.k.x, W_.k.y, W_.k.koers, W_.k.v)); rec["ding"].append([(*a__, *b__, z_) for _, a__, b__, z_ in d.dingen()])
    if "uit" in o: Path(o["uit"]).mkdir(parents=True, exist_ok=True); np.savez_compressed(Path(o["uit"]) / f"zaad_{zaad}.npz", botten=list(g.R0), rust=np.array([g.R0[b] for b in g.R0]), kromnaam=list(W_.u["krom"]), log=json.dumps(d.brein.log), **{q: np.array(v, np.float32) for q, v in rec.items()})
    return zaad, dict({q: round(float(v), 2) for q, v in m.items()}, gepakt=d.gepakt, verloren=d.verlies, bek=[q[2] for q in d.log if q[1] == "mond"], greep=[q[2] for q in d.log if q[1] == "greep"], vast=d.brein.vast, ms=round((time.time() - t0) / f * 1e3, 1)), F, d.brein.log, d.log


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if "=" not in x]; o = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); z = o.pop("zaden", "0-7").split("-"); Z = range(int(z[0]), int(z[-1]) + 1); t = time.time(); alles = []
    with Pool(min(8, len(Z))) as p:
        for zaad, m, F, L, G in p.imap(een, [(a[0], a[1], q, o) for q in Z]): print(zaad, json.dumps(m)); alles.append(dict(zaad=zaad, meting=m, fouten=F, log=L)); [print("   FOUT", json.dumps(q, ensure_ascii=False)) for q in F[:12]]; "toon" in o and print("  ", [(q["t"], q["wat"]) for q in L], G)
    "json" in o and Path(o["json"]).write_text(json.dumps(alles, ensure_ascii=False), encoding="utf8"); print(round(time.time() - t), "s, fouten", sum(len(q["fouten"]) for q in alles))
