"""Rekent het rimpelveld uit tot een huidkaart: per pixel de hoogte in mm (R), de plooidiepte (G) en de bolling (B).

blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/huidstudie/kaart.py -- cache/velden.npz cache/huidkaart.exr [--maat 8192]

De kop krijgt een eigen UV-blad: dezelfde naden als v007, maar alleen de eilanden van kop en slurf, dus veel meer pixels per centimeter.
"""
import argparse, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "retopo")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from huid import co, eilanden, faces, groep, uv_van
from velden import s01


def kopblad(basis):
    """Pakt de kopeilanden opnieuw in en geeft per vlak van laag 3 de nieuwe UV's; -1 waar geen kaart is."""
    o = bpy.data.objects["mammoet_huid"]; V, F, U = co(o.data), faces(o.data), uv_van(o.data); E = eilanden(U, F); holte = groep(o, "holte")[F].min(1) > 0; kop = np.zeros(len(F), bool)
    for e in np.unique(E):
        z = E == e
        if holte[z].mean() < .5 and V[F[z]].mean(1)[:, 0].max() < -1.2: kop |= z
    d = bpy.data.meshes.new("blad"); d.from_pydata(V.tolist(), [], F[kop].tolist()); l = d.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", U[kop].astype(np.float32).ravel()); h = bpy.data.objects.new("blad", d); bpy.context.scene.collection.objects.link(h)
    bpy.ops.object.select_all(action="DESELECT"); h.select_set(True); bpy.context.view_layer.objects.active = h; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, margin=.004, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
    P = uv_van(d); U3 = basis["UV"].reshape(len(F), 64, 4, 2); uit = np.full_like(U3, -1); nr = np.flatnonzero(kop)
    for e in np.unique(E[kop]):
        m = E[nr] == e; a = np.c_[U[nr[m]].reshape(-1, 2), np.ones(m.sum() * 4)]; X = np.linalg.lstsq(a, P[m].reshape(-1, 2), rcond=None)[0]; f = nr[m]; uit[f] = U3[f] @ X[:2] + X[2]
    bpy.data.objects.remove(h); return uit.reshape(-1, 4, 2), kop


def raster(U, maat):
    """Per pixel het vlak en de plek daarbinnen. Vlakken met gelijke doosmaat gaan samen."""
    vl = np.full((maat, maat), -1, np.int32); w = np.zeros((maat, maat, 4), np.float32); q = U * maat; lo = np.floor(q.min(1) - .5).astype(int); k = np.ceil(q.max(1) + .5).astype(int) - lo; k = k.max(1); klas = np.ceil(np.log2(np.maximum(k, 2)) * 2)
    for kl in np.unique(klas):
        n = np.flatnonzero(klas == kl); m = int(k[n].max()); gy, gx = np.mgrid[:m, :m]
        for st in range(0, len(n), max(1, int(6e6 / m / m))):
            f = n[st:st + max(1, int(6e6 / m / m))]; px = lo[f, 0, None, None] + gx; py = lo[f, 1, None, None] + gy; X, Y = px + .5, py + .5; A = q[f]
            for t in ((0, 1, 2), (0, 2, 3)):
                a, b, c = (A[:, i, :, None, None] for i in t); det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); det = np.where(np.abs(det) < 1e-9, 1e-9, det); v = ((X - a[:, 0]) * (c[:, 1] - a[:, 1]) - (Y - a[:, 1]) * (c[:, 0] - a[:, 0])) / det; u = ((b[:, 0] - a[:, 0]) * (Y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (X - a[:, 0])) / det
                r = 1 - u - v; ok = (r > -.02) & (u > -.02) & (v > -.02) & (px >= 0) & (py >= 0) & (px < maat) & (py < maat); i, y, x = np.nonzero(ok); W = np.zeros((len(i), 4), np.float32); W[:, t[0]], W[:, t[1]], W[:, t[2]] = r[ok], v[ok], u[ok]; vl[py[ok], px[ok]] = f[i]; w[py[ok], px[ok]] = W
    return vl, w


def kussen(z, macht=.62):
    """Rimpelprofiel: bol kussen met een scherpe, smalle plooi ertussen. Waar de golf wegvalt, vlakt het uit."""
    m = np.abs(z); c = np.sqrt(np.maximum(.5 * (1 - (z.real / np.maximum(m, 1e-6))), 0)) ** macht; k = np.clip(m * 1.5, 0, 1); return c * k + .8 * (1 - k)


def hoogte(D, F, vl, w):
    """Hoogte in mm en plooidiepte voor een rij pixels."""
    h = F[vl]; mix = lambda a: (a[h] * w).sum(1); X = D["W"][h]; x = (X * w[..., None]).sum(1); c = {}
    for k in "GPLRXF": f = ((x[:, None] - X) * D["w_" + k][h]).sum(-1) * D["k_" + k][h]; z = D["z_" + k][h]; q = (D["w_" + k][h] * D["w_" + k][h[:, :1]]).sum(-1) < 0; z = z * np.exp(1j * f); z = np.where(q, z.conj(), z); c[k] = kussen((z * w).sum(1), .5 if k == "F" else .62)
    r22, r45, r90, r180 = (mix(D[k]) for k in ("rs22", "rs45", "rs90", "rs180")); diep, lam = mix(D["diep"]), mix(D["lam"]) * 1000; glad = mix(D["voorhoofd"]) + mix(D["oor"])
    mG = np.clip(.45 + 1.0 * r180 + .5 * r90, 0, 1.3) * (1 - .8 * glad); mP = np.clip(.62 + .75 * r45 + .35 * r22, .06, 1.25); sl = mix(D["slurf"]); mP = mP * (1 - sl) + sl * np.clip(.95 + .4 * r45, .45, 1.25); mS = np.clip(.75 + .6 * r180, .25, 1.1) * (1 - .55 * sl); mL = np.clip(.45 + 1.5 * r90 + .5 * r22, 0, 1); mR = np.clip(.45 - 1.4 * r90 + .9 * r45, 0, 1)      # links en rechts om beurten, anders ontstaat een ruitennet
    mX = np.clip(.35 + .9 * r45 + .4 * r22, 0, 1); mF = np.clip(.5 + .6 * r22, .1, 1); kruis = -np.log(np.exp(-7 * (1 - (1 - c["L"]) * mL)) + np.exp(-7 * (1 - (1 - c["R"]) * mR))) / 7
    d = lambda k, m: (c[k] - .8) * m; mm = lam * diep * (1.15 * d("G", mG) + .85 * d("P", mP) + .62 * (kruis - .7) * mS + .28 * d("X", mX) + .13 * d("F", mF)); plooi = 1 - np.minimum.reduce([1 - (1 - c["G"]) * np.clip(mG, 0, 1), 1 - (1 - c["P"]) * np.clip(mP, 0, 1), 1 - .7 * (1 - kruis) * mS, 1 - .5 * (1 - c["X"]) * mX]); return mm, np.clip(plooi, 0, 1) * np.clip(diep / .08, 0, 1)


def vaag(a, m, r):
    """Gemiddelde in een vierkant van 2r+1 pixels, alleen over huid."""
    def doos(x):
        for as_ in (0, 1): c = np.cumsum(np.pad(x, [(r + 1, r) if q == as_ else (0, 0) for q in (0, 1)]), as_, dtype=np.float64); n = x.shape[as_]; x = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), as_) - np.take(c, np.arange(n), as_)).astype(np.float32)
        return x
    return doos(np.where(m, a, 0)) / np.maximum(doos(m.astype(np.float32)), 1)


