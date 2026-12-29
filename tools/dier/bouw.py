"""Bouwt de afgewerkte mammoet op uit v007 (geometrie), het rimpelveld en de stoffen. Bestaande bestanden blijven ongemoeid.

blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/dier/bouw.py -- UIT.blend cache/basis.npz cache/3b/lijf.npz models/local/huidkaart-v009
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import stoffen as st
from materiaal import simpel
from velden import een, ribben, s01

MASKERS = (("slurf", "oog", "kas"), ("oor", "voorhoofd", "punt"), ("lidrand", "boven", "traan"), ("kraag", "zool", "oksel"), ("gewricht", "voet", "kop"), ("rug", "buik", "nek"))
OOGSTRAAL, IRIS, PUPIL, BOL = 32.5, 17.5, 5.2, 28.0      # mm; BOL is de krommingsstraal van het hoornvlies

a = sys.argv[sys.argv.index("--") + 1:]; uit = Path(a[0]).resolve(); kp = Path(a[3]).resolve()
if uit.exists(): raise SystemExit("Bestaat al: %s" % uit)
B = np.load(a[1]); D = np.load(a[2]); U = np.load(Path(a[2]).with_name("huiduv.npy")); F = B["F"]; S = {"rust": D["W"].astype(float), "slurf": D["W_slurf"].astype(float), "oog": D["W_oog"].astype(float)}; n = len(S["rust"]); sc = bpy.context.scene; rap = {}
KIJK = {"L": een(np.array((-.34, -.94, -.075))), "R": een(np.array((-.29, .955, -.055)))}      # links en rechts verschillen een paar graden
CEN = {k: B["oog." + k].astype(float) for k in "LR"}
S["rust"] = np.where((np.linalg.norm(S["rust"] - CEN["R"], axis=1) < .12)[:, None], S["rust"] + .055 * (S["oog"] - S["rust"]), S["rust"])      # rechter ooglid hangt een fractie lager


def kruisingen(V, vl):
    """Aantal paren vlakken dat elkaar doorsnijdt zonder een punt te delen."""
    f = F[vl]; t = BVHTree.FromPolygons([tuple(p) for p in V.tolist()], f.tolist()); return len({(min(p), max(p)) for p in t.overlap(t) if p[0] != p[1] and not set(f[p[0]]) & set(f[p[1]])})


def lidcorrectie(k):
    """Gesloten stand: leden glijden buiten het hoornvlies langs en raken elkaar op één lijn. Maakt ook de tussenvorm voor halverwege."""
    c = CEN[k]; z = KIJK[k]; x = een(np.cross([0, 0, 1.], z)); y = np.cross(z, x); R0, R1 = S["rust"] - c, S["oog"] - c; bij = (np.linalg.norm(R0, axis=1) < .075) & (np.linalg.norm(R1 - R0, axis=1) > 2e-5); idx = np.flatnonzero(bij); vl = np.flatnonzero(bij[F].any(1)); voor = kruisingen(S["oog"], vl), int((np.linalg.norm(R1[idx], axis=1) < .0339).sum())
    hoek = lambda P: (np.arctan2(P @ x, P @ z), np.arctan2(P @ y, np.hypot(P @ x, P @ z))); az0, el0 = hoek(R0); az, el = hoek(R1); r = np.linalg.norm(R1, axis=1); bo = np.flatnonzero(B["g_lid_boven." + k] > .5); on = np.flatnonzero(B["g_lid_onder." + k] > .5); bak = np.linspace(np.quantile(az[bo], .01), np.quantile(az[bo], .99), 34); br = bak[1] - bak[0]

    def rand(id_, az_, el_, onder):
        v = np.array([np.quantile(el_[id_][np.abs(az_[id_] - b) < br], .04 if onder else .96) if (np.abs(az_[id_] - b) < br).any() else np.nan for b in bak]); m = ~np.isnan(v); v = np.interp(bak, bak[m], v[m])
        for _ in range(3): v = np.convolve(np.pad(v, 1, "edge"), [.25, .5, .25], "valid")
        return v
    B1, O1 = rand(bo, az, el, True), rand(on, az, el, False); B0, O0 = rand(bo, az0, el0, True), rand(on, az0, el0, False); lijn = .35 * B1 + .65 * O1; boven = el0[idx] > np.interp(az0[idx], bak, (B0 + O0) / 2); spleet = np.radians(.35); ml, mb, mo = (np.interp(az[idx], bak, q) for q in (lijn, B1, O1)); buiten = 1 - s01(np.abs(az[idx] - np.clip(az[idx], bak[0], bak[-1])), 0, .10)
    schuif = np.where(boven, ml + spleet - mb, ml - spleet - mo) * buiten; val = np.exp(-(np.maximum(np.where(boven, el[idx] - mb, mo - el[idx]), 0) / np.radians(13)) ** 2); e2 = el[idx] + schuif * val; kant = np.where(boven, np.maximum(e2, ml + spleet * .5), np.minimum(e2, ml - spleet * .5)); e2 = e2 + (kant - e2) * buiten
    lo, hi = .0348, .0400; rr = r[idx]; m0 = min(rr.min(), .0318); r2 = np.where(rr < hi, lo + (rr - m0) * (hi - lo) / (hi - m0), rr); richt = np.cos(e2)[:, None] * (np.cos(az[idx])[:, None] * z + np.sin(az[idx])[:, None] * x) + np.sin(e2)[:, None] * y; nieuw = richt * r2[:, None]
    # verschuiving uitsmeren over de omliggende huid, zodat er in de ooghoeken geen scheurtjes ontstaan
    dv = np.zeros((n, 3)); dv[idx] = nieuw - R1[idx]; vastl = (np.maximum(B["g_lid_boven." + k], B["g_lid_onder." + k]) > .5) & bij; ei, ej = RIB; m = bij[ei] | bij[ej]; ei, ej = ei[m], ej[m]; gr = np.maximum(np.bincount(np.r_[ei, ej], minlength=n), 1)[:, None]; kern = np.where(vastl, .25, 1.)[:, None] * bij[:, None]
    for _ in range(24): som = np.stack([np.bincount(ei, dv[ej, q], n) + np.bincount(ej, dv[ei, q], n) for q in range(3)], -1); dv = dv + kern * .6 * (som / gr - dv)
    nieuw = R1[idx] + dv[idx]; rn = np.linalg.norm(nieuw, axis=1); r2 = np.maximum(rn, np.minimum(r2, .0349)); S["oog"][idx] = c + nieuw * (r2 / rn)[:, None]
    half = .5 * (S["rust"][idx] + S["oog"][idx]) - c; rh = np.linalg.norm(half, axis=1); doel = .5 * (np.linalg.norm(R0[idx], axis=1) + r2); S["half"][idx] += half * (np.maximum(doel, rh) / rh - 1)[:, None]; tussen = {}
    for t in (.25, .5, .75, 1.): P = S["rust"] + t * (S["oog"] - S["rust"]) + 4 * t * (1 - t) * (S["half"] - S["rust"]); q = np.linalg.norm(P[idx] - c, axis=1); tussen[str(t)] = dict(doorsnijdend=kruisingen(P, vl), in_oog=int((q < .0327).sum()), kleinste_mm=round(1000 * q.min(), 2))
    rap["knipperen_" + k] = dict(voor_doorsnijdend=voor[0], voor_binnen_hoornvlies=voor[1], rust=kruisingen(S["rust"], vl), na=tussen); print("LID", k, rap["knipperen_" + k])


RIB = ribben(F); S["half"] = S["rust"].copy(); [lidcorrectie(k) for k in "LR"]


def sleutels(o, stand):
    """Houdingen als shape keys. 'oog_half' volgt vanzelf uit 'oog', zodat het lid over de oogbol glijdt in plaats van erdoorheen."""
    o.shape_key_add(name="rust")
    for k in ("slurf", "oog", "half"): s = o.shape_key_add(name="oog_half" if k == "half" else k); s.data.foreach_set("co", stand[k].astype(np.float32).ravel()); s.value = 0
    d = o.data.shape_keys.key_blocks["oog_half"].driver_add("value").driver; d.type = "SCRIPTED"; v = d.variables.new(); v.name = "t"; v.type = "SINGLE_PROP"; v.targets[0].id_type = "KEY"; v.targets[0].id = o.data.shape_keys; v.targets[0].data_path = 'key_blocks["oog"].value'; d.expression = "4*t*(1-t)"


def zet(d, k, w): v = w.ndim > 1; d.attributes.new(k, "FLOAT_VECTOR" if v else "FLOAT", "POINT").data.foreach_set("vector" if v else "value", w.astype(np.float32).ravel())


def fijn(o): s = o.modifiers.new("fijn", "SUBSURF"); s.levels = 0; s.render_levels = 1; s.use_adaptive_subdivision = True; s.adaptive_pixel_size = 1.


def lees(d): V = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", V); return V.reshape(-1, 3).astype(float)


# huid
kaart = bpy.data.images.load(str(kp) + ".1001.exr"); kaart.source = "TILED"; kaart.filepath = ("//" + kp.name if kp.parent == uit.parent else str(kp)) + ".<UDIM>.exr"
if 1002 not in [t.number for t in kaart.tiles]: kaart.tiles.new(1002)
kaart.name = "huidkaart"; kaart.colorspace_settings.name = "Non-Color"; kaart.alpha_mode = "CHANNEL_PACKED"
W = S["rust"]; d = bpy.data.meshes.new("huid"); d.vertices.add(n); d.vertices.foreach_set("co", W.astype(np.float32).ravel()); d.loops.add(F.size); d.loops.foreach_set("vertex_index", F.ravel()); d.polygons.add(len(F)); d.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 4); d.update(calc_edges=True); d.uv_layers.new(name="HuidUV").data.foreach_set("uv", U.astype(np.float32).ravel()); zet(d, "rust", W)
for i, m in enumerate(MASKERS): zet(d, "m%d" % (i + 1), np.stack([D[k] for k in m], -1))
o = bpy.data.objects.new("huid", d); sc.collection.objects.link(o); sleutels(o, S); d.materials.append(st.stof("mammoet_huid", st.huid(kaart))); d.materials.append(simpel("slijmvlies", None, None, lambda N: (N.meng(N.ruis(N.v("MULTIPLY", N.attr("rust", "Vector"), (1000,) * 3), 14, 4), (.105, .052, .042), (.050, .030, .026)), .34, dict(Coat_Weight=.5, Coat_Roughness=.12))))
fm = W[F].mean(1); kaslip = (fm[:, 0] < -1.80) & (fm[:, 2] > 1.75) & (fm[:, 2] < 2.42) & (np.abs(fm[:, 1]) > .06) & (B["g_deel_mond"][F].max(1) < .5); d.polygons.foreach_set("material_index", ((B["mat"] == 1) & ~kaslip).astype(np.int32)); d.shade_smooth(); fijn(o); huidboom = BVHTree.FromPolygons([tuple(p) for p in W.tolist()], F.tolist())
afst = lambda V: np.array([(lambda q: 1. if q is None else q)(huidboom.find_nearest(Vector(p))[3]) for p in V])


# ogen
def draai(profiel, seg=160):
    """Draaivlak rond Z uit punten (straal, hoogte) in mm."""
    h = np.arange(seg) * 2 * np.pi / seg; V = np.concatenate([np.stack([r * np.cos(h), r * np.sin(h), np.full(seg, z)], -1) for r, z in profiel]) / 1000; f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(profiel) - 1) for j in range(seg)]; return V, f


def maak(naam, V, f, mat, wereld=None): d = bpy.data.meshes.new(naam); d.from_pydata(V.tolist(), [], f); d.shade_smooth(); d.materials.append(mat); o = bpy.data.objects.new(naam, d); sc.collection.objects.link(o); o.matrix_world = wereld or Matrix(); return o


R = OOGSTRAAL; limb = IRIS + .9; zl = np.sqrt(R * R - limb * limb); g_oog, g_vocht = st.oogbol(), st.vocht(); hoornv = st.vochtstof("hoornvlies", g_vocht); film = st.vochtstof("traanfilm", g_vocht, Brekingsindex=1.336, Ruwheid=.01, Onregelmatig=1.6); vliesstof = simpel("bindvlies", None, None, lambda N: (N.meng(N.ruis(N.v("MULTIPLY", N.knoop("TexCoord", 3), (1000,) * 3), 5, 5), (.082, .038, .031), (.030, .019, .016)), .30, dict(Coat_Weight=.8, Coat_Roughness=.06))); wimperstof = simpel("wimper", (.018, .012, .009), .38)
for k in "LR":
    bpy.data.objects.remove(bpy.data.objects["oog." + k]); wereld = Matrix.Translation(Vector(CEN[k])) @ Vector(KIJK[k]).to_track_quat("Z", "Y").to_matrix().to_4x4()
    pr = [(R * np.sin(h), R * np.cos(h)) for h in np.linspace(np.pi - .02, np.arcsin(limb / R), 60)] + [(IRIS + .3, zl - .25), (IRIS, zl - .9)] + [(PUPIL + (IRIS - PUPIL) * t, zl - .9 - 1.0 * (1 - t) ** 1.5 + .25 * np.exp(-((t - .3) / .12) ** 2)) for t in np.linspace(.97, 0, 40)] + [(PUPIL * .97, zl - 2.3), (PUPIL * .9, zl - 5), (.01, zl - 5)]
    V, f = draai(pr); r = np.hypot(V[:, 0], V[:, 1]) * 1000; h = np.arctan2(V[:, 1], V[:, 0]); rek = 1 + (.020 * np.cos(2 * h + (.4 if k == "L" else 1.3)) + .012 * np.cos(5 * h + 1) + .008 * np.sin(9 * h)) * s01(-r, -IRIS, -PUPIL); V[:, :2] *= rek[:, None]      # pupil is niet volmaakt rond
    maak("oog." + k, V, f, st.stof("oog_" + k, g_oog, Zaad=3. if k == "L" else 41., Iris_straal_mm=IRIS, Pupil_straal_mm=PUPIL), wereld)
    zc = zl + .16 - np.sqrt(BOL ** 2 - limb ** 2); ph = [(r_, zc + np.sqrt(BOL ** 2 - r_ * r_)) for r_ in np.linspace(.01, limb - 1.2, 40)]; pb = [((R + .16) * np.sin(h), (R + .16) * np.cos(h)) for h in np.linspace(np.arcsin((limb + 1.4) / R), np.arcsin((limb + 5.5) / R), 14)]; pb = [(r_ * (1 - .010 * (i_ / 13) ** 2), z_ * (1 - .010 * (i_ / 13) ** 2)) for i_, (r_, z_) in enumerate(pb)]; q0, q1 = np.array(ph[-1]), np.array(pb[0]); ph += [tuple(q0 * (1 - t) + q1 * t + np.array([0, .10 * np.sin(np.pi * t)])) for t in (.2, .4, .6, .8)]; V, f = draai((ph + pb)[::-1]); maak("hoornvlies." + k, V, f, hoornv, wereld); rap["hoornvlies_top_mm"] = round(float(zc + BOL), 2)
    # randlus van de oogopening, daarna traanfilm en wimpers die elke houding volgen
    c = CEN[k]; g = KIJK[k]; x = een(np.cross([0, 0, 1.], g)); y = np.cross(g, x); id_ = np.flatnonzero((B["g_lid_boven." + k] + B["g_lid_onder." + k]) > .3); P = S["rust"][id_] - c; px, py = P @ x, P @ y; mx, my = (px.min() + px.max()) / 2, (py.min() + py.max()) / 2; hx, hy = (px.max() - px.min()) / 2, (py.max() - py.min()) / 2; h = np.arctan2((py - my) / hy, (px - mx) / hx); rr = np.hypot((px - mx) / hx, (py - my) / hy); L = 120; hoek = np.linspace(-np.pi, np.pi, L, endpoint=False); lus = []
    for b in hoek: z = np.flatnonzero(np.abs((h - b + np.pi) % (2 * np.pi) - np.pi) < .07); lus.append(id_[z[rr[z].argmin()]] if len(z) else lus[-1])
    lus = np.array(lus); onder = s01(-np.sin(hoek), -.3, .5); standen = {}; vlies = {}
    for s in S:
        ri = een((S["rust"] if s == "slurf" else S[s])[lus] - c)
        for _ in range(4): ri = een(.5 * ri + .25 * (np.roll(ri, 1, 0) + np.roll(ri, -1, 0)))
        p = S["rust" if s == "slurf" else s][lus] - c
        for _ in range(1): p = .5 * p + .25 * (np.roll(p, 1, 0) + np.roll(p, -1, 0))
        gat = np.linalg.norm(p, axis=1) * 1000 - R; gat0 = gat if s == "rust" else gat0; naar = een(g - (ri @ g)[:, None] * ri); ang = np.radians(2 + 21 * s01(gat0, 1.8, 4.8))
        for _ in range(6): ang = .5 * ang + .25 * (np.roll(ang, 1) + np.roll(ang, -1))
        if s == "rust": print("OOGHOEK", k, np.round(np.percentile(gat, [0, 50, 90, 100]), 1))
        buit = ri; ri = een(np.cos(ang)[:, None] * ri + np.sin(ang)[:, None] * naar); vlies[s] = np.concatenate([c + een(buit * (1 - t) + ri * t) * ((R - .25 + (gat + .25) * (1 - t) ** 2.2) / 1000)[:, None] for t in np.linspace(-.22, 1.1, 12)])      # bindvlies tussen lidrand en oogbol
        mc = een(ri.mean(0)); rad = een(ri - (ri @ mc)[:, None] * mc); hart = c + ri * ((R + .30 + .25 * onder) / 1000)[:, None]; w = (.00055 + .00075 * onder)[:, None]; standen[s] = np.concatenate([hart + w * (np.cos(q) * rad * 1.5 + np.sin(q) * ri * .8) for q in np.arange(10) * 2 * np.pi / 10])
    f = [(i * L + j, i * L + (j + 1) % L, (i + 1) * L + (j + 1) % L, (i + 1) * L + j) for i in range(11) for j in range(L)]; sleutels(maak("bindvlies." + k, vlies["rust"], f, vliesstof), vlies)
    f = [(i * L + j, i * L + (j + 1) % L, ((i + 1) % 10) * L + (j + 1) % L, ((i + 1) % 10) * L + j) for i in range(10) for j in range(L)]; sleutels(maak("traanfilm." + k, standen["rust"], f, film), standen)
    rng = np.random.default_rng(7 if k == "L" else 19); bov = np.flatnonzero(np.sin(hoek) > .12); ond = np.flatnonzero(np.sin(hoek) < -.35); kies = np.r_[rng.choice(bov, 170), rng.choice(ond, 60)]; m = len(kies); isb = np.arange(m) < 170; lang = np.where(isb, rng.uniform(.015, .042, m), rng.uniform(.006, .016, m)); sp = rng.normal(0, .13, (m, 3)); zij = np.sign(c[1]); tt = np.linspace(0, 1, 9); dik = rng.uniform(.00013, .00027, m)[:, None, None]; jit = rng.normal(0, .0006, (m, 3)); standen = {}
    for s in S:
        p = S["rust" if s == "half" else s][lus[kies]] + jit; uitw = een(p - c); p = p + uitw * .0010; op = np.where(isb, 1., -.6)[:, None]; d0 = een(uitw + np.array([-.20, .25 * zij, 0]) + op * np.array([0, 0, -.22]) * (1.6 if s == "oog" else 1) + sp); krom = np.where(isb, 1., .5)[:, None, None] * np.array([-.04, .14 * zij, -.55 if s == "oog" else -.40]); X = p[:, None] + lang[:, None, None] * (tt[None, :, None] * d0[:, None] + (tt ** 2)[None, :, None] * krom); ax = een(np.cross(d0, [0, 0, 1.])); ay = np.cross(d0, ax); ww = dik * (1 - .88 * tt)[None, :, None]
        if s == "half": X = X + (S["half"] - S["rust"])[lus[kies]][:, None]
        standen[s] = np.stack([X + ww * (np.cos(q) * ax + np.sin(q) * ay)[:, None] for q in (0, 2.094, 4.189)], 2).reshape(-1, 3)
    f = [(i * 27 + j * 3 + q, i * 27 + j * 3 + (q + 1) % 3, i * 27 + j * 3 + 3 + (q + 1) % 3, i * 27 + j * 3 + 3 + q) for i in range(m) for j in range(8) for q in range(3)]; sleutels(maak("wimpers." + k, standen["rust"], f, wimperstof), standen)

def dicht(o, n=2):
    """Verfijnt een klein onderdeel vast in de mesh, zodat vuil- en slijtageranden scherp genoeg zijn."""
    o.modifiers.clear(); q = o.modifiers.new("dicht", "SUBSURF"); q.levels = n; bpy.context.view_layer.update(); d = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = d; return d


# ivoor
iv = st.stof("mammoet_ivoor", st.ivoor())
for k in "LR":
    t = bpy.data.objects["slagtand." + k]; d = dicht(t); V = lees(d); uv = np.empty(len(d.loops) * 2, np.float32); d.uv_layers[0].data.foreach_get("uv", uv); li = np.empty(len(d.loops), np.int32); d.loops.foreach_get("vertex_index", li); u = np.zeros((len(V), 2)); u[li] = uv.reshape(-1, 2); v = (u[:, 1] - .02) / .96; bak = np.clip((v * 60).astype(int), 0, 59); mid = np.array([V[bak == b].mean(0) if (bak == b).any() else [np.nan] * 3 for b in range(60)]); ok = ~np.isnan(mid[:, 0]); mid = np.stack([np.interp(np.arange(60), np.flatnonzero(ok), mid[ok, q]) for q in range(3)], -1)
    lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; s = np.interp(v * 60 - .5, np.arange(60), lg); hart = np.stack([np.interp(v * 60 - .5, np.arange(60), mid[:, q]) for q in range(3)], -1); straal = np.linalg.norm(V - hart, axis=1); h = 2 * np.pi * (u[:, 0] - .02) / .76; av = afst(V); s0 = s[av < .008]; begin = np.quantile(s0, .9) if len(s0) else 0.; N = np.empty(len(V) * 3, np.float32); d.vertices.foreach_get("normal", N); N = N.reshape(-1, 3); deel = np.clip((s - begin) / (lg[-1] - begin), 0, 1)
    slijt = s01((N * een(np.array([-.35, -.55 if k == "L" else .35, -1.]))).sum(1), .55, .95) * np.exp(-((deel - (.60 if k == "L" else .52)) / .13) ** 2); zet(d, "tandco", np.stack([np.cos(h) * straal * 1000 + (0 if k == "L" else 700), np.sin(h) * straal * 1000, (s - begin) * 1000], -1)); zet(d, "tandm", np.stack([np.exp(-(np.maximum(av - .005, 0) / .013) ** 2), slijt, deel], -1)); d.vertices.foreach_set("co", (V - N * (slijt * .005)[:, None]).astype(np.float32).ravel()); d.materials.clear(); d.materials.append(iv); d.shade_smooth(); fijn(t); rap["slagtand_%s_zichtbaar_m" % k] = round(float(lg[-1] - begin), 2)

# nagels
kn = st.stof("mammoet_keratine", st.keratine()); rng = np.random.default_rng(23)
for q in [q for q in bpy.data.objects if q.name.startswith("nagels")]:
    d = dicht(q); V = lees(d); top = np.arange(len(V)); E = np.array([e.vertices for e in d.edges])
    while True:
        oud = top.copy(); np.minimum.at(top, E[:, 0], top[E[:, 1]]); np.minimum.at(top, E[:, 1], top[E[:, 0]])
        if (oud == top).all(): break
    co_, ma, Vn = np.zeros((len(V), 3)), np.zeros((len(V), 3)), V.copy(); print("NAGEL", q.name, len(np.unique(top)))
    for e in np.unique(top):
        m = top == e; P = V[m]; c = P.mean(0); ri = een(np.array([c[0] + .80, c[1] - np.sign(c[1]) * .485, 0]) if c[0] < 0 else np.array([c[0] - 1.18, c[1] - np.sign(c[1]) * .365, 0])); dw = np.array([-ri[1], ri[0], 0]); z0, z1 = P[:, 2].min(), P[:, 2].max(); side = (P - c) @ dw; side = side / np.abs(side).max(); laag = (z1 - P[:, 2]) / (z1 - z0); tv = rng.random()
        co_[m] = np.stack([(P - c) @ dw, (P - c) @ ri, (z1 - P[:, 2]) - .012 * side ** 2], -1) * 1000; ma[m] = np.stack([0 * laag, laag, np.full(m.sum(), tv)], -1); Q = P + ((P - c) @ dw * rng.uniform(-.035, .035))[:, None] * dw + ((P - c) @ ri * rng.uniform(-.03, .10))[:, None] * ri
        af = np.array([noise.noise(Vector((s * 1.6, tv * 90, 0))) for s in side]) * .010 + rng.uniform(0, .005) + .006 * rng.uniform(-1, 1) * side; Q[:, 2] += np.maximum(af, 0) * laag ** 3; Vn[m] = Q      # ongelijk afgesleten onderrand
    ma[:, 0] = np.exp(-(np.maximum(afst(Vn) - .001, 0) / .006) ** 2); zet(d, "nagelco", co_); zet(d, "nagelm", ma); d.vertices.foreach_set("co", Vn.astype(np.float32).ravel()); d.update(); d.materials.clear(); d.materials.append(kn); d.shade_smooth(); fijn(q)

for q in list(bpy.data.objects):
    if q.type != "MESH" or q.name.split(".")[0] not in ("huid", "oog", "hoornvlies", "traanfilm", "bindvlies", "wimpers", "slagtand", "nagels_voor", "nagels_achter"): bpy.data.objects.remove(q)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
verz = bpy.data.collections.new("MAMMOET"); sc.collection.children.link(verz)
for q in bpy.data.objects:
    for c in list(q.users_collection): c.objects.unlink(q)
    verz.objects.link(q)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); Path(a[2]).with_name("bouw.json").write_text(json.dumps(rap, indent=1)); print("BOUW", uit.name, "%.0f MB" % (uit.stat().st_size / 1e6), {k: v for k, v in rap.items() if "knip" not in k})
