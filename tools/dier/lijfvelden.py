"""Rimpelveld voor het hele dier. De goedgekeurde plooien van kop en slurf (v008-C) blijven vast staan; voorhoofd, wang, slagtandrand en het lijf worden opgelost.

blender -b --factory-startup --python-exit-code 1 -P tools/dier/lijfvelden.py -- cache/basis.npz cache/velden.npz cache/3b/gebieden.npz cache/3b/lijf.npz

Voor een ander dier vervang je REGELS: per lichaamsdeel de plooirichting, breedte (mm), diepte (deel van de breedte) en hoeveel plooien elkaar kruisen.
"""
import subprocess, sys, tempfile, time
from pathlib import Path
import bpy, numpy as np
from mathutils import noise, Vector, kdtree
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "huidstudie"))
from velden import s01, een, ribben, normaal, gem, glad, as_slurf

# gewicht, breedte mm, diepte/breedte, kruising 0..1
REGELS = dict(nek=(1.3, 36, .120, .30), schouder=(1., 40, .070, .55), rug=(1.2, 27, .040, .85), flank=(1., 44, .070, .50), buik=(1.3, 31, .085, .35), oksel=(3., 27, .150, .15), heup=(1., 38, .068, .55), poot=(1.6, 27, .085, .80), gewricht=(3.5, 23, .150, .20), voet=(3., 17, .095, .75), staart=(4., 15, .110, .20))


def golf(V, N, d, lam, i, j, zaad, n, vast, z0, w0, leeg):
    """Fasen gelijktrekken als in fase 3A, maar punten in 'vast' veranderen niet. 'leeg' wordt vanaf de rand gevuld, zodat plooien doorlopen in plaats van opnieuw te beginnen."""
    w = een(np.cross(N, d)); w[vast] = w0[vast]; rng = np.random.default_rng(zaad); D = V[j] - V[i]; tek = np.sign((w[i] * w[j]).sum(1)); tek[tek == 0] = 1; k = 2 * np.pi / lam
    f = .5 * ((D * w[i]).sum(1) * k[i] + tek * (D * w[j]).sum(1) * k[j]); R = np.exp(1j * f).astype(np.complex64); z = np.exp(2j * np.pi * rng.random(len(V))).astype(np.complex64); z[leeg] = 0; z[vast] = z0[vast]; om = tek < 0; g = np.exp(-(np.linalg.norm(D, axis=1) / (.6 * np.minimum(lam[i], lam[j]))) ** 2).astype(np.float32) + .02
    for _ in range(n):
        a = z[i] * R; a[om] = a[om].conj(); b = z[j].copy(); b[om] = b[om].conj(); b *= R.conj(); a *= g; b *= g
        q = np.bincount(j, a.real, len(V)) + np.bincount(i, b.real, len(V)) + 1j * (np.bincount(j, a.imag, len(V)) + np.bincount(i, b.imag, len(V))); q += .15 * z; m = np.abs(q); z = np.where(m > 1e-6, q / np.maximum(m, 1e-9), 0).astype(np.complex64); z[vast] = z0[vast]
    return z, w.astype(np.float32)


def ruis(P, mm, zaad, rek=(1, 1, 1)):
    f = 1000 / mm; v = Vector((zaad * 17.3, zaad * 5.1, zaad * 9.7)); return np.array([noise.noise(Vector(p) * f + v) for p in (P * rek).tolist()], np.float32) * 1.6