def main():
    p = argparse.ArgumentParser(); p.add_argument("velden"); p.add_argument("uit"); p.add_argument("--maat", type=int, default=8192); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); t0 = time.time(); D = np.load(a.velden); D = {k: D[k] for k in D.files}; B = np.load(Path(a.velden).with_name("basis.npz")); M = a.maat
    U, _ = kopblad(B); np.save(Path(a.velden).with_name("kopuv.npy"), U); U = U[D["deel"]]; best = np.flatnonzero(U.min((1, 2)) >= 0); vl, w = raster(U[best], M); m = vl >= 0; nr = np.flatnonzero(m.ravel()); F = D["F"][best]; print("KAART raster %.0f s, vulling %.0f%%" % (time.time() - t0, 100 * m.mean()), flush=True)
    opp = .5 * np.linalg.norm(np.cross(D["W"][F[:, 2]] - D["W"][F[:, 0]], D["W"][F[:, 3]] - D["W"][F[:, 1]]), axis=1).sum(); mmp = 1000 * np.sqrt(opp / m.sum()); H = np.zeros(M * M, np.float32); P = np.zeros(M * M, np.float32); vl, w = vl.ravel(), w.reshape(-1, 4)
    def stuk(s): k = nr[s:s + 500_000]; H[k], P[k] = hoogte(D, F, vl[k], w[k])
    with ThreadPoolExecutor(5) as ex: list(ex.map(stuk, range(0, len(nr), 500_000)))
    H, P = H.reshape(M, M), P.reshape(M, M); bol = H - vaag(H, m, max(2, int(7 / mmp))); print("KAART gevuld %.0f s, %.2f mm per pixel, hoogte %s mm" % (time.time() - t0, mmp, np.round(np.percentile(H[m], [1, 5, 50, 95, 99]), 2)), flush=True)
    K = np.stack([H, P, np.where(m, bol, 0)], -1)
    for _ in range(8):      # rand uitbreiden, zodat een naad niets van de achtergrond oppikt
        for s, as_ in ((1, 0), (-1, 0), (1, 1), (-1, 1)): q = np.roll(m, s, as_) & ~m; K[q] = np.roll(K, s, as_)[q]; m = m | q
    im = bpy.data.images.new("huidkaart", M, M, float_buffer=True, is_data=True); im.pixels.foreach_set(np.concatenate([K, np.ones((M, M, 1), np.float32)], -1).ravel()); i = bpy.context.scene.render.image_settings; i.file_format = "OPEN_EXR"; i.color_mode = "RGB"; i.color_depth = "16"; i.exr_codec = "ZIP"; im.save_render(str(Path(a.uit).resolve())); L = bpy.data.images.load(str(Path(a.uit).resolve())); L.colorspace_settings.name = "Non-Color"; q = np.empty(M * M * 4, np.float32); L.pixels.foreach_get(q); print("KAART terugleesfout %.4f mm" % np.abs(q.reshape(M, M, 4)[..., :3] - K).max()); print("KAART klaar %.0f s, %.0f MB" % (time.time() - t0, Path(a.uit).stat().st_size / 1e6))


if __name__ == "__main__": main()
