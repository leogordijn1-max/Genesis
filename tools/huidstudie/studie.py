"""Zet een huidvariant klaar in een eigen bestand: huid, ogen en slagtanden, met de houdingen 'slurf' en 'oog' als shape keys.

blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/huidstudie/studie.py -- A|B|C UIT.blend cache/velden.npz [cache/huidkaart.exr]
"""
import sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import materiaal as mt

a = sys.argv[sys.argv.index("--") + 1:]; var, uit, vp = a[0], Path(a[1]).resolve(), Path(a[2]).resolve()
if uit.exists(): raise SystemExit("Bestaat al: %s" % uit)
D = np.load(vp); B = np.load(vp.with_name("basis.npz")); ids = D["ids"]; F = B["F"]; n = len(B["V_rust"]); houd = {}
for k in ("rust", "slurf", "oog"):
    houd[k] = B["V_" + k].copy()
    if var != "A": houd[k][ids] = D["W" if k == "rust" else "W_" + k]      # B en C: oude golfplooien van de slurf weg, het rimpelveld neemt het over
U = np.load(vp.with_name("kopuv.npy")).astype(np.float32); kaart = None; stof = [mt.simpel("slijmvlies", (.072, .050, .042), .48)]
if var != "A": kaart = bpy.data.images.load(str(Path(a[3]).resolve())); kaart.colorspace_settings.name = "Non-Color"
stof.insert(0, mt.bouw(var, kaart)); deel = np.zeros(len(F), bool); deel[D["deel"]] = True


fm = houd["rust"][F].mean(1); kaslip = (fm[:, 0] < -1.80) & (fm[:, 2] > 1.75) & (fm[:, 2] < 2.42) & (np.abs(fm[:, 1]) > .06) & (B["g_deel_mond"][F].max(1) < .5)      # de koker om de slagtand is gewone huid


def huid(naam, vl):
    """Een deel van de huid als los object. De kop en de voorste hals krijgen echt microreliëf, de romp alleen schaduwreliëf."""
    ps, f = np.unique(F[vl], return_inverse=True); f = f.reshape(-1, 4).astype(np.int32); m = len(ps); d = bpy.data.meshes.new(naam); d.vertices.add(m); d.vertices.foreach_set("co", houd["rust"][ps].ravel()); d.loops.add(f.size); d.loops.foreach_set("vertex_index", f.ravel()); d.polygons.add(len(f)); d.polygons.foreach_set("loop_start", np.arange(len(f), dtype=np.int32) * 4); d.update(calc_edges=True)
    d.uv_layers.new(name="KopUV").data.foreach_set("uv", U[vl].clip(0, 1).ravel()); buiten = U.min((1, 2)) < 0; q = np.ones(n, np.float32); q[F[buiten].ravel()] = 0
    zet = lambda k, w, soort="FLOAT": d.attributes.new(k, soort, "POINT").data.foreach_set("vector" if soort == "FLOAT_VECTOR" else "value", w.astype(np.float32).ravel()); zet("rust", houd["rust"][ps], "FLOAT_VECTOR"); zet("opkaart", q[ps])
    if var != "A":
        for k in ("slurf", "oog", "kas", "oor", "voorhoofd", "punt", "lidrand", "hals", "boven", "traan"): w = np.full(n, float(k == "hals"), np.float32); w[ids] = D[k]; zet(k, w[ps])
    o = bpy.data.objects.new(naam, d); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name="rust")
    for k in ("slurf", "oog"): s = o.shape_key_add(name=k); s.data.foreach_set("co", houd[k][ps].ravel()); s.value = 0
    for s in stof: d.materials.append(s)
    d.polygons.foreach_set("material_index", ((B["mat"][vl] == 1) & ~kaslip[vl]).astype(np.int32)); d.shade_smooth(); return o


