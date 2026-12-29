"""Overdracht, deel 1 (Blender): een wezen met vacht klaarzetten voor Unreal. Leest het bronbestand en schrijft alleen naar UITMAP.

blender -b WEZEN.blend --python-exit-code 1 -P tools/unreal/uitvoer.py -- UITMAP [profiel.json]

Verwacht een mesh 'huid' (vierhoeken, UV's) en haarobjecten 'vacht_*' uit tools/vacht/groom.py. Schrijft:
  ijk.fbx                    blok van 100 x 50 x 25 cm met een punt op +x en +y, om schaal en assen te toetsen
  huid.fbx                   lijf in centimeters
  T_kleur, T_normaal, T_ruw  gebakken huidkaarten (normaal in DirectX-richting, zoals Unreal verwacht)
  vacht_<N>.abc              groom met precies N haren; elke dichtheid is een deelverzameling van de grotere
  kaarten_<i>.fbx            haarkaarten, per trap minder en breder; T_haar is de bijbehorende atlas
  plukken_<i>.fbx            gesloten, spits toelopende plukken zonder doorzichtigheid
  onder_<i>.fbx              ondervacht voor de mengvorm: kaarten die per trap langer en breder worden
  dier.fbx, dier_*.fbx       huid, kaarten en plukken met skelet en korte beweging
  overdracht.json            maten en aantallen om in Unreal tegen te toetsen
"""
import json, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

STANDAARD = dict(dichtheden=[10000, 25000, 50000, 100000], kaarten=[9000, 3600, 1200], kaartbreed=[2.6, 4.2, 7.2], kaartdelen=[4, 3, 2],
                 plukken=[14000, 5000, 1500], plukbreed=[1.1, 1.9, 3.4], plukdelen=[4, 3, 2],
                 onder=[12000, 4000, 1200], onderbreed=[1.5, 3.4, 7.2], onderdelen=[3, 3, 2], onderlang=[.8, 1.2, 1.6], langer=1.6, bak=2048, zaad=7,
                 huid=(.055, .034, .020), licht=(.115, .070, .040), botten=None)
CM = 100.


def een(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def haren(o_lijst, minimaal, zaad):
    """Echte haren uit de geometrie-nodes, in cm. Verhoogt de dichtheid tot er genoeg zijn en geeft een vaste, willekeurige volgorde."""
    def lees():
        bpy.context.view_layer.update(); d = bpy.context.evaluated_depsgraph_get(); uit = []
        for laag, o in enumerate(o_lijst):
            c = o.evaluated_get(d).data; n = len(c.points); k = len(c.curves)
            if not k: continue
            X = np.empty(n * 3, np.float32); c.attributes["position"].data.foreach_get("vector", X); m = np.array(o.matrix_world); X = (X.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]) * CM; X = X.reshape(k, n // k, 3)
            q = np.linspace(0, X.shape[1] - 1, 8); i = np.minimum(q.astype(int), X.shape[1] - 2); f = (q - i)[None, :, None]; uit.append((X[:, i] * (1 - f) + X[:, i + 1] * f, np.full(k, laag)))
        return np.concatenate([u[0] for u in uit]), np.concatenate([u[1] for u in uit])
    X, L = lees()
    if len(X) < minimaal * 1.02:
        f = minimaal * 1.08 / len(X)
        for o in o_lijst:
            for mod in o.modifiers:
                if mod.type != "NODES": continue
                s = next((q for q in mod.node_group.interface.items_tree if q.item_type == "SOCKET" and q.in_out == "INPUT" and q.name == "Wortels: Dichtheid"), None)
                if s: v = getattr(mod.properties.inputs, s.identifier); v.value = v.value * f
            o.update_tag()
        X, L = lees()
    if len(X) < minimaal: raise SystemExit(f"Te weinig haren: {len(X)} van {minimaal}")
    v = np.random.default_rng(zaad).permutation(len(X)); return X[v], L[v]


def nieuw(naam, V, F, N=None, uv=None, kleur=None, mat=None):
    m = bpy.data.meshes.new(naam); m.from_pydata(V.tolist(), [], F.tolist()); m.shade_smooth(); l = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", l)
    if uv is not None: m.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[l].astype(np.float32).ravel())
    if kleur is not None: a = m.color_attributes.new("Kleur", "BYTE_COLOR", "CORNER"); a.data.foreach_set("color", kleur[l].astype(np.float32).ravel())
    if N is not None: m.normals_split_custom_set_from_vertices(N.tolist())
    if mat: m.materials.append(mat)
    o = bpy.data.objects.new(naam, m); bpy.context.scene.collection.objects.link(o); return o


