"""Overdracht van een volledige vacht, deel 2 (Blender als rekenmachine): haren kiezen, kleuren en als USD-groom schrijven.

blender -b --factory-startup --python-exit-code 1 -P tools/unreal/vacht_usd.py -- BRONMAP UIT.usdc profiel.json AANTAL [VACHTVELD.npz]

Met VACHTVELD (tools/rig/vachtveld.py) komen de haren in de ruststand van een rig te staan.

Kiezen is geen gelijkmatige verdunning:
  - de haren staan op volgorde van hun wortelplek, daaruit gaat een vaste stap: elke plek houdt zijn eigen dichtheid en elke lok een paar haren
  - langere haren wegen zwaarder (lang), plekken die je van dichtbij bekijkt krijgen meer en fijnere haren (aandacht)
  - korte lagen met "open" gaan vooral naar plekken waar de lange vacht dun is; onder een dikke vacht zie je ze toch niet
  - wat er aan haren wegvalt komt terug als dikte, tot het opgegeven deel van het haaroppervlak (dekking) en nooit dikker dan dikst_mm bij 100.000 haren (x wortel van 100.000/N)
De kleur rekent dezelfde lichtopname uit als tools/vacht/stof.py en zet die om naar de kleur die Unreal daar weer uit terugrekent.
"helder" maakt een dunnere vacht iets lichter: daar kaatst minder licht tussen de haren. Zo blijft de kleur gelijk bij wisselen van stand.
Een laag met een eigen "aandacht" legt zijn haren ergens anders dan de rest: zo krijgt het gezicht fijn dons zonder meer haren in totaal. Haren met straal 0 vallen weg.
Per haar gaan mee: kleur, breedte en diepte per punt. Diepte (groom_ao) = licht tussen de haren x licht op lichaamsschaal.
Unreal 5.9 negeert groom_root_uv en groom_roughness uit USD; alleen kleur, breedte en AO komen aan.
"""
import json, sys, time
from pathlib import Path
import numpy as np
from pxr import Usd, UsdGeom, Sdf, Vt, Gf