o = huid("huid", deel); romp = huid("romp", ~deel); s = o.modifiers.new("fijn", "SUBSURF"); s.levels = 0; s.render_levels = 1; s.use_adaptive_subdivision = True; s.adaptive_pixel_size = 1.0
for r in list(bpy.data.objects):
    if r in (o, romp): continue
    if r.name.startswith("oog."):
        g = np.array([-.30, -.95 if r.name == "oog.L" else .95, -.06]); g /= np.linalg.norm(g); r.data.materials.clear(); r.data.materials.append(mt.oog(tuple(map(float, g)))); r.data.shade_smooth()
    elif r.name.startswith("slagtand."): r.data.materials.clear(); r.data.materials.append(bpy.data.materials.get("ivoor") or mt.ivoor()); r.data.shade_smooth()
    else: bpy.data.objects.remove(r)
for c in list(bpy.data.collections):
    if c.name == "REFERENTIE_V005": bpy.data.collections.remove(c)


def wimpers(kant, aantal=170):
    """Wimpers langs het bovenlid, als dunne buisjes met dezelfde houdingen. Voor alle varianten gelijk."""
    V = houd["rust"]; c = B["oog." + kant]; k = np.flatnonzero(B["g_lid_boven." + kant] + B["g_lid_onder." + kant] > .3); q = V[k] - c; k = k[(q[:, 1] * np.sign(c[1]) > .012)]; q = V[k][:, [0, 2]]; m = (q.min(0) + q.max(0)) / 2; h = np.arctan2(q[:, 1] - m[1], q[:, 0] - m[0]); bak = ((h - .25) / (2.65 / 56)).astype(int); rr = np.linalg.norm(q - m, axis=1); r = []
    for i in range(56):      # per richting het punt dat het dichtst bij de oogopening ligt: de vrije rand van het bovenlid
        z = np.flatnonzero((bak == i) & (h > .25))
        if len(z): r.append(k[z[rr[z].argmin()]])
    r = np.array(r); print("WIMPER", kant, len(r), "randpunten")
    rng = np.random.default_rng(7); r = rng.choice(r, aantal); L = rng.uniform(.028, .058, aantal); zij = np.sign(B["oog." + kant][1]); stand = {}; sp = rng.normal(0, .16, (aantal, 3)); t = np.linspace(0, 1, 7)
    for k in houd:
        p = houd[k][r]; c = B["oog." + kant]; uitw = p - c; uitw /= np.linalg.norm(uitw, axis=1, keepdims=True); d0 = uitw + [-.25, .35 * zij, -.15] + sp; d0 /= np.linalg.norm(d0, axis=1, keepdims=True); X = p[:, None] + L[:, None, None] * (t[None, :, None] * d0[:, None] + (t ** 2)[None, :, None] * np.array([-.05, .12 * zij, -.42 if k != "oog" else -.55])); ax = np.cross(d0, [0, 0, 1.]); ax /= np.linalg.norm(ax, axis=1, keepdims=True); ay = np.cross(d0, ax); st = .00024 * (1 - .85 * t)[None, :, None]; stand[k] = np.stack([X + st * (np.cos(h) * ax + np.sin(h) * ay)[:, None] for h in (0, 2.094, 4.189)], 2).reshape(-1, 3)
    q = [(a_ * 21 + s_ * 3 + h, a_ * 21 + s_ * 3 + (h + 1) % 3, a_ * 21 + s_ * 3 + 3 + (h + 1) % 3, a_ * 21 + s_ * 3 + 3 + h) for a_ in range(aantal) for s_ in range(6) for h in range(3)]; d = bpy.data.meshes.new("wimpers." + kant); d.from_pydata(stand["rust"].tolist(), [], q); d.shade_smooth(); w = bpy.data.objects.new("wimpers." + kant, d); bpy.context.scene.collection.objects.link(w); w.shape_key_add(name="rust"); d.materials.append(bpy.data.materials.get("wimper") or mt.simpel("wimper", (.018, .012, .009), .38))
    for k in ("slurf", "oog"): w.shape_key_add(name=k).data.foreach_set("co", stand[k].astype(np.float32).ravel())


wimpers("L"); wimpers("R"); bpy.ops.outliner.orphans_purge(do_recursive=True)
if kaart and Path(a[3]).resolve().parent == uit.parent: kaart.filepath = "//" + Path(a[3]).name      # map verplaatsen mag
bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); print("STUDIE", var, len(F), "vlakken, %.0f MB" % (uit.stat().st_size / 1e6))
