"""Meet uit rig en huid alles wat slurf_kern.py nodig heeft en schrijft het naar een json die Blender en Unreal allebei lezen.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/slurf_gegevens.py -- UIT.json PROFIEL
Rechtshandig, meters. Alles wat aan een bot hangt staat in de ruimte van dat bot, zodat het in elke houding klopt.
"""
import importlib, json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import gewicht as GW, proef as PF


def lijn(u, w): return np.interp(u, [q[0] for q in w], [q[1] for q in w]) if hasattr(w[0], "__len__") else w[0] + (w[1] - w[0]) * u


def rust(o): a = np.empty(len(o.data.vertices) * 3, np.float32); (o.data.shape_keys.reference_key.data if o.data.shape_keys else o.data.vertices).foreach_get("co", a); return a.reshape(-1, 3).astype(float)


def gewichten(o):
    W = {g.name: np.zeros(len(o.data.vertices)) for g in o.vertex_groups}; n = {g.index: g.name for g in o.vertex_groups}
    for v in o.data.vertices:
        for e in v.groups: W[n[e.group]][v.index] = e.weight
    return W


def main():
    uit, prof = sys.argv[sys.argv.index("--") + 1:]; P = importlib.import_module(prof); S, C = P.SLURFSPIER, P.BOTSING; r = PF.rig(); B = r.data.bones; H = bpy.data.objects["huid_licht1"]; V, W = rust(H), gewichten(H); namen = [f"{P.SLURF['naam']}_{i + 1:02d}" for i in range(P.SLURF["aantal"])]; N = len(namen); kop = B[P.SLURF["ouder"]].matrix_local
    X = np.array([B[n].head_local for n in namen] + [B[namen[-1]].tail_local]); L0 = np.linalg.norm(np.diff(X, axis=0), axis=1); qr = []; vorig = kop.to_quaternion()
    for n in namen: q = B[n].matrix_local.to_quaternion(); d = vorig.inverted() @ q; qr.append([d.x, d.y, d.z, d.w]); vorig = q
    # straal: afstand van de huid tot de hartlijn, per stuk apart gemeten in krulrichting (z) en dwars (x)
    rz, rx = [], []
    for i, n in enumerate(namen):
        eigen = sum(W[q] for q in namen[max(i - 1, 0):i + 2] if q in W) > .55; M = np.array(B[n].matrix_local); p = (V[eigen] - M[:3, 3]) @ M[:3, :3]; m = (p[:, 1] > -.2 * L0[i]) & (p[:, 1] < 1.2 * L0[i])
        if m.sum() < 20: rz.append(np.nan); rx.append(np.nan); continue
        rz.append((np.percentile(p[m, 2], 97) - np.percentile(p[m, 2], 3)) / 2); rx.append((np.percentile(p[m, 0], 97) - np.percentile(p[m, 0], 3)) / 2)
    vul = lambda a: np.interp(np.arange(N), np.flatnonzero(np.isfinite(a)), np.array(a)[np.isfinite(a)]); rz, rx = vul(np.array(rz)), vul(np.array(rx)); st = (rx + rz) / 2; R = np.r_[st[0], (st[1:] + st[:-1]) / 2, st[-1]]
    # onzichtbaar laatste stuk: van de palm tot het punt tussen vinger en duim, waar gegrepen wordt
    g = P.GRIJPPUNT; e = np.array(g["greep"]); X = np.r_[X, [e]]; L0 = np.r_[L0, np.linalg.norm(X[-1] - X[-2])]; q1 = B[namen[-1]].matrix_local.to_quaternion(); y = q1 @ Vector((0, 1, 0)); d = y.rotation_difference(Vector(X[-1] - X[-2])); d = q1.inverted() @ (d @ q1); qr.append([d.x, d.y, d.z, d.w]); R = np.r_[R, g["greep_straal"]]; rx, rz, N = np.r_[rx, .09], np.r_[rz, .09], N + 1
    u = (np.arange(N) + .5) / N; un = np.arange(N + 1) / N; gk = 1.6 - 1.2 * u; gk = gk / gk.sum(); gp = u ** 3; gp = gp / gp.sum(); d = lambda q: np.asarray(q).round(5).tolist()
    # strakste rol als spiraal: vanaf de punt, elke volgende winding ligt om de vorige heen
    rb, ho = np.zeros(N), 0.
    for i in range(N - 2, -1, -1): ra = 1.35 * rz[i] + ho / (2 * np.pi) * 2.0 * rz[i]; rb[i] = min(L0[i] / ra, S["buig_max"] * L0[i] / rz[i]); ho += rb[i]
    rx0 = np.array([0.] + [2 * np.arctan2(q[0], q[3]) for q in qr[1:]]); rx0 = (rx0 + np.pi) % (2 * np.pi) - np.pi; rb = rb + rx0          # de rustbocht telt al mee
    J = dict(N=N, RB=d(rb), RX=d(rx0), botten=namen, kop=P.SLURF["ouder"], P0=d(np.array(kop.inverted() @ B[namen[0]].head_local)), L0=d(L0), QR=d(qr), R=d(R), rx=d(rx), rz=d(rz), GK=d(gk), GP=d(gp), TAU=d(lijn(u, S["reactie"])), STIJF=d(lijn(u, S["stijf"])), DEMP=d(lijn(un, S["demping"])), LOS=d(lijn(un, S["los"])), DW=d(np.r_[lijn(u, S["aandeel"])[:-1], 0.]), MAXB=d(np.maximum(np.r_[S["buig_max"] * L0[:-1] / rz[:-1], .02], np.abs(rx0) + .03)), rek=S["rek"], caps=[])
    def cap(bot, a, b, ra, vanaf): M = np.linalg.inv(np.array(B[bot].matrix_local)); p = lambda q: d(M[:3, :3] @ np.array(q) + M[:3, 3]); J["caps"].append(dict(bot=bot, a=p(a), b=p(b), r=round(float(ra), 4), vanaf=int(vanaf), rust=[d(a), d(b)]))
    def vrij(a, b, ra, mn=0):          # vanaf welke knoop is er in rust ruimte tussen slurf en capsule
        a, b = np.array(a), np.array(b); k = b - a; t = np.clip(((X - a) @ k) / max(k @ k, 1e-9), 0, 1)[:, None]; af = np.linalg.norm(X - a - t * k, axis=1) - R - ra; raak = np.flatnonzero(af < 0); return max(mn, (raak.max() + 1) if len(raak) else 0), af.min()
    for n in C["tand"]:
        o = bpy.data.objects[n]; T = rust(o); F = [p.vertices[:] for p in o.data.polygons]; E = np.unique(np.sort(np.array([e.vertices[:] for e in o.data.edges]), 1), axis=0); D = np.full(len(T), 99.); D[np.argmax(T[:, 0])] = 0; l = np.linalg.norm(T[E[:, 0]] - T[E[:, 1]], axis=1)
        for _ in range(3000):
            o_ = D.copy(); np.minimum.at(D, E[:, 0], D[E[:, 1]] + l); np.minimum.at(D, E[:, 1], D[E[:, 0]] + l)
            if (o_ == D).all(): break
        g = np.quantile(D, np.linspace(.0, 1, C["tandstukken"] + 1)); g = np.linspace(D.min(), D.max(), C["tandstukken"] + 1); mid, ra = [], []
        for x in g: m = np.abs(D - x) < .05; q = T[m]; c = (q.min(0) + q.max(0)) / 2; mid.append(c); ra.append(np.percentile(np.linalg.norm(q - c, axis=1), 70))
        for a, b, r1, r2 in zip(mid, mid[1:], ra, ra[1:]): v, mn = vrij(a, b, max(r1, r2)); cap(P.SLURF["ouder"], a, b, (r1 + r2) / 2, v); print("TAND", n, np.round(a, 2), np.round(b, 2), "straal", round((r1 + r2) / 2, 3), "vanaf", v, "kleinste ruimte", round(mn, 3))
    for w in C["poot"]:
        for k in "LR": n = f"{w}_{k}"; h, t = np.array(B[n].head_local), np.array(B[n].tail_local); q = V[W[n] > .6]; e = (t - h) / np.linalg.norm(t - h); p = q - h; ra = np.percentile(np.linalg.norm(p - np.outer(p @ e, e), axis=1), 60); v, mn = vrij(h, t, ra); cap(n, h, t, ra, v); print("POOT", n, "straal", round(ra, 3), "vanaf", v, "ruimte", round(mn, 3))
    for n, a, b, ra in C["vrij"]:
        if a is None: q = V[W[n] > .6]; c = (q.min(0) + q.max(0)) / 2; e = (q.max(0) - q.min(0)) / 2; ra = min(e) * .95; a, b = c - [e[0] - ra, 0, 0], c + [e[0] - ra, 0, 0]
        v, mn = vrij(a, b, ra); cap(n, a, b, ra, v); print("LIJF", n, np.round(a, 2), np.round(b, 2), round(ra, 3), "vanaf", v, "ruimte", round(mn, 3))
    # vingers: rust ten opzichte van het laatste stuk
    M = np.linalg.inv(np.array(B[namen[-1]].matrix_local)); J["vingers"] = {b.name: dict(ouder=b.parent.name, M=(np.linalg.inv(np.array(b.parent.matrix_local)) @ np.array(b.matrix_local)).round(6).tolist()) for b in B if b.name.startswith(tuple(P.GRIJPPUNT["vingers"])) and not b.name.startswith(("st_", "hlp_"))}; J["rustknopen"] = d(X)
    J.update(vingerbotten=list(J["vingers"]), FM=[], FR0=[], FL=[], FD=[], FG=[], FZ=[], FS=[], FA=[])
    for n, q in J["vingers"].items():          # contactcapsules uit het profiel: (lengte, straal, hart naar binnen), afgelezen uit de doorsnede van de huid
        k, i = n.rsplit("_", 1); G = P.GRIJPPUNT["vingers"][k]; M = np.array(q["M"]); e = Matrix(M.tolist()).to_quaternion(); vk = -1. if k == list(P.GRIJPPUNT["vingers"])[0] else 1.; l, r, z = G["capsules"][int(i) - 1]
        J["FM"].append(d(M[:3, 3])); J["FR0"].append(d([e.x, e.y, e.z, e.w])); J["FL"].append(l); J["FD"].append(r); J["FG"].append(G.get("voet", (0, 0, 0))[int(i) - 1]); J["FZ"].append(z * vk); J["FS"].append(vk); J["FA"].append(G["aandeel"][int(i) - 1])
    print("VINGER", {k: J[k] for k in ("FL", "FD", "FZ", "FS", "FA")}); print("STRAAL cm", (R * 100).round(1), "\nBUIG max graden", np.degrees(J["MAXB"]).round(0), "som", round(float(np.degrees(sum(J["MAXB"])))))
    Path(uit).write_text(json.dumps(J, indent=0), encoding="utf8")


if __name__ == "__main__": main()