def banen(X, NW, aantal, breed, delen, rng):
    """Haarkaart: een lint langs een echt haar, plat op de huid gedraaid. NW = huidnormaal bij de wortel."""
    n = min(aantal, len(X)); k = delen + 1; q = np.linspace(0, 7, k); i = np.minimum(q.astype(int), 6); f = (q - i)[None, :, None]; P = X[:n, i] * (1 - f) + X[:n, i + 1] * f; N = NW[:n]
    T = een(np.gradient(P, axis=1)); draai = rng.normal(0, .45, n)[:, None]; S = een(np.cross(T, N[:, None])); B = np.cross(S, T); S = een(S * np.cos(draai)[..., None] + B * np.sin(draai)[..., None]); w = breed * rng.uniform(.75, 1.25, n)[:, None, None] / 2
    P = P + N[:, None] * (np.linspace(-.3, .5, k)[None, :, None]); V = np.stack([P - S * w, P + S * w], 2).reshape(-1, 3); a = np.arange(n)[:, None] * k * 2 + np.arange(delen) * 2; F = np.stack([a, a + 1, a + 3, a + 2], -1).reshape(-1, 4)
    kol = rng.integers(0, 4, n); sp = rng.random(n) < .5; t = np.linspace(0, 1, k); u0 = np.where(sp, kol + .97, kol + .03) / 4; u1 = np.where(sp, kol + .03, kol + .97) / 4; UV = np.stack([np.stack([np.repeat(u0[:, None], k, 1), np.repeat(1 - t[None], n, 0)], -1), np.stack([np.repeat(u1[:, None], k, 1), np.repeat(1 - t[None], n, 0)], -1)], 2).reshape(-1, 2)
    toeval = np.repeat(rng.random(n), k * 2); lengte = np.tile(np.repeat(t, 2), n); return V, F, np.repeat(N, k * 2, 0), UV, np.stack([toeval, lengte, toeval * 0, toeval * 0 + 1], 1), np.repeat(P[:, 0], k * 2, 0)


def pluk(X, NW, aantal, breed, delen, rng):
    """Dichte pluk: driehoekige doorsnede langs een echt haar, uitlopend in een punt."""
    n = min(aantal, len(X)); k = delen + 1; q = np.linspace(0, 7, k); i = np.minimum(q.astype(int), 6); f = (q - i)[None, :, None]; P = X[:n, i] * (1 - f) + X[:n, i + 1] * f; N = NW[:n]; T = een(np.gradient(P, axis=1)); S = een(np.cross(T, N[:, None])); B = np.cross(S, T); P = P - N[:, None] * .5
    t = np.linspace(0, 1, k); w = (breed / 2 * rng.uniform(.7, 1.3, n))[:, None] * (1 - t ** 1.6)[None] + .01; h = rng.random(n)[:, None] * 6.28 + np.arange(3) * 2.094
    V = P[:, :, None] + S[:, :, None] * (np.cos(h)[:, None, :, None] * w[..., None, None]) + B[:, :, None] * (np.sin(h)[:, None, :, None] * w[..., None, None] * .55); uit = een(V - P[:, :, None]); NN = een(uit * .45 + N[:, None, None]).reshape(-1, 3); V = V.reshape(-1, 3)
    a = np.arange(n)[:, None, None] * k * 3 + np.arange(delen)[None, :, None] * 3 + np.arange(3); b = np.arange(n)[:, None, None] * k * 3 + np.arange(delen)[None, :, None] * 3 + (np.arange(3) + 1) % 3; F = np.stack([a, b, b + 3, a + 3], -1).reshape(-1, 4)
    toeval = np.repeat(rng.random(n), k * 3); lengte = np.tile(np.repeat(t, 3), n); UV = np.stack([toeval, 1 - lengte], 1); return V, F, NN, UV, np.stack([toeval, lengte, toeval * 0, toeval * 0 + 1], 1), np.repeat(P[:, 0], k * 3, 0)


def beeld(naam, A, pad, kleur=False):
    """A: (h, b, 4) met rij 0 onderaan. Kleurkaarten in sRGB, de rest als kale getallen."""
    im = bpy.data.images.new(naam, A.shape[1], A.shape[0], alpha=True, float_buffer=False); im.colorspace_settings.name = "sRGB" if kleur else "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(A.astype(np.float32).ravel()); im.filepath_raw = str(pad); im.file_format = "PNG"; im.save()


