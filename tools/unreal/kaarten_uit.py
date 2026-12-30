"""Haarkaarten uit eigen lokken: platte stroken die de echte haren volgen, met een zelf getekende haartextuur. Vergelijkingstechniek naast de groom.

blender -b --factory-startup --python-exit-code 1 -P tools/unreal/kaarten_uit.py -- HAARMAP UITMAP profiel.json AANTAL
Schrijft kaarten.usdc, kaarten.json en T_lokken.png (rood = tint per haar, groen = diepte, alpha = haar). Kleur en lijflicht per punt zitten in de hoekpuntkleur, als wortel (8 bit heeft weinig donkere stappen).
"""
import json, sys
from pathlib import Path
import numpy as np
from mathutils.kdtree import KDTree
from pxr import Usd, UsdGeom, UsdShade, Sdf, Vt
sys.path.insert(0, str(Path(__file__).resolve().parent)); import vacht_usd as VU
VAKKEN = 8


def lokken(pad, n=2048, seed=5):
    """Acht lokken naast elkaar, wortel onderaan. Haren waaieren uit, lopen naar het einde samen en stoppen op verschillende lengtes: zo ontstaat geen bladvorm."""
    import bpy
    r = np.random.default_rng(seed); b = n // VAKKEN; A = np.zeros((n, n), np.float32); K = np.full((n, n), .5, np.float32); G = np.zeros((n, n), np.float32); y = np.arange(n); t = y / n; x = np.arange(b)[None]
    for v in range(VAKKEN):
        for i in range(30):
            x0 = r.normal(0, .24); punt = r.uniform(-.2, .2) if v < 6 else r.uniform(-.3, .3); eind = r.uniform(.5, .99); c = .5 + (x0 + (punt - x0) * t ** 1.4) + .018 * np.sin(t * r.uniform(8, 20) + r.uniform(0, 6)); w = r.uniform(.8, 1.7) * np.clip((eind - t) / .2, 0, 1) ** .5 * np.clip(t / .02 + .3, 0, 1); a = np.clip(w[:, None] + .5 - np.abs(x - c[:, None] * b), 0, 1); s = slice(v * b, v * b + b); diep = i / 30; k = a > .3; K[:, s] = np.where(k, r.uniform(.0, 1.), K[:, s]); G[:, s] = np.where(k, diep, G[:, s]); A[:, s] = np.maximum(A[:, s], a)
    im = bpy.data.images.new("lokken", n, n, alpha=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(np.stack([K, G, np.zeros_like(A), A], -1).ravel()); im.filepath_raw = str(pad); im.file_format = "PNG"; im.save()


def main():
    bron, uit, prof, N = sys.argv[sys.argv.index("--") + 1:]; bron, uit, N = Path(bron), Path(uit).resolve(), int(N); A = json.loads(Path(prof).read_text(encoding="utf8"))["vacht"]; r = np.random.default_rng(A["zaad"]); lokken(uit / "T_lokken.png"); Z = np.load(bron / "huid.npz"); hv, hn = Z["V"][::6], Z["N"][::6]; boom = KDTree(len(hv)); [boom.insert(p, i) for i, p in enumerate(hv)]; boom.balance(); X, C, U = [], [], []; PT = 7
    for naam, deel, breed in (("boven", .3, .028), ("dek", .45, .024), ("tussen", .25, .018)):
        x = np.load(bron / f"{naam}_X.npy", mmap_mode="r"); P = np.load(bron / f"{naam}_P.npy"); L = np.linalg.norm(np.diff(x, axis=1), axis=2).sum(1); i, _ = VU.kies(np.asarray(x[:, 0]), L, round(N * deel), A["lang"], [], r); i = np.sort(i); q = VU.deel(np.asarray(x[i]), PT); k = np.linspace(0, 1, PT)[None]; c = VU.kleur(P[i], k, {**A["stof"], **A["lagen"][naam].get("stof", {})})
        n = hn[[boom.find(p)[1] for p in q[:, 0]]]; t = np.gradient(q, axis=1); t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-9; z = np.cross(t, n[:, None]); z /= np.linalg.norm(z, axis=2, keepdims=True) + 1e-6; h = np.cross(z, t); d = r.uniform(-.6, .6, (len(i), 1, 1)); z = z * np.cos(d) + h * np.sin(d); w = breed * np.clip(L[i] / np.median(L), .35, 1.6)[:, None, None] * r.uniform(.7, 1.3, (len(i), 1, 1)) * .5
        X.append(np.stack([q - z * w, q + z * w], 2)); C.append(np.repeat(c[:, :, None], 2, 2)); v = r.integers(0, VAKKEN, len(i))[:, None]; U.append(np.stack([np.stack([(v + s) / VAKKEN + 0 * k, 0 * v + k], -1) for s in (.02, .98)], 2))
    X, C, U = (np.concatenate(q) for q in (X, C, U)); LG = VU.lijflicht(X[:, :, 0].reshape(-1, 3), X[:, PT // 2, 0]); C = np.sqrt(np.clip(C * np.clip(LG * A["diepte"]["lijf"], .1, 1)[:, None, None, None] * np.linspace(.45, 1, PT)[None, :, None, None], 0, 1)); m = len(X); b = (np.arange(m)[:, None] * PT + np.arange(PT - 1)[None]).ravel() * 2; F = np.stack([b, b + 1, b + 3, b + 2], 1); X, C, U = X.reshape(-1, 3), C.reshape(-1, 3), U.reshape(-1, 2)
    st = Usd.Stage.CreateNew(str(uit / "kaarten.usdc")); UsdGeom.SetStageUpAxis(st, UsdGeom.Tokens.z); UsdGeom.SetStageMetersPerUnit(st, 1.); g = UsdGeom.Mesh.Define(st, "/kaarten"); st.SetDefaultPrim(g.GetPrim()); f3 = lambda a: Vt.Vec3fArray.FromNumpy(np.ascontiguousarray(a, np.float32)); g.CreatePointsAttr(f3(X)); g.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(F), 4, np.int32))); g.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(F.astype(np.int32).ravel())); g.CreateSubdivisionSchemeAttr("none"); g.CreateDoubleSidedAttr(True)
    pv = UsdGeom.PrimvarsAPI(g); T = Sdf.ValueTypeNames; pv.CreatePrimvar("st", T.TexCoord2fArray, "vertex").Set(Vt.Vec2fArray.FromNumpy(np.ascontiguousarray(U, np.float32))); c = g.CreateDisplayColorPrimvar("vertex"); c.Set(f3(C)); mat = UsdShade.Material.Define(st, "/kaarten/kaart"); UsdShade.MaterialBindingAPI.Apply(g.GetPrim()).Bind(mat); st.GetRootLayer().Save(); (uit / "kaarten.json").write_text(json.dumps(dict(kaarten=m, driehoeken=len(F) * 2, min=X.min(0).round(4).tolist(), max=X.max(0).round(4).tolist())), encoding="utf8"); print("KLAAR", m, "kaarten", len(F) * 2, "driehoeken")


main()
