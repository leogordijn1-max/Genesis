"""Bakt het rimpelveld in twee huidkaarten (UDIM): 1001 = kop en slurf, 1002 = lijf. Kanalen: hoogte mm, plooidiepte, bolling, litteken.

blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/dier/kaarten.py -- cache/basis.npz cache/3b/lijf.npz UITMAP/huidkaart-v009 [--maat 8192]
"""
import argparse, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import bpy, numpy as np, OpenImageIO as oiio
sys.dont_write_bytecode = True; [sys.path.insert(0, str(Path(__file__).resolve().parents[1] / k)) for k in ("retopo", "huidstudie")]
from huid import co, eilanden, faces, groep, uv_van
from kaart import raster, kussen, vaag
from velden import s01

# oude littekens: punten langs de huid in rusthouding (m), breedte in mm. Eigen ontwerpkeuze, links en rechts verschillend.
LITTEKENS = [([(.10, -.88, 2.02), (.22, -.89, 1.90), (.31, -.89, 1.74)], 9), ([(.17, -.88, 2.06), (.29, -.89, 1.93)], 5), ([(-.62, -.74, 2.02), (-.50, -.78, 2.10), (-.36, -.80, 2.13)], 7), ([(1.12, -.74, 1.86), (1.20, -.72, 1.72)], 8), ([(-1.72, -.40, 2.30), (-1.79, -.42, 2.20)], 4), ([(-.98, -.62, .72), (-1.00, -.60, .62)], 6),
             ([(-.20, .88, 1.80), (-.02, .90, 1.88), (.20, .90, 1.90)], 10), ([(.80, .80, 2.05), (.90, .78, 1.90)], 6), ([(-1.70, .36, 2.36), (-1.76, .38, 2.29)], 4)]


def blad(basis, V, F, U, E, kies, naam):
    """Pakt een groep UV-eilanden opnieuw in en geeft per vlak van laag 3 de nieuwe UV's."""
    d = bpy.data.meshes.new(naam); d.from_pydata(V.tolist(), [], F[kies].tolist()); l = d.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", U[kies].astype(np.float32).ravel()); h = bpy.data.objects.new(naam, d); bpy.context.scene.collection.objects.link(h)
    bpy.ops.object.select_all(action="DESELECT"); h.select_set(True); bpy.context.view_layer.objects.active = h; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.003, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
    P = uv_van(d); U3 = basis["UV"].reshape(len(F), 64, 4, 2); uit = np.full_like(U3, -1); nr = np.flatnonzero(kies)
    for e in np.unique(E[kies]): m = E[nr] == e; a = np.c_[U[nr[m]].reshape(-1, 2), np.ones(m.sum() * 4)]; X = np.linalg.lstsq(a, P[m].reshape(-1, 2), rcond=None)[0]; f = nr[m]; uit[f] = U3[f] @ X[:2] + X[2]
    bpy.data.objects.remove(h); return uit.reshape(-1, 4, 2)


def hoogte(D, F, vl, w):
    """Zelfde profiel als fase 3A, met instelbare kruising ('kruis') en littekens."""
    h = F[vl]; mix = lambda a: (a[h] * w).sum(1); X = D["W"][h]; x = (X * w[..., None]).sum(1); c = {}
    for k in "GPLRXF": f = ((x[:, None] - X) * D["w_" + k][h]).sum(-1) * D["k_" + k][h]; z = D["z_" + k][h]; q = (D["w_" + k][h] * D["w_" + k][h[:, :1]]).sum(-1) < 0; z = z * np.exp(1j * f); z = np.where(q, z.conj(), z); c[k] = kussen((z * w).sum(1), .5 if k == "F" else .62)
    r22, r45, r90, r180 = (mix(D[k]) for k in ("rs22", "rs45", "rs90", "rs180")); diep, lam, kr = mix(D["diep"]), mix(D["lam"]) * 1000, mix(D["kruis"]); glad = mix(D["voorhoofd"]) + mix(D["oor"]); sl = mix(D["slurf"])
    mG = np.clip(.45 + 1.0 * r180 + .5 * r90, 0, 1.3) * (1 - .8 * glad); mP = np.clip(.62 + .75 * r45 + .35 * r22, .06, 1.25); mP = mP * (1 - glad * .75 * s01(-(r90 + .5 * r180 + .3 * r45), -.35, .45)); mP = mP * (1 - sl) + sl * np.clip(.95 + .4 * r45, .45, 1.25); mS = np.clip(.75 + .6 * r180, .25, 1.1) * (1 - .55 * sl) * kr; mL = np.clip(.45 + 1.5 * r90 + .5 * r22, 0, 1); mR = np.clip(.45 - 1.4 * r90 + .9 * r45, 0, 1)
    mX = np.clip(.35 + .9 * r45 + .4 * r22, 0, 1) * (.35 + .65 * kr) * (.45 + .55 * mix(D["kop"])); mF = np.clip(.5 + .6 * r22, .1, 1); kruis = -np.log(np.exp(-7 * (1 - (1 - c["L"]) * mL)) + np.exp(-7 * (1 - (1 - c["R"]) * mR))) / 7
    d = lambda k, m: (c[k] - .8) * m; mm = lam * diep * (1.15 * d("G", mG) + .85 * d("P", mP) + .62 * (kruis - .7) * mS + .28 * d("X", mX) + .13 * d("F", mF)); plooi = 1 - np.minimum.reduce([1 - (1 - c["G"]) * np.clip(mG, 0, 1), 1 - (1 - c["P"]) * np.clip(mP, 0, 1), 1 - .7 * (1 - kruis) * mS, 1 - .5 * (1 - c["X"]) * mX]); plooi = np.clip(plooi, 0, 1) * np.clip(diep / .08, 0, 1)
    lit = np.zeros(len(x), np.float32)
    for pt, br in LITTEKENS:
        p = np.array(pt); m = np.flatnonzero((x > p.min(0) - .06).all(1) & (x < p.max(0) + .06).all(1))
        if not len(m): continue
        q = x[m] + .004 * np.stack([r22[m], r45[m], r22[m] * r45[m]], -1); L = np.linalg.norm(np.diff(p, axis=0), axis=1); beste = np.full(len(m), 9.); s = np.zeros(len(m))
        for k in range(len(p) - 1): e = p[k + 1] - p[k]; u = np.clip((q - p[k]) @ e / (e @ e), 0, 1); v = q - p[k] - u[:, None] * e; n_ = een_n(D, h[m], w[m]); v = v - (v * n_).sum(1, keepdims=True) * n_; r = np.linalg.norm(v, axis=1); z = r < beste; beste[z] = r[z]; s[z] = ((L[:k].sum() + u * L[k]) / L.sum())[z]
        b = br / 1000 * (.35 + .65 * np.sin(np.pi * np.clip(s, .03, .97)) ** .6) * (1 + .5 * r22[m] + .3 * r45[m]).clip(.25); k = np.exp(-(beste / np.maximum(b * .38, 5e-4)) ** 2); wal = np.exp(-((beste - b) / (b * .45)) ** 2); lit[m] = np.maximum(lit[m], k * np.clip(.75 + .8 * r22[m], .15, 1)); mm[m] = mm[m] * (1 - .75 * k) + br * (-.11 * k + .035 * wal)
    return mm, plooi * (1 - .6 * lit), lit