def zacht(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def volgorde(W, cel=.008):
    """Z-kromme over de wortels: buren in de ruimte zijn buren in de rij."""
    q = np.clip((W - W.min(0)) / cel, 0, 1023).astype(np.uint64)
    def spreid(x):
        for s, m in ((16, 0x030000FF), (8, 0x0300F00F), (4, 0x030C30C3), (2, 0x09249249)): x = (x | (x << np.uint64(s))) & np.uint64(m)
        return x
    return np.argsort(spreid(q[:, 0]) | spreid(q[:, 1]) << np.uint64(1) | spreid(q[:, 2]) << np.uint64(2), kind="stable")


def bedekking(bron, namen, cel=.05):
    """Hoeveel haaroppervlak van de lange lagen er per blokje van 5 cm omheen hangt. Geeft een functie die per wortel vertelt hoe open de plek is (1 = normaal bedekt, hoger = dunner)."""
    T = {}; pt, op = [], []
    for n in namen: X = np.load(bron / f"{n}_X.npy", mmap_mode="r")[::4]; r = np.load(bron / f"{n}_r.npy", mmap_mode="r")[::4]; X = np.asarray(X); l = np.linalg.norm(np.diff(X, axis=1), axis=2); pt.append((.5 * (X[:, 1:] + X[:, :-1])).reshape(-1, 3)); op.append((l * (r[:, 1:] + r[:, :-1]) * 4).ravel())
    pt, op = np.concatenate(pt), np.concatenate(op); lo = pt.min(0) - 4 * cel; vorm = np.ceil((pt.max(0) - lo) / cel).astype(int) + 5; G = np.zeros(vorm, np.float32); np.add.at(G, tuple(((pt - lo) / cel).astype(int).T), op)
    for a in range(3): G = .5 * G + .25 * (np.roll(G, 1, a) + np.roll(G, -1, a))
    def open_(W): i = np.clip(((W - lo) / cel).astype(int), 0, vorm - 1); g = G[tuple(i.T)]; return np.clip(np.median(g) / np.maximum(g, 1e-9), .25, 8.)
    return open_


def kies(W, L, n, lang, plekken, rng, dun=None):
    """Geeft de gekozen rijnummers en per gekozen haar hoeveel fijner hij mag zijn."""
    f = np.ones(len(W), np.float32)
    for (*c, straal, sterk) in plekken: f = np.maximum(f, 1 + (sterk - 1) * (1 - zacht(np.linalg.norm(W - np.array(c), axis=1), straal * .5, straal)))
    w = f * np.clip(L / np.median(L), .3, 3) ** lang * (1. if dun is None else dun); o = volgorde(W); n = min(n, len(W)); p = w[o] / w.sum() * n
    for _ in range(12):                    # niemand kan vaker dan een keer gekozen worden
        vol = p >= 1; p[vol] = 1; rest = n - vol.sum(); p[~vol] *= rest / max(p[~vol].sum(), 1e-9)
    c = np.floor(np.cumsum(p.astype(np.float64)) + rng.random()); i = o[np.diff(c, prepend=0. if c[0] < 1 else c[0] - 1) > 0]; return i, f[i] ** -.5          # meer haren en fijner, samen toch dichter: daar kijk je van dichtbij


def glad(x, n):
    """Kroeshaar is in Blender een vloeiende kromme; Unreal trekt rechte stukjes. Even gladstrijken voorkomt zichtbare knikken."""
    for _ in range(n): x[:, 1:-1] = .5 * x[:, 1:-1] + .25 * (x[:, :-2] + x[:, 2:])
    return x


def deel(X, k):
    q = np.linspace(0, X.shape[1] - 1, k); i = np.minimum(q.astype(int), X.shape[1] - 2); f = (q - i).astype(np.float32); return X[:, i] * (1 - f if X.ndim == 2 else (1 - f)[None, :, None]) + X[:, i + 1] * (f if X.ndim == 2 else f[None, :, None])


def lijflicht(X, W, cel=.08, grond=.45, stralen=96, ver=3.2):
    """Licht op lichaamsschaal per plek: deel van de hemel dat vrij is, gezien door een blokmodel van het dier. Stralen omlaag zien de grond en tellen voor 'grond'."""
    lo = X.min(0) - cel * 3; vorm = np.ceil((X.max(0) - lo) / cel).astype(int) + 4; i = ((X - lo) / cel).astype(int); T = np.zeros(vorm, np.int32); np.add.at(T, tuple(i.T), 1); V = T > np.percentile(T[T > 0], 15)
    k = np.arange(stralen) + .5; z = 1 - 2 * k / stralen; f = np.pi * (1 + 5 ** .5) * k; D = np.stack([np.cos(f) * np.sqrt(1 - z * z), np.sin(f) * np.sqrt(1 - z * z), z], 1); C = np.argwhere(T > 0); L = np.zeros(len(C))
    for d in D:
        vrij = np.ones(len(C), bool)
        for t in np.arange(2., ver / cel, 1.):
            q = np.floor(C + .5 + d * t).astype(int); m = ((q >= 0) & (q < vorm)).all(1) & vrij; vrij[m] &= ~V[tuple(q[m].T)]
        L += vrij * (1. if d[2] > 0 else grond)
    S, N = np.zeros(vorm), np.zeros(vorm); S[tuple(C.T)] = L / stralen; N[tuple(C.T)] = 1
    for _ in range(3):
        for as_ in range(3): S, N = (.5 * q + .25 * (np.roll(q, 1, as_) + np.roll(q, -1, as_)) for q in (S, N))
    G = S / np.maximum(N, 1e-9); g = (W - lo) / cel - .5; b = np.floor(g).astype(int); h = g - b; return sum(np.prod(np.where(np.array(e), h, 1 - h), -1) * G[tuple((b + np.array(e)).T)] for e in np.ndindex(2, 2, 2))


POLY = lambda b: 5.969 - .215 * b + 2.532 * b ** 2 - 10.73 * b ** 3 + 5.574 * b ** 4 + .245 * b ** 5


def kleur(P, k, s):
    """Lichtopname per punt volgens stof.py, daarna de kleur C waarvoor Unreal (radiale ruwheid .3) dezelfde opname vindt."""
    pig, rood, toe, stof = (P[:, i:i + 1] for i in range(4)); p = pig * (s["wortel"] + (s["punt"] - s["wortel"]) * zacht(k, 0, .75)) * (1 - s["verweer"] * zacht(k, .72, 1.) * toe); q = -np.log(np.maximum(1 - p, .001)); z, r = np.array(s["zwart"]), np.array(s["rood"]); C = np.exp(-np.sqrt(q[..., None] * (z + (r - z) * rood[..., None])) * POLY(.3)); f = (stof * s["stof"] * (.25 + .75 * zacht(k, .1, 1.)))[..., None]; return C * (1 - f) + np.array(s["stofkleur"]) * f


def main():
    bron, uit, prof, N, *veld = sys.argv[sys.argv.index("--") + 1:]; bron, uit, N = Path(bron), Path(uit).resolve(), int(N); A = json.loads(Path(prof).read_text(encoding="utf8"))["vacht"]; rng = np.random.default_rng(A["zaad"]); t0 = time.time(); G = np.load(bron / "licht.npz"); GL, lo, cel = G["L"], G["lo"], float(G["cel"]); hoe = bedekking(bron, A["lang_lagen"]) if A.get("lang_lagen") else None
    Xs, Rs, Cs, As, Ks, UV, feit = [], [], [], [], [], [], {}; opp = 0.
    for j, (naam, l) in enumerate(A["lagen"].items()):
        X = np.load(bron / f"{naam}_X.npy", mmap_mode="r"); r = np.load(bron / f"{naam}_r.npy", mmap_mode="r"); P = np.load(bron / f"{naam}_P.npy"); s = slice(None); L = np.linalg.norm(np.diff(X, axis=1), axis=2).sum(1); D = float((np.linalg.norm(np.diff(X, axis=1), axis=2) * (r[:, 1:] + r[:, :-1])).sum())
        i, fijn = kies(np.asarray(X[:, 0]), L, round(N * l["deel"]), l.get("lang", A["lang"]), l.get("aandacht", A["aandacht"]), rng, (np.asarray(r).max(1) > 0) * (hoe(np.asarray(X[:, 0])) ** l["open"] if hoe and l.get("open") else 1.)); i, o = np.sort(i), np.argsort(i); fijn = fijn[o]; x = deel(np.asarray(X[i]), l["punten"]); x = glad(x, l.get("glad", 0)); q = deel(np.asarray(r[i]), l["punten"]) * fijn[:, None]; d = float((np.linalg.norm(np.diff(x, axis=1), axis=2) * (q[:, 1:] + q[:, :-1])).sum()); f = min(D * l.get("dekking", A["dekking"]) / d, A["dikst_mm"] * l.get("dikst", 1.) * (1e5 / N) ** .5 / 2e3 / float(np.median(q[:, :l["punten"] // 2].max(1)))); q *= f; opp += d * f
        k = np.linspace(0, 1, l["punten"])[None]; c = kleur(P[i], k, {**A["stof"], **l.get("stof", {})}); g = np.clip(((x - lo) / cel - .5), 0, np.array(GL.shape) - 1.001); b = g.astype(int); h = g - b; a = np.zeros(x.shape[:2], np.float32)
        for e in np.ndindex(2, 2, 2): w = np.prod(np.where(np.array(e), h, 1 - h), -1); a += w * GL[tuple((b + np.array(e)).reshape(-1, 3).T)].reshape(a.shape)
        Xs.append(x.reshape(-1, 3)); Rs.append(q.ravel()); Cs.append(c.reshape(-1, 3)); As.append(a.ravel()); Ks.append(np.full(len(i), l["punten"], np.int32)); UV.append(np.stack([np.full(len(i), (j + .5) / 4), np.clip(P[i, 3], 0, .99)], 1)); feit[naam] = dict(haren=len(i), dikte_mm=round(float(q[:, 0].mean() * 2e3), 3), factor=round(f, 2), hemellicht=[round(float(v), 3) for v in np.percentile(a, [5, 50, 95])], kleur_wortel=c[:, 0].mean(0).round(4).tolist(), kleur_punt=c[:, -1].mean(0).round(4).tolist()); print("LAAG", naam, feit[naam], flush=True)
    X, R, C, AO, K, UV = (np.concatenate(v) for v in (Xs, Rs, Cs, As, Ks, UV)); C = np.clip(C * A.get("helder", {}).get(str(N), 1.), 0, 1); e = np.cumsum(K) - 1; LG = lijflicht(X, X[e - K // 2]); d = A["diepte"]; AO = np.clip(AO * d["fijn"], 0, 1) ** d["fijn_macht"] * np.repeat(np.clip(LG * d["lijf"], 0, 1) ** d["lijf_macht"], K)
    if veld:          # pas na kleur en licht: die horen bij de stand waarin de vacht is gebakken
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig")); from vachtveld import Veld, aan_lok
        W = Veld(veld[0]); o = 0; aan_lok(W, Xs, Rs, [int(k[0]) for k in Ks]); X, R = np.concatenate(Xs), np.concatenate(Rs)
        for x in Xs: n = len(x); p = K[np.searchsorted(np.cumsum(K), o, "right")]; X[o:o + n] = W(x.reshape(-1, p, 3)).reshape(-1, 3); o += n
    assert np.isfinite(AO).all(); print("DIEPTE", np.percentile(AO, [2, 25, 50, 75, 98]).round(3)); st = Usd.Stage.CreateNew(str(uit)); UsdGeom.SetStageUpAxis(st, UsdGeom.Tokens.z); UsdGeom.SetStageMetersPerUnit(st, 1.); g = UsdGeom.BasisCurves.Define(st, "/vacht"); st.SetDefaultPrim(g.GetPrim()); g.GetPrim().AddAppliedSchema("GroomAPI"); g.CreateTypeAttr("linear")
    v3 = lambda a: Vt.Vec3fArray.FromNumpy(np.ascontiguousarray(a, np.float32)); g.CreatePointsAttr(v3(X)); g.CreateCurveVertexCountsAttr(Vt.IntArray.FromNumpy(K)); g.CreateWidthsAttr(Vt.FloatArray.FromNumpy((R * 2).astype(np.float32))); g.SetWidthsInterpolation("vertex"); g.CreateExtentAttr([Gf.Vec3f(*map(float, X.min(0))), Gf.Vec3f(*map(float, X.max(0)))])
    pv = UsdGeom.PrimvarsAPI(g); T = Sdf.ValueTypeNames; pv.CreatePrimvar("groom_color", T.Float3Array, "vertex").Set(v3(C)); pv.CreatePrimvar("groom_ao", T.FloatArray, "vertex").Set(Vt.FloatArray.FromNumpy(AO.astype(np.float32))); pv.CreatePrimvar("groom_root_uv", T.Float2Array, "uniform").Set(Vt.Vec2fArray.FromNumpy(np.ascontiguousarray(UV, np.float32))); st.GetRootLayer().Save()
    J = dict(haren=int(len(K)), punten=int(len(X)), dekking=A["dekking"], dekking_m2=round(opp, 1), min=X.min(0).round(4).tolist(), max=X.max(0).round(4).tolist(), lagen=feit); uit.with_suffix(".json").write_text(json.dumps(J, indent=1), encoding="utf8"); print("KLAAR", J["haren"], J["punten"], round(time.time() - t0), "s", uit.stat().st_size // 10 ** 6, "MB")


if __name__ == "__main__": main()