def atlas(pad, rng, b=1024, h=1024):
    """Vier banen met haren. R = tint per haar, G = wortel naar punt, B = diepte, A = dekking. v=1 is de wortel."""
    A = np.zeros((h, b, 4), np.float32); y = np.linspace(0, 1, h); xs = np.arange(b // 4)
    for baan in range(4):
        dik = (34, 26, 44, 20)[baan]
        for s in range(dik * 2):
            c = rng.uniform(.08, .92); top = rng.uniform(.62, 1.); zwaai = rng.normal(0, .05); golf = rng.normal(0, .014); fase = rng.uniform(0, 6.28); pluk_ = (.5 - c) * rng.uniform(.1, .5); t = 1 - y; x = (c + pluk_ * t ** 1.5 + zwaai * t ** 2 + golf * np.sin(fase + t * 9)) * len(xs); r = rng.uniform(1.4, 2.6) * np.clip((top - t) / top, 0, 1) ** .6; z = s / (dik * 2); tint = rng.random()
            a = np.clip(r[:, None] - np.abs(xs[None] - x[:, None]) + .5, 0, 1) * (t < top)[:, None]; D = A[:, baan * len(xs):(baan + 1) * len(xs)]; m = a > .02; D[m, 0] = tint; D[m, 2] = z; D[..., 3] = np.maximum(D[..., 3], a)
    A[..., 1] = (1 - y)[:, None]; leeg = A[..., 3] < .02; A[leeg, 0] = .5; A[leeg, 2] = .3; beeld("T_haar", A, pad)


def bak(o, uit, p):
    """Eigen procedurele huid: plooitjes en vlekken, gebakken naar drie kaarten."""
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 8; s.render.bake.margin = 12; m = bpy.data.materials.new("bakhuid"); m.use_nodes = True; n = m.node_tree.nodes; k = m.node_tree.links; bs = n["Principled BSDF"]; co = n.new("ShaderNodeTexCoord")
    vlek = n.new("ShaderNodeTexNoise"); vlek.inputs["Scale"].default_value = .06; vlek.inputs["Detail"].default_value = 6; vor = n.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = .55; mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["A"].default_value = (*p["huid"], 1); mix.inputs["B"].default_value = (*p["licht"], 1); bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = .5; bump.inputs["Distance"].default_value = .25; ram = n.new("ShaderNodeMapRange"); ram.inputs["From Max"].default_value = .12; ruw = n.new("ShaderNodeMapRange"); ruw.inputs["To Min"].default_value = .62; ruw.inputs["To Max"].default_value = .85
    for t in (vlek, vor): k.new(co.outputs["Object"], t.inputs["Vector"])
    k.new(vlek.outputs[0], mix.inputs["Factor"]); k.new(mix.outputs["Result"], bs.inputs["Base Color"]); k.new(vor.outputs["Distance"], ram.inputs["Value"]); k.new(ram.outputs["Result"], bump.inputs["Height"]); k.new(bump.outputs["Normal"], bs.inputs["Normal"]); k.new(vlek.outputs[0], ruw.inputs["Value"]); k.new(ruw.outputs["Result"], bs.inputs["Roughness"]); o.data.materials.clear(); o.data.materials.append(m); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    s.render.bake.normal_g = "NEG_Y"; s.render.bake.use_pass_direct = s.render.bake.use_pass_indirect = False; s.render.bake.use_pass_color = True; statistiek = {}
    for soort, naam in (("DIFFUSE", "T_kleur"), ("NORMAL", "T_normaal"), ("ROUGHNESS", "T_ruw")):
        im = bpy.data.images.new(naam, p["bak"], p["bak"], alpha=False); im.colorspace_settings.name = "sRGB" if soort == "DIFFUSE" else "Non-Color"; t = n.new("ShaderNodeTexImage"); t.image = im; n.active = t; bpy.ops.object.bake(type=soort); im.filepath_raw = str(uit / (naam + ".png")); im.file_format = "PNG"; im.save(); a = np.empty(p["bak"] ** 2 * 4, np.float32); im.pixels.foreach_get(a); statistiek[naam] = a.reshape(-1, 4)[:, :3].mean(0).round(4).tolist(); n.remove(t)
    return statistiek


def fbx(pad, objecten, beweging=False):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objecten: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objecten[0]
    bpy.ops.export_scene.fbx(filepath=str(pad), use_selection=True, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, mesh_smooth_type="FACE", use_tspace=False, add_leaf_bones=False, bake_anim=beweging, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_simplify_factor=0., colors_type="LINEAR", path_mode="STRIP")


def skelet(p, hoogte):
    """Romp plus per poot twee botten. botten = lijst van (naam, x, y) in meters."""
    a = bpy.data.armatures.new("skelet"); o = bpy.data.objects.new("skelet", a); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); w = a.edit_bones.new("wortel"); w.head = (0, 0, 0); w.tail = (0, 0, 20); r = a.edit_bones.new("romp"); r.head = (0, 0, hoogte * .70); r.tail = (25, 0, hoogte * .70); r.parent = w
    for naam, x, y in p["botten"]:
        b1 = a.edit_bones.new(naam + "_boven"); b1.head = (x * CM, y * CM, hoogte * .62); b1.tail = (x * CM, y * CM, hoogte * .30); b1.parent = r; b2 = a.edit_bones.new(naam + "_onder"); b2.head = b1.tail; b2.tail = (x * CM, y * CM, 2); b2.parent = b1
    bpy.ops.object.mode_set(mode="OBJECT"); return o


