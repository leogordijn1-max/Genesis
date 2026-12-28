"""Anatomische velden op de huid: gebieden, rimpelrichting, rimpelbreedte in mm en rimpeldiepte. Daarna worden rimpels als golven over de huid gelegd.

blender -b --factory-startup --python-exit-code 1 -P tools/huidstudie/velden.py -- cache/basis.npz cache/velden.npz

Rimpelveld: elk huidpunt draagt een golfje met eigen richting en breedte. Buren trekken hun fase gelijk, zoals bij echte plooivorming.
Waar dat niet past, splitst of eindigt een rimpel vanzelf. Alles staat in rusthouding vast, dus niets verschuift bij bewegen.
"""
import subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
import bpy
from mathutils import noise, Vector

s01 = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
een = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


TABEL = {}


def ribben(F):
    e = np.unique(np.sort(np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2), 1), axis=0); return e[:, 0], e[:, 1]


def normaal(V, F):
    n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); return een(np.stack([np.bincount(F.ravel(), np.repeat(n[:, c], 4), len(V)) for c in range(3)], -1))


def gem(x, i, j, g):
    """Gemiddelde van de buren, via een tabel met de buren van elk punt."""
    if TABEL.get("n") != len(x):
        b, e = np.r_[i, j], np.r_[j, i]; o = np.argsort(b, kind="stable"); st = np.r_[0, np.cumsum(np.bincount(b, minlength=len(x)))]; k = np.minimum(np.arange(8)[None], np.diff(st)[:, None] - 1); TABEL.update(n=len(x), t=e[o][st[:-1, None] + np.maximum(k, 0)].T.copy(), m=np.arange(8)[None] < np.diff(st)[:, None])
    if x.dtype != bool and TABEL["m"].sum(1).max() <= 8: r = 0; r = sum(x[t] * TABEL["m"][:, q].reshape(-1, *[1] * (x.ndim - 1)) for q, t in enumerate(TABEL["t"]) if TABEL["m"][:, q].any()); return r / g.reshape(-1, *[1] * (x.ndim - 1))
    x2 = x.reshape(len(x), -1); r = np.stack([np.bincount(i, x2[j, c], len(x)) + np.bincount(j, x2[i, c], len(x)) for c in range(x2.shape[1])], -1) / g[:, None]; return r.reshape(x.shape)


def glad(x, i, j, g, n, w=None):
    for _ in range(n): q = gem(x, i, j, g); x = .5 * x + .5 * q if w is None else x + .6 * w.reshape(-1, *[1] * (x.ndim - 1)) * (q - x)
    return x


def ruis(P, schaal_mm, zaad, i, j, g):
    """Zachte ruis van -1 tot 1 op fysieke schaal, op elk vierde punt gemeten en daarna uitgesmeerd."""
    f = 1000 / schaal_mm; v = Vector((zaad * 17.3, zaad * 5.1, zaad * 9.7)); return np.array([noise.noise(Vector(p) * f + v) for p in P.tolist()], np.float32) * 1.6