def een_n(D, h, w): n = (D["N"][h] * w[..., None]).sum(1); return n / np.linalg.norm(n, axis=1, keepdims=True)


def main():
    p = argparse.ArgumentParser(); p.add_argument("basis"); p.add_argument("velden"); p.add_argument("uit"); p.add_argument("--maat", type=int, default=8192); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); t0 = time.time(); M = a.maat; B = np.load(a.basis); D = np.load(a.velden); D = {k: D[k] for k in D.files}
    o = bpy.data.objects["mammoet_huid"]; V, F0, U0 = co(o.data), faces(o.data), uv_van(o.data); E = eilanden(U0, F0); holte = groep(o, "holte")[F0].min(1) > 0; kop = np.zeros(len(F0), bool); lijf = kop.copy()
    for e in np.unique(E):
        z = E == e
        if holte[z].mean() < .5: (kop if V[F0[z]].mean(1)[:, 0].max() < -1.2 else lijf)[z] = True
    alles = np.tile(np.float32([.0004, .0004]), (len(F0) * 64, 4, 1))      # vlakken zonder kaart (mond, neus) wijzen naar een lege hoek
    for blz, kies in enumerate((kop, lijf)):
        U = blad(B, V, F0, U0, E, kies, "blad%d" % blz); best = np.flatnonzero(U.min((1, 2)) >= 0); vl, w = raster(U[best], M); alles[best] = U[best] + [blz, 0]; m = vl >= 0; nr = np.flatnonzero(m.ravel()); F = D["F"][best]; W = D["W"]; opp = .5 * np.linalg.norm(np.cross(W[F[:, 2]] - W[F[:, 0]], W[F[:, 3]] - W[F[:, 1]]), axis=1).sum(); mmp = 1000 * np.sqrt(opp / m.sum()); K = np.zeros((M * M, 4), np.float32); vl, w = vl.ravel(), w.reshape(-1, 4)
        def stuk(s): k = nr[s:s + 400_000]; K[k, 0], K[k, 1], K[k, 3] = hoogte(D, F, vl[k], w[k])
        with ThreadPoolExecutor(5) as ex: list(ex.map(stuk, range(0, len(nr), 400_000)))
        K = K.reshape(M, M, 4); K[..., 2] = np.where(m, K[..., 0] - vaag(K[..., 0], m, max(2, int((7 if blz == 0 else 12) / mmp))), 0); print("KAART %d vulling %.0f%%, %.2f mm per pixel, hoogte %s mm, %.0f s" % (1001 + blz, 100 * m.mean(), mmp, np.round(np.percentile(K[..., 0][m], [1, 50, 99]), 2), time.time() - t0), flush=True)
        for _ in range(8):
            for s, as_ in ((1, 0), (-1, 0), (1, 1), (-1, 1)): q = np.roll(m, s, as_) & ~m; K[q] = np.roll(K, s, as_)[q]; m = m | q
        K[:12, :12] = 0; f = "%s.%d.exr" % (Path(a.uit).resolve(), 1001 + blz); sp = oiio.ImageSpec(M, M, 4, "half"); sp.attribute("compression", "zip"); u = oiio.ImageOutput.create(f); u.open(f, sp); u.write_image(np.ascontiguousarray(K[::-1])); u.close(); print("KAART", f, "%.0f MB" % (Path(f).stat().st_size / 1e6), flush=True)
    np.save(Path(a.velden).with_name("huiduv.npy"), alles)


if __name__ == "__main__": main()