def beweeg(sk, p):
    """Rustige ademhaling met gewichtsverplaatsing, 60 beelden, sluit aan op zichzelf. Een technische proef, geen looppas."""
    s = bpy.context.scene; s.render.fps = 30; s.frame_start, s.frame_end = 1, 61; sk.animation_data_create()
    for f in range(1, 62, 5):
        h = (f - 1) / 60 * 2 * np.pi; b = sk.pose.bones["romp"]; b.rotation_mode = "XYZ"; b.location = (0, 1.2 * np.sin(h), 0); b.rotation_euler = (.05 * np.sin(h), .035 * np.cos(h), .06 * np.sin(h)); b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f)
        for i, (naam, _, _) in enumerate(p["botten"]):
            for deel, sterk in (("_boven", .10), ("_onder", -.12)): q = sk.pose.bones[naam + deel]; q.rotation_mode = "XYZ"; q.rotation_euler = (sterk * np.sin(h + i * 2.1), 0, 0); q.keyframe_insert("rotation_euler", frame=f)


def gewichten(V, sk):
    """Afstand tot elk bot, zacht verdeeld over de vier dichtste. Zelfde regel voor huid, kaarten en plukken, dus ze lopen gelijk."""
    namen = [b.name for b in sk.data.bones if b.name != "wortel"]; D = []
    for n in namen: b = sk.data.bones[n]; a = np.array(b.head_local); c = np.array(b.tail_local); t = np.clip(((V - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1)[:, None]; d = np.linalg.norm(V - a - t * (c - a), axis=1); D.append(d - 22 if n == "romp" else d)
    W = 1 / np.maximum(np.array(D).T, 1.) ** 4; grens = np.sort(W, 1)[:, -4][:, None] if len(namen) > 4 else 0; W = np.where(W >= grens, W, 0); return namen, W / W.sum(1, keepdims=True)


def huidig(o, wortels, sk):
    """Koppel mesh o aan het skelet; wortels = plek waarvan het gewicht geldt."""
    namen, W = gewichten(wortels, sk)
    for j, n in enumerate(namen):
        g = o.vertex_groups.new(name=n); w = (W[:, j] * 255).round() / 255
        for waarde in np.unique(w[w > 0]): g.add(np.nonzero(w == waarde)[0].tolist(), float(waarde), "REPLACE")
    o.parent = sk; o.modifiers.new("skelet", "ARMATURE").object = sk


def main():
    t0 = time.time(); a = sys.argv[sys.argv.index("--") + 1:]; uit = Path(a[0]).resolve(); uit.mkdir(parents=True, exist_ok=True); p = {**STANDAARD, **(json.loads(Path(a[1]).read_text(encoding="utf8")) if len(a) > 1 else {})}; rng = np.random.default_rng(p["zaad"]); s = bpy.context.scene; bron = bpy.data.objects["huid"]
    lagen = sorted((o for o in bpy.data.objects if o.type == "CURVES" and o.name.startswith("vacht_")), key=lambda o: o.name); X, L = haren(lagen, max(p["dichtheden"]), p["zaad"]); print("HAREN", X.shape, f"{time.time() - t0:.0f}s")
    d = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(bron.evaluated_get(d)); m.transform(Matrix.Scale(CM, 4) @ bron.matrix_world); m.name = "huid_cm"
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s.unit_settings.system = "METRIC"; s.unit_settings.scale_length = .01; huid = bpy.data.objects.new("huid", m); s.collection.objects.link(huid); V = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", V); V = V.reshape(-1, 3); N = np.empty_like(V); m.vertices.foreach_get("normal", N.ravel()); N = np.array([q.normal[:] for q in m.vertices]); opp = sum(q.area for q in m.polygons)
    kaart = bak(huid, uit, p); huid.data.materials.clear(); huid.data.materials.append(bpy.data.materials.new("M_huid")); atlas(uit / "T_haar.png", rng); haarmat, plukmat = bpy.data.materials.new("M_kaart"), bpy.data.materials.new("M_pluk"); print("KAARTEN", kaart, f"{time.time() - t0:.0f}s")
    # ijkblok: niet symmetrisch, zodat een verwisselde of gespiegelde as opvalt
    ijk = nieuw("ijk", np.array([[0, 0, 0], [100, 0, 0], [0, 50, 0], [0, 0, 25]], float), np.array([[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]]), uv=np.array([[0, 0], [1, 0], [0, 1], [1, 1]], float)); fbx(uit / "ijk.fbx", [ijk]); bpy.data.objects.remove(ijk); fbx(uit / "huid.fbx", [huid])
    kd = KDTree(len(V)); [kd.insert(v, i) for i, v in enumerate(V)]; kd.balance(); meest = max(p["kaarten"][0], p["plukken"][0], p["onder"][0]); lang = np.linalg.norm(np.diff(X, axis=1), axis=2).sum(1); keus = np.nonzero(lang > np.percentile(lang, 25))[0][:meest]; XK = X[keus]; NK = np.array([N[kd.find(q[0])[1]] for q in XK]); telling = {}; delen = []
    for soort, maak, mat in (("kaarten", banen, haarmat), ("plukken", pluk, plukmat), ("onder", banen, haarmat)):
        kop = {"kaarten": "kaart", "plukken": "pluk", "onder": "onder"}[soort]; br, dl = p[kop + "breed"], p[kop + "delen"]; lg = p["onderlang"] if soort == "onder" else [p["langer"]] * len(br)      # ondervacht: dichtbij korter dan de losse haren, ver weg neemt hij het over
        for i, n in enumerate(p[soort]):
            VV, F, NN, UV, C, W = maak(XK[:, :1] + (XK - XK[:, :1]) * lg[i], NK, n, br[i], dl[i], np.random.default_rng(p["zaad"] + 1)); o = nieuw(f"{soort}_{i}", VV, F, NN, UV, C, mat); fbx(uit / f"{soort}_{i}.fbx", [o]); telling[f"{soort}_{i}"] = dict(stuks=n, driehoeken=len(F) * 2); delen.append((o, W))
    huidmat = bpy.data.materials.new("haar")
    for n in p["dichtheden"]:
        c = bpy.data.hair_curves.new(f"vacht_{n}"); o = bpy.data.objects.new(c.name, c); s.collection.objects.link(o); c.add_curves([8] * n); c.set_types(type="POLY"); c.attributes["position"].data.foreach_set("vector", X[:n].astype(np.float32).ravel()); r = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT"); w = np.tile(.015 * (1 - np.linspace(0, 1, 8) ** 2 * .85), n) * np.repeat(np.where(L[:n] == 0, 1.2, .85), 8); r.data.foreach_set("value", w.astype(np.float32)); c.materials.append(huidmat)
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.wm.alembic_export(filepath=str(uit / f"vacht_{n}.abc"), selected=True, start=1, end=1, flatten=True, export_hair=True, export_particles=False, curves_as_mesh=False, global_scale=1.); bpy.data.objects.remove(o); print("GROOM", n, (uit / f"vacht_{n}.abc").stat().st_size)
    if p["botten"]:
        sk = skelet(p, V[:, 2].max()); huidig(huid, V, sk)
        for o, W in delen: huidig(o, W, sk)
        beweeg(sk, p); fbx(uit / "dier.fbx", [sk, huid], True); [fbx(uit / f"dier_{o.name}.fbx", [sk, o]) for o, _ in delen]
    json.dump(dict(blender=bpy.app.version_string, huid=dict(punten=len(V), vlakken=len(m.polygons), min=V.min(0).round(2).tolist(), max=V.max(0).round(2).tolist(), oppervlak_cm2=round(opp)), haren=dict(beschikbaar=len(X), dichtheden=p["dichtheden"], punten_per_haar=8, gemiddelde_lengte_cm=round(float(lang.mean()), 2), min=X.min((0, 1)).round(2).tolist(), max=X.max((0, 1)).round(2).tolist()), delen=telling, kaarten=kaart, botten=[b[0] for b in p["botten"] or []], seconden=round(time.time() - t0, 1)), open(uit / "overdracht.json", "w", encoding="utf8"), indent=1)
    print("OVERDRACHT KLAAR", f"{time.time() - t0:.0f}s")


if __name__ == "__main__": main()