def as_slurf(P, A):
    """Plaats langs de slurf in meter, afstand tot de as en richting van de as."""
    beste = np.full(len(P), 1e9); s = np.zeros(len(P)); T = np.zeros_like(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; t_ = een(np.diff(A, axis=0)); kn = een(np.r_[t_[:1], t_[:-1] + t_[1:], t_[-1:]])
    for k in range(len(A) - 1):
        d = A[k + 1] - A[k]; u = np.clip((P - A[k]) @ d / (d @ d), 0, 1); r = np.linalg.norm(P - A[k] - u[:, None] * d, axis=1); m = r < beste; beste[m] = r[m]; s[m] = (L[k] + u * (L[k + 1] - L[k]))[m]; T[m] = (kn[k] * (1 - u[:, None]) + kn[k + 1] * u[:, None])[m]
    return s, beste, een(T), L[-1]


def strijk(W, w, i, j, g):
    """Taubin: om en om krimpen en zwellen. Golven verdwijnen, het volume blijft."""
    for _ in range(90): W = W + .62 * w[:, None] * (gem(W, i, j, g) - W); W = W - .64 * w[:, None] * (gem(W, i, j, g) - W)
    return W


def golf(V, N, d, lam, i, j, zaad, n, extra=None):
    """Fasen van een rimpelveld gelijktrekken. Minder stappen geeft meer vertakkingen."""
    w = een(np.cross(N, d)); rng = np.random.default_rng(zaad); D = V[j] - V[i]; tek = np.sign((w[i] * w[j]).sum(1)); tek[tek == 0] = 1; k = 2 * np.pi / lam
    f = .5 * ((D * w[i]).sum(1) * k[i] + tek * (D * w[j]).sum(1) * k[j]); R = np.exp(1j * f).astype(np.complex64); z = np.exp(2j * np.pi * rng.random(len(V))).astype(np.complex64); om = tek < 0; g = np.exp(-(np.linalg.norm(D, axis=1) / (.6 * np.minimum(lam[i], lam[j]))) ** 2).astype(np.float32)
    for st in range(n + (0 if extra is None else 380)):      # van i naar j: fase + f; wijst de golf andersom, dan gespiegeld
        a = z[i] * R; a[om] = a[om].conj(); b = z[j].copy(); b[om] = b[om].conj(); b *= R.conj(); a *= g; b *= g
        q = np.bincount(j, a.real, len(V)) + np.bincount(i, b.real, len(V)) + 1j * (np.bincount(j, a.imag, len(V)) + np.bincount(i, b.imag, len(V))); q += .15 * z; q = (q / np.maximum(np.abs(q), 1e-9)).astype(np.complex64); z = q if st < n else np.where(extra > .35, q, z)      # de slurf krijgt meer stappen: rustige, lange ringen
    return z, w.astype(np.float32)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "strijk": q = np.load(a[1] + ".npz"); np.savez(a[1] + "_uit.npz", W=strijk(*(q[k] for k in ("V", "w", "i", "j", "g")))); return
    if a[0] == "golf": q = np.load(a[1] + ".npz"); z, w = golf(*(q[k] for k in ("V", "N", "d", "lam", "i", "j")), int(q["zaad"]), int(q["n"]), q["extra"] if "extra" in q else None); np.savez(a[1] + "_uit.npz", z=z, w=w); return
    B = np.load(a[0]); V0, F0 = B["V_rust"].astype(np.float64), B["F"]; t0 = time.time(); tijd = lambda s: print("VELD %5.1f s %s" % (time.time() - t0, s), flush=True)
    c = V0[F0].mean(1); deel = c[:, 0] < -1.0; ids, F = np.unique(F0[deel], return_inverse=True); F = F.reshape(-1, 4); V = V0[ids]; G = {k[2:]: B[k][ids].astype(np.float64) for k in B.files if k.startswith("g_")}; i, j = ribben(F); g = np.bincount(np.r_[i, j], minlength=len(V)).astype(float)
    # oude golfplooien van de slurf wegstrijken zonder te krimpen; de nieuwe plooien komen uit het rimpelveld
    A = np.r_[[[-1.98, -.01, 2.62], [-2.16, -.02, 2.36]], B["as"].astype(float)]; s, r, T, Ls = as_slurf(V, A); punt = Ls - s; lijf = np.maximum(G["deel_slurf"], s01(-V[:, 0], 1.98, 2.10) * s01(-V[:, 2], -2.62, -2.18) * (1 - s01(r, .30, .42)))
    slurf = glad(lijf, i, j, g, 90); w = slurf * s01(punt, .10, .22) * (1 - G["holte"]); W = V.copy()
    W = strijk(V, w, i, j, g)
    N = normaal(W, F); tijd("slurf gladgestreken, grootste verplaatsing %.1f mm" % (1e3 * np.linalg.norm(W - V, axis=1).max()))
    # gebieden
    ogen = np.where(W[:, 1:2] < 0, B["oog.L"], B["oog.R"]).astype(float); q = W - ogen; q[:, 0] *= .72; ro = np.linalg.norm(q, axis=1); oog = np.exp(-(np.maximum(ro - .040, 0) / .055) ** 2)
    ka = np.where(W[:, 1:2] < 0, [[-2.18, -.24, 1.90]], [[-2.18, .22, 1.90]]); kr = np.linalg.norm(W - ka, axis=1); kas = (1 - s01(kr, .13, .30)) * (1 - .55 * slurf); oor = glad(np.maximum(G["deel_oor"], 0), i, j, g, 10); ooraan = np.exp(-(np.linalg.norm((W - [-1.42, 0, 2.62]) * [1, 0, .45], axis=1) / .10) ** 2) * (1 - oor) * (np.abs(W[:, 1]) > .25)
    voorhoofd = s01(W[:, 2], 2.50, 2.75) * (1 - s01(W[:, 0], -1.55, -1.35)) * (1 - oog) * (1 - slurf); wang = np.clip(1 - np.maximum.reduce([oog, slurf, kas, voorhoofd, oor, ooraan]), 0, 1); hals = s01(W[:, 0] + .25 * s01(-W[:, 2], -2.35, -2.05), -1.50, -1.27)
    ov = W - ogen; traan = np.exp(-((ov[:, 0] + .045 + .10 * ov[:, 2]) / .011) ** 2) * s01(-ov[:, 2], .012, .04) * (1 - s01(-ov[:, 2], .10, .26)) * (np.abs(ov[:, 1]) < .15)      # traanspoor onder de voorste ooghoek
    # richting van de rimpel, als lijnveld zonder kop of staart; daarna uitsmeren tot vloeiende overgangen
    ring = np.cross(N, T); omoog = np.cross(N, q); val = np.array([.12, 0, 1.0]); waaier = een(W - ogen) * [1, .2, 1]; neer = val + .55 * np.sign(waaier[:, 2:3]) * waaier * np.exp(-ro / .35)[:, None]; tand = np.cross(N, [-.45, 0, -.9]); dwars = np.cross(N, [-.5, 0, .85])
    M = np.zeros((len(V), 3, 3))
    for d, gew in ((ring, 3 * slurf), (omoog, 5 * oog), (neer, 1.0 * wang + .8 * ooraan + .5 * oor), (tand, 1.6 * kas), (dwars, .7 * voorhoofd)): d = een(d - (d * N).sum(1, keepdims=True) * N); M += gew[:, None, None] * d[:, :, None] * d[:, None, :]
    M = glad(M, i, j, g, 60); P = np.eye(3) - N[:, :, None] * N[:, None, :]; M = P @ M @ P; d = np.linalg.eigh(M)[1][:, :, 2]; d *= np.where((d @ [.31, .17, .94]) < 0, -1, 1)[:, None]; tijd("richtingsveld")
    boven = s01((N * een(np.cross(T, [0, 1, 0]))).sum(1), -.35, .35)      # 1 op de rug van de slurf, 0 aan de onderkant
    if (N * een(np.cross(T, [0, 1, 0])))[(slurf > .9) & (N[:, 0] < -.8)].sum() < 0: boven = 1 - boven
    rs = {m: ruis(W, m, z, i, j, g) for z, m in enumerate((22, 45, 90, 180), 1)}; tijd("ruis")
    rug = 11 + 21 * s01(punt, .15, 1.9); buik = 8 + 9 * s01(punt, .15, 1.6); lam = np.zeros(len(V)); som = np.full(len(V), 1e-6)
    for gew, l in ((3 * slurf, rug * boven + buik * (1 - boven)), (3 * oog, 6.5 + 7 * s01(ro, .03, .15)), (wang, 17), (voorhoofd, 14), (kas, 15), (ooraan, 13), (oor, 12)): lam += gew * l; som += gew
    lam = glad(lam / som, i, j, g, 20) * np.exp((.34 * rs[90] + .26 * rs[45]) * (1 - .5 * slurf)); lam = np.clip(lam, 5, 42) / 1000
    # diepte als deel van de breedte: diep bij oog en slurf, bijna niets op het voorhoofd
    diep = np.zeros(len(V))
    for gew, l in ((3 * slurf, .19 * boven + .15 * (1 - boven)), (3 * oog, .16), (wang, .135), (voorhoofd, .045), (kas, .12), (ooraan, .13), (oor, .03)): diep += gew * l
    lidrand = np.maximum.reduce([G[k] for k in ("lid_boven.L", "lid_boven.R", "lid_onder.L", "lid_onder.R")]); vrij = (1 - hals) * (1 - s01(glad(G["holte"], i, j, g, 3), .02, .4)) * s01(punt, .02, .14)
    diep = glad(diep / som, i, j, g, 20) * np.clip(1 + .55 * rs[180] + .35 * rs[90], .25, 1.7) * vrij * (1 - .6 * s01(lidrand, .6, 1))
    draai = lambda h: np.cos(h)[:, None] * d + np.sin(h)[:, None] * np.cross(N, d); uit = {}; graad = np.pi / 180; tmp = Path(tempfile.mkdtemp()); werk = []
    for naam, h, f, n, zaad in (("G", graad * (16 * rs[180] + 14 * rs[90]), 2.7, 260, 6), ("P", graad * (15 * rs[90] + 11 * rs[45]) * (1 - .7 * slurf), 1.0, 170, 1), ("L", graad * (25 + 13 * rs[45]), .74, 130, 2), ("R", graad * (-28 + 14 * rs[90]), .83, 130, 3), ("X", graad * (78 + 14 * rs[45]), .62, 120, 4), ("F", graad * (30 * rs[45] + 25 * rs[22]), .36, 90, 5)):      # elk veld in een eigen proces
        np.savez(tmp / (naam + ".npz"), V=W, N=N, d=draai(h), lam=lam * f, i=i, j=j, zaad=zaad, n=n, **(dict(extra=slurf) if naam == "P" else {})); werk.append((naam, subprocess.Popen([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "-P", __file__, "--", "golf", str(tmp / naam)], stdout=subprocess.DEVNULL)))
        uit["k_" + naam] = (2 * np.pi / (lam * f)).astype(np.float32)
    for naam in ("slurf", "oog"): np.savez(tmp / (naam + ".npz"), V=B["V_" + naam][ids].astype(float), w=w, i=i, j=j, g=g); werk.append((naam, subprocess.Popen([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "-P", __file__, "--", "strijk", str(tmp / naam)], stdout=subprocess.DEVNULL)))
    for naam, p in werk:
        if p.wait(): raise SystemExit("rimpelveld %s mislukt" % naam)
        q = np.load(tmp / (naam + "_uit.npz"))
        if naam in ("slurf", "oog"): uit["W_" + naam] = q["W"].astype(np.float32); continue
        uit["z_" + naam], uit["w_" + naam] = q["z"], q["w"]
    tijd("vier rimpelvelden")
    m = (slurf > .8) & (boven > .8); bak = np.linspace(.03, 2.1, 60); lm = np.array([np.median(lam[m & (np.abs(punt - b) < .03)]) if (m & (np.abs(punt - b) < .03)).any() else np.nan for b in bak]); print("VELD rimpels op de rug van de slurf: %.0f over %.2f m" % (np.nansum(np.gradient(bak) / lm), bak[~np.isnan(lm)].max()))
    velden = dict(slurf=slurf, oog=oog, kas=kas, oor=oor, ooraan=ooraan, voorhoofd=voorhoofd, wang=wang, hals=hals, traan=traan, boven=boven, punt=1 - s01(punt, .05, .35) * 1.0, lidrand=lidrand, lam=lam, diep=diep, rs22=rs[22], rs45=rs[45], rs90=rs[90], rs180=rs[180])
    velden["punt"] *= slurf; np.savez(a[1], ids=ids, F=F.astype(np.int32), W=W.astype(np.float32), N=N.astype(np.float32), d=d.astype(np.float32), deel=np.flatnonzero(deel).astype(np.int32), **{k: v.astype(np.float32) for k, v in velden.items()}, **uit); tijd("klaar, %d punten" % len(V))


if __name__ == "__main__": main()