def gebieden(W, N, g):
    """Gewichten van 0 tot 1 per lichaamsdeel, met de plooirichting d (langs de plooi)."""
    x, y, z = W.T; ay = np.abs(y); zij = np.sign(y); X, Y, Z = np.eye(3); boog = lambda c, r: np.exp(-(np.linalg.norm((np.stack([x, ay, z], -1) - c), axis=1) / r) ** 2)
    voor, acht, st = g["g_deel_poot_voor"], g["g_deel_poot_achter"], g["g_deel_staart"]; poot = np.maximum(voor, acht) * (1 - s01(z, 1.15, 1.5)); G = {}; d = {}
    G["nek"] = s01(x, -1.62, -1.32) * (1 - s01(x, -1.12, -.80)); d["nek"] = np.cross(N, een(np.array([1, 0, .35])))
    G["staart"] = np.maximum(st, boog([1.80, 0, 2.02], .13)); d["staart"] = np.cross(N, een(np.array([.25, 0, -1.])))
    G["voet"] = poot * (1 - s01(z, .22, .38)); d["voet"] = np.cross(N, Z)
    G["gewricht"] = poot * np.maximum.reduce([np.exp(-((z - h) / b) ** 2) * m for h, b, m in ((1.04, .15, voor), (.50, .10, voor), (.98, .14, acht), (.47, .10, acht))]); d["gewricht"] = np.cross(N, een(np.stack([.16 * np.ones_like(x), .1 * zij, np.ones_like(x)], -1)))
    G["poot"] = poot * (1 - G["voet"]) * (1 - G["gewricht"]); d["poot"] = np.cross(N, Z) + .75 * Z
    G["oksel"] = np.maximum.reduce([boog([-.36, .62, 1.42], .24), boog([-.98, .55, 1.40], .22), boog([.72, .62, 1.32], .25), boog([1.30, .30, 1.30], .20)]); d["oksel"] = np.stack([np.where(x < .2, .55, -.65), 0 * x, np.ones_like(x)], -1)
    rest = np.clip(1 - np.maximum.reduce(list(G.values())), 0, 1); G["rug"] = rest * s01(N[:, 2], .55, .85); d["rug"] = np.tile(Y + .25 * X, (len(x), 1)); G["buik"] = rest * s01(-N[:, 2], .35, .75); d["buik"] = np.tile(X + .3 * Y, (len(x), 1)); rest = rest * (1 - G["rug"]) * (1 - G["buik"])
    G["schouder"] = rest * (1 - s01(x, -.40, -.10)); d["schouder"] = np.tile([.38, 0, 1.], (len(x), 1)); G["heup"] = rest * s01(x, .75, 1.10); d["heup"] = np.stack([-.55 + .8 * s01(x, 1.2, 1.6), 0 * x, np.ones_like(x)], -1); G["flank"] = np.clip(rest - G["schouder"] - G["heup"], 0, 1); d["flank"] = np.tile([-.16, 0, 1.], (len(x), 1))
    return G, d


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "golf": q = np.load(a[1] + ".npz"); z, w = golf(*(q[k] for k in ("V", "N", "d", "lam", "i", "j")), int(q["zaad"]), int(q["n"]), *(q[k] for k in ("vast", "z0", "w0", "leeg"))); np.savez(a[1] + "_uit.npz", z=z, w=w); return
    B, D, E = (np.load(p) for p in a[:3]); t0 = time.time(); tijd = lambda s: print("LIJF %5.1f s %s" % (time.time() - t0, s), flush=True); F = B["F"]; n = len(B["V_rust"]); ids = D["ids"]; vol = lambda k, buiten=0.: (lambda r: (r.__setitem__(ids, D[k]), r)[1])(np.full((n, *D[k].shape[1:]), buiten, np.float64))
    W = B["V_rust"].astype(float); W[ids] = D["W"]; i, j = ribben(F); g = np.bincount(np.r_[i, j], minlength=n).astype(float); H = {k: vol(k) for k in ("slurf", "oog", "kas", "oor", "ooraan", "voorhoofd", "wang", "traan", "boven", "punt", "lidrand")}; H["hals"] = vol("hals", 1.); kop = 1 - H["hals"]; holte = B["g_holte"].astype(float)
    # rand om het ivoor: afstand van de huid tot de slagtand
    dt = np.full(n, 1.); as_t = np.zeros((n, 3)); kan = np.flatnonzero((W[:, 0] < -1.75) & (W[:, 2] > 1.6) & (W[:, 2] < 2.45))
    for k in "LR":
        T = E["tand_" + k]; kd = kdtree.KDTree(len(T)); [kd.insert(p, q) for q, p in enumerate(T)]; kd.balance(); q = T[(T[:, 2] < 1.95) & (T[:, 0] > -2.35)].mean(0) - T[(T[:, 2] > 2.15) & (T[:, 0] > -2.1)].mean(0); q /= np.linalg.norm(q)
        r = np.array([kd.find(W[v])[2] for v in kan]); m = r < dt[kan]; dt[kan[m]] = r[m]; as_t[kan[m]] = q
    kraag = glad(np.exp(-(np.maximum(dt - .012, 0) / .030) ** 2), i, j, g, 6) * (kop > .5); N0 = normaal(W, F); r1, r2 = (ruis(W, mm, z) for mm, z in ((38, 31), (15, 32))); rol = kraag * (.0030 * r1 + .0011 * r2 + .0016 * (np.exp(-((dt - .016) / .010) ** 2))); W0 = W.copy(); W = W + rol[:, None] * N0; tijd("rand om ivoor, verplaatsing tot %.1f mm, %d punten" % (1e3 * np.abs(rol).max(), (kraag > .3).sum()))
    N = normaal(W, F); G, dr = gebieden(W, N, {k: E[k].astype(float) for k in E.files if k[0] == "g"}); buitenkop = s01(H["hals"], .0, .9)
    for k in G: G[k] = glad(np.clip(G[k], 0, 1), i, j, g, 14) * (buitenkop if k != "nek" else 1)
    # richtingen: kop uit fase 3A, lijf uit de regels, plooien langs de slagtand in de kraag
    M = np.zeros((n, 3, 3)); dk = vol("d"); M += (2. * (kop > .02) * kop)[:, None, None] * dk[:, :, None] * dk[:, None, :]
    rl = {m: ruis(W, m, z) for z, m in ((41, 60), (42, 130), (43, 320), (44, 700))}; draai = lambda d, h: np.cos(h)[:, None] * d + np.sin(h)[:, None] * np.cross(N, d)
    for k in G: q = een(dr[k] - (dr[k] * N).sum(1, keepdims=True) * N); q = draai(q, np.radians(24 * rl[320] + 14 * rl[130])); M += (REGELS[k][0] * G[k])[:, None, None] * q[:, :, None] * q[:, None, :]
    q = een(as_t - (as_t * N).sum(1, keepdims=True) * N); q = draai(q, .35 * r1); M += (9 * kraag)[:, None, None] * q[:, :, None] * q[:, None, :]
    vorst = glad(((W[:, 0] < -1.62) & (np.abs(W[:, 1]) < .36) & (W[:, 2] > 2.15) & (np.minimum(W[:, 1] + 1, 1) > 0)).astype(float) * (1 - H["oog"]), i, j, g, 60) * kop      # voorhoofd en slurfwortel
    dw = np.cross(N, een(np.array([-.45, 0, .9]))); dw = draai(een(dw), np.radians(16 * rl[130] + 10 * rl[320])); M += (3 * vorst * s01(W[:, 2], 2.35, 2.6))[:, None, None] * dw[:, :, None] * dw[:, None, :]
    M = glad(M, i, j, g, 40); P = np.eye(3) - N[:, :, None] * N[:, None, :]; d = np.linalg.eigh(P @ M @ P)[1][:, :, 2]; d *= np.where((d @ [.31, .17, .94]) < 0, -1, 1)[:, None]; tijd("richtingsveld")
    # breedte, diepte en kruising
    rs = {}
    for m, z in ((22, 1), (45, 2), (90, 3), (180, 4)): rs[m] = ruis(W, m, z); rs[m][ids] = D["rs%d" % m]
    som = np.full(n, 1e-6); lam = np.zeros(n); diep = np.zeros(n); kr = np.zeros(n)
    for k in G: v, l, dp, c = REGELS[k]; v = v * G[k]; som += v; lam += v * l; diep += v * dp; kr += v * c
    lam /= som; diep /= som; kr /= som; lam *= np.exp(.24 * rl[130] + .20 * rl[60]); diep *= np.clip(1 + .75 * rl[320] + .45 * rl[130], .22, 2.1); lk, dpk = vol("lam", .017) * 1000, vol("diep"); mk = s01(kop, .1, .9); lam = lk * mk + lam * (1 - mk)
    ov = 1 - s01(W[:, 2] + .10 * rl[320] + .06 * rl[130] + .02 * rs[45], 2.30, 2.92); dvor = .030 + .150 * ov ** 1.5 * np.clip(1 + .5 * rs[90], .3, 1.6); mv = vorst * s01(W[:, 2], 2.18, 2.42); dpk = dpk * (1 - mv) + dvor * mv      # slurfrimpels doven langzaam uit op het voorhoofd
    A = np.r_[[[-1.98, -.01, 2.62], [-2.16, -.02, 2.36]], B["as"].astype(float)]; s, _, T, Ls = as_slurf(W, A); hk = np.arctan2(W[:, 1], (W * een(np.cross(T, [0, 1, 0]))).sum(1) - (A.mean(0) * een(np.cross(T, [0, 1, 0]))).sum(1)); R = np.stack([s / .034, hk * .55, np.zeros(n)], -1); nadruk = ruis(R, 1000, 51) * .95 + ruis(R * [.33, 1.5, 1], 1000, 52) * .55      # per ring een eigen nadruk
    dpk *= 1 - H["slurf"] + H["slurf"] * np.clip(np.exp(.62 * nadruk), .35, 1.9) * (1 - .18 * s01(Ls - s, .6, .1)); diep = dpk * mk + diep * (1 - mk) * (1 - s01(holte, .02, .4)); diep = np.where(kraag > .02, diep * (1 - kraag) + kraag * .115 * np.clip(1 + .7 * r1, .2, 1.8), diep); lam = lam * (1 - kraag) + kraag * np.clip(11 + 3.5 * r1, 7, 18); zool = E["g_deel_zool"].astype(float) * s01(-N[:, 2], .5, .9); diep *= 1 - zool
    wangzone = np.clip(H["wang"] + H["ooraan"] + .75 * H["voorhoofd"] + H["oog"] * s01(np.linalg.norm(W - np.where(W[:, 1:2] < 0, B["oog.L"], B["oog.R"]), axis=1), .05, .085), 0, 1); kruis = np.where(kop > .5, 1 - .93 * glad(wangzone, i, j, g, 12), kr); kruis = glad(kruis * 1., i, j, g, 15); lam = np.clip(glad(lam, i, j, g, 6), 5, 70) / 1000; diep = glad(diep, i, j, g, 3); vast0 = (kop > .985) & (vorst < .03) & (kraag < .03); wz = (H["wang"] > .35) & (H["slurf"] < .3) & (H["oog"] < .35); knoop = (np.linalg.norm((W - [-2.37, -.10, 1.73]) * [1, 1, 1.0], axis=1) < .15); tijd("breedte en diepte")
    krul = dict(L=.45, R=.45, X=.75, F=.5)      # op het lijf slingeren de kruisende rimpels meer, anders ontstaan rechte dwarslijnen
    uit = {}; tmp = Path(tempfile.mkdtemp()); werk = []
    for naam, h, f, st, zaad in (("G", .28 * rs[180] + .24 * rs[90], 2.7, 260, 6), ("P", .26 * rs[90] + .19 * rs[45], 1., 200, 1), ("L", .44 + .23 * rs[45], .74, 140, 2), ("R", -.49 + .24 * rs[90], .83, 140, 3), ("X", 1.36 + .24 * rs[45], .62, 120, 4), ("F", .52 * rs[45] + .44 * rs[22], .36, 90, 5)):
        vast = vast0 & ~((wz | knoop) & (naam in "PG")) if naam in "PG" else vast0; leeg = (kop > .5) & ~vast & ~wz; np.savez(tmp / (naam + ".npz"), V=W, N=N, d=draai(d, h + (1 - mk) * krul.get(naam, 0) * (.6 * rl[130] + .7 * rl[60] + .4 * rl[320])), lam=lam * f, i=i, j=j, zaad=zaad + 20, n=st + (260 if naam == "P" else 0), vast=vast, z0=vol("z_" + naam).astype(np.complex64) if False else (lambda r: (r.__setitem__(ids, D["z_" + naam]), r)[1])(np.zeros(n, np.complex64)), w0=vol("w_" + naam), leeg=leeg); k = 2 * np.pi / (lam * f); kv = vol("k_" + naam); k[vast] = kv[vast]; uit["k_" + naam] = k.astype(np.float32)
        werk.append((naam, subprocess.Popen([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "-P", __file__, "--", "golf", str(tmp / naam)], stdout=subprocess.DEVNULL)))
    for naam, p in werk:
        if p.wait(): raise SystemExit("rimpelveld %s mislukt" % naam)
        q = np.load(tmp / (naam + "_uit.npz")); uit["z_" + naam], uit["w_" + naam] = q["z"], q["w"]
    tijd("zes rimpelvelden"); delta = (W - W0).astype(np.float32)
    for k in ("slurf", "oog"): v = B["V_" + k].copy(); v[ids] = D["W_" + k]; uit["W_" + k] = v + delta
    # vochtige, donkere plekken en slijtage voor het materiaal
    velden = {**H, **G, "kop": kop, "kraag": kraag, "zool": zool, "lam": lam, "diep": diep, "kruis": kruis, **{"rs%d" % m: v for m, v in rs.items()}, "rl320": rl[320]}
    np.savez(a[3], F=F, W=W.astype(np.float32), N=N.astype(np.float32), d=d.astype(np.float32), **{k: v.astype(np.float32) for k, v in velden.items()}, **uit); tijd("klaar"); print("LIJF breedte mm", {k: np.round(np.percentile(lam[G[k] > .7] * 1000, [10, 50, 90]), 1).tolist() for k in G if (G[k] > .7).any()}); print("LIJF diepte mm", {k: np.round(np.percentile((lam * diep)[G[k] > .7] * 1000, [10, 50, 90]), 1).tolist() for k in G if (G[k] > .7).any()})


if __name__ == "__main__": main()
