"""Overdracht van een dier met procedurele stoffen (Blender): netten met echt reliëf plus gebakken kaarten. Verandert het bronbestand niet.

blender -b DIER-bak-vol.blend --python-exit-code 1 -P tools/unreal/huid_uit.py -- UITMAP profiel.json [deel ...]

Per deel uit het profiel (huid, tanden, nagels):
  1. onderverdeling toepassen
  2. de hoogte van de stof bakken en het net daarlangs verplaatsen (gemiddeld per punt, dus zonder scheuren op uv-naden)
  3. wat het net niet kan dragen als normaalkaart bakken: de stof rekent met hoogte min de al toegepaste hoogte
  4. kleur, ruwheid, holte en doorschijning uit de stof halen via een lichtgevende uitgang, zodat er geen lamplicht in komt
Schrijft <deel>.usdc, T_<tegel>_kleur/normaal/orm.png en <deel>.json. orm = omgevingsschaduw, ruwheid, doorschijning.
Hoekpuntkleur: R = hemellicht onder de vacht (uit licht.npz als die er is), G = vachtdichtheid, B = oogrand.
Met "alleen_net" achter de deelnamen blijven de bestaande kaarten staan (snel, voor een kleine vormwijziging). Met "tegel=huid_kop" erachter worden alleen die kaarten opnieuw gebakken.
"""
import json, sys, time
from pathlib import Path
import bpy, numpy as np

T0 = time.time()


def meld(*a): print("BAK", *a, f"{time.time() - T0:.0f}s", flush=True)


def boom(m):
    """De knopenboom met de eigenlijke stof: de groep als die er is, anders het materiaal zelf."""
    g = next((n for n in m.node_tree.nodes if n.type == "GROUP" and "Shader" in n.outputs), None); return (g.node_tree if g else m.node_tree), g


class Bak:
    def __init__(s, o, maat, tegels, ao=.12):
        s.ao = ao; s.o, s.maat, s.tegels = o, maat, tegels; sc = bpy.context.scene; sc.render.engine = "CYCLES"; C = sc.cycles; C.device = "GPU"; C.use_adaptive_sampling = False; C.use_denoising = False
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
        for d in p.devices: d.use = d.type == "OPTIX"
        s.mats = {}
        for m in dict.fromkeys(x for x in o.data.materials if x):
            t, g = boom(m); uit = next(n for n in t.nodes if n.type == "GROUP_OUTPUT") if g else next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL" and n.target in ("ALL", "CYCLES")); bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); vp = next((n for n in t.nodes if n.type == "DISPLACEMENT"), None); em = t.nodes.new("ShaderNodeEmission"); im = m.node_tree.nodes.new("ShaderNodeTexImage"); m.node_tree.nodes.active = im
            s.mats[m.name] = dict(t=t, uit=uit, bs=bs, vp=vp, em=em, im=im, uv=vp.inputs["Height"].links[0].from_socket if vp and vp.inputs["Height"].links else None)

    def bron(s, wat):
        """Zet de uitgang op een waarde uit de stof; wat = None geeft de echte stof terug."""
        for q in s.mats.values():
            L, N = q["t"].links, q["t"].nodes
            if wat is None: L.new(q["bs"].outputs[0], q["uit"].inputs[0]); continue
            def sok(naam):
                i = q["bs"].inputs[naam]
                if i.links: return i.links[0].from_socket
                v = i.default_value; n = N.new("ShaderNodeRGB" if hasattr(v, "__len__") else "ShaderNodeValue"); n.outputs[0].default_value = v; return n.outputs[0]
            if wat == "kleur": u = sok("Base Color")
            elif wat == "hoogte": u = q["uv"]            # al in meters
            else: n = N.new("ShaderNodeCombineColor"); ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 24; ao.inputs["Distance"].default_value = s.ao; L.new(ao.outputs["AO"], n.inputs[0]); L.new(sok("Roughness"), n.inputs[1]); L.new(sok("Subsurface Weight"), n.inputs[2]); u = n.outputs[0]
            if u: L.new(u, q["em"].inputs[0])
            else: [L.remove(l) for l in list(q["em"].inputs[0].links)]; q["em"].inputs[0].default_value = (0, 0, 0, 1)
            q["em"].inputs[1].default_value = 1; L.new(q["em"].outputs[0], q["uit"].inputs[0])

    def doe(s, soort, i, maat=None, monsters=4, drijvend=False, srgb=False, zwart=0.):
        """Bakt tegel i; andere tegels vallen buiten het beeld omdat de uv verschuift. Geeft (h, b, 4) met rij 0 onderaan."""
        maat = maat or s.maat; d = s.o.data; u = d.uv_layers["bak"]; q = s.uv0.copy(); q[:, 0] -= s.tegels[i]; u.data.foreach_set("uv", q.ravel()); d.uv_layers.active = u; u.active_render = False
        im = bpy.data.images.new("bak", maat, maat, alpha=False, float_buffer=drijvend); im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
        for m in s.mats.values(): m["im"].image = im
        bpy.ops.object.select_all(action="DESELECT"); s.o.select_set(True); bpy.context.view_layer.objects.active = s.o; bpy.context.scene.cycles.samples = monsters; b = bpy.context.scene.render.bake; b.margin = 16; b.use_clear = True; b.normal_g = "NEG_Y"; b.normal_space = "TANGENT"; bpy.ops.object.bake(type=soort, uv_layer="bak", margin=16)
        a = np.empty(maat * maat * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(maat, maat, 4), im


def vaag(a, n):
    for _ in range(n): a = (np.roll(a, 1, 0) + 2 * a + np.roll(a, -1, 0)) / 4; a = (np.roll(a, 1, 1) + 2 * a + np.roll(a, -1, 1)) / 4
    return a


def bewaar(im, pad): im.filepath_raw = str(pad); im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)


def deel(naam, p, uit):
    obs = [bpy.data.objects[n] for n in p["objecten"]]; meshes = []
    for j, o in enumerate(obs):           # onderverdelen, tegelnummer in de uv leggen
        for m in o.modifiers:
            if m.type == "SUBSURF": m.levels = m.render_levels = p.get("onderverdeling", 1); m.use_adaptive_subdivision = False
        los = o.name not in bpy.context.scene.objects          # het bakbestand is een bibliotheek; buiten een scene werkt de onderverdeling niet
        if los: bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update(); d = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); d.transform(o.matrix_basis); u = d.uv_layers[0]; q = np.empty(len(d.loops) * 2, np.float32); u.data.foreach_get("uv", q); q = q.reshape(-1, 2)
        if len(obs) > 1: q[:, 0] = np.clip(q[:, 0], 0, .99999) + j
        d.uv_layers.new(name="bak").data.foreach_set("uv", q.ravel()); n = bpy.data.objects.new(naam + str(j), d); bpy.context.scene.collection.objects.link(n); o.hide_render = True; meshes.append(n)
        if los: bpy.context.scene.collection.objects.unlink(o)
    bpy.ops.object.select_all(action="DESELECT"); [m.select_set(True) for m in meshes]; o = meshes[0]; bpy.context.view_layer.objects.active = o
    if len(meshes) > 1: bpy.ops.object.join()
    d = o.data; d.calc_loop_triangles(); X = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", X); X = X.reshape(-1, 3).astype(float); X -= X.mean(0); W = np.empty(len(d.loop_triangles) * 3, np.int32); d.loop_triangles.foreach_get("vertices", W); W = W.reshape(-1, 3); binnenste = float((X[W[:, 0]] * np.cross(X[W[:, 1]], X[W[:, 2]])).sum()) < 0
    if binnenste: d.flip_normals(); meld(naam, "stond binnenstebuiten: vlakken omgekeerd, reliefrichting behouden")
    d.shade_smooth(); L = np.empty(len(d.loops), np.int32); d.loops.foreach_get("vertex_index", L); uv = np.empty(len(L) * 2, np.float32); d.uv_layers["bak"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); nt = p.get("tegels", len(obs)); B = Bak(o, p["maat"], list(range(nt)), p.get("ao_m", .12)); B.uv0 = uv
    if binnenste:
        for q in B.mats.values():
            if q["uv"]: mi = q["t"].nodes.new("ShaderNodeMath"); mi.operation = "MULTIPLY"; mi.inputs[1].default_value = -1; q["t"].links.new(q["uv"], mi.inputs[0]); q["uv"] = mi.outputs[0]; q["t"].links.new(q["uv"], q["vp"].inputs["Height"])
    meld(naam, len(d.vertices), "punten", nt, "tegels")
    # stap 2: hoogte bakken en toepassen
    lt = np.clip(np.floor(uv[:, 0] - 1e-6).astype(int), 0, nt - 1); som = np.zeros(len(d.vertices)); tel = np.bincount(L, minlength=len(som)); B.bron("hoogte"); hm = p.get("hoogtemaat", 4096)
    for i in range(nt):
        a, im = B.doe("EMIT", i, hm, 1, True); H = vaag(a[..., 0], p.get("vaag", 2)); bpy.data.images.remove(im); m = lt == i; x = np.clip((uv[m] - [i, 0]) * hm - .5, 0, hm - 1.001); k = x.astype(int); f = x - k; h = H[k[:, 1], k[:, 0]] * (1 - f[:, 0]) * (1 - f[:, 1]) + H[k[:, 1], k[:, 0] + 1] * f[:, 0] * (1 - f[:, 1]) + H[k[:, 1] + 1, k[:, 0]] * (1 - f[:, 0]) * f[:, 1] + H[k[:, 1] + 1, k[:, 0] + 1] * f[:, 0] * f[:, 1]; som += np.bincount(L[m], h, len(som))
    h = (som / np.maximum(tel, 1)).astype(np.float32); V = np.empty(len(h) * 3, np.float32); N = np.empty_like(V); d.vertices.foreach_get("co", V); d.vertices.foreach_get("normal", N); V = V.reshape(-1, 3) + N.reshape(-1, 3) * h[:, None]; d.vertices.foreach_set("co", V.ravel()); d.attributes.new("toegepast", "FLOAT", "POINT").data.foreach_set("value", h); d.update(); meld(naam, "verplaatsing mm", (np.percentile(h, [0, 5, 50, 95, 100]) * 1e3).round(2))
    for q in B.mats.values():             # de rest: hoogte min wat al in het net zit
        if q["uv"]:
            N_, K = q["t"].nodes, q["t"].links; at = N_.new("ShaderNodeAttribute"); at.attribute_name = "toegepast"; mi = N_.new("ShaderNodeMath"); mi.operation = "SUBTRACT"; K.new(q["uv"], mi.inputs[0]); K.new(at.outputs["Fac"], mi.inputs[1]); K.new(mi.outputs[0], q["vp"].inputs["Height"])
    for m in d.materials: m.displacement_method = "BUMP"
    feit = dict(punten=len(V), driehoeken=int(sum(1 for _ in d.loop_triangles)) if d.calc_loop_triangles() is None else 0, min=V.min(0).round(4).tolist(), max=V.max(0).round(4).tolist(), verplaatsing_mm=(np.percentile(h, [0, 5, 50, 95, 100]) * 1e3).round(2).tolist(), tegels={})
    for i in [j for j in range(nt if not NET else 0) if not TEGEL or p["tegelnamen"][j] in TEGEL]:
        n = f"T_{p['tegelnamen'][i]}"; B.bron(None); a, im = B.doe("NORMAL", i, monsters=4); bewaar(im, uit / f"{n}_normaal.png"); no = a[::8, ::8, :3].mean((0, 1)); meld(n, "normaal"); B.bron("kleur"); a, im = B.doe("EMIT", i, monsters=4, srgb=True); vol = a[::4, ::4, :3].max(-1) > .002; kl = a[::4, ::4, :3][vol].mean(0); bewaar(im, uit / f"{n}_kleur.png"); meld(n, "kleur")
        B.bron("orm"); a, im = B.doe("EMIT", i, monsters=4); feit["tegels"][n] = dict(kleur_srgb=kl.round(3).tolist(), normaal=no.round(3).tolist(), ao=round(float(a[::8, ::8, 0].mean()), 3), ruw=[round(float(v), 3) for v in np.percentile(a[::4, ::4, 1][vol], [5, 50, 95])], gevuld=round(float(vol.mean()), 3)); bewaar(im, uit / f"{n}_orm.png"); meld(n, "orm", feit["tegels"][n])
    # hoekpuntkleur: licht dat onder de vacht nog aankomt
    K = np.ones((len(V), 4), np.float32); lz = uit / "haar/licht.npz"
    if lz.is_file() and p.get("vachtlicht"):
        G = np.load(lz); d.vertices.foreach_get("normal", N); x = V + N.reshape(-1, 3) * .035; g = np.clip((x - G["lo"]) / G["cel"] - .5, 0, np.array(G["L"].shape) - 1.001); b = g.astype(int); f = g - b; r = np.zeros(len(V), np.float32)
        for e in np.ndindex(2, 2, 2): r += np.prod(np.where(np.array(e), f, 1 - f), 1) * G["L"][tuple((b + np.array(e)).T)]
        K[:, 0] = r; dv = np.zeros(len(V), np.float32)
        for q in ("wol", "tussen", "dek"):
            if "vacht_d_" + q in d.attributes: w = np.empty(len(V), np.float32); d.attributes["vacht_d_" + q].data.foreach_get("value", w); dv = np.maximum(dv, w)
        K[:, 1] = np.clip(dv, 0, 1); feit["hemellicht"] = np.percentile(r, [5, 50, 95]).round(3).tolist(); feit["vachtdichtheid"] = np.percentile(dv, [5, 50, 95]).round(3).tolist()
    if p.get("randlicht"): K[:, 0] = randlicht(d, V, N.reshape(-1, 3), K[:, 0], p["randlicht"], lz, feit)
    for n in p.get("holten", []):          # diepe holten (attribuut 0-1): het raster met hemellicht is te grof voor een neusgat
        if n in d.attributes: w = np.empty(len(V), np.float32); d.attributes[n].data.foreach_get("value", w); t = np.clip((w - .7) / .3, 0, 1); K[:, 0] *= 1 - .95 * t * t * (3 - 2 * t)
    for b in ([bpy.data.objects[x] for x in p.get("oogrand", [])]):          # B = huid vlak rond een oog: donkerder en langs de rand vochtig
        q = np.empty(len(b.data.vertices) * 3, np.float32); b.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3) @ np.array(b.matrix_basis)[:3, :3].T + np.array(b.matrix_basis)[:3, 3]; m = (q.min(0) + q.max(0)) / 2; r = np.linalg.norm(q - m, axis=1).max(); t = np.clip((np.linalg.norm(V - m, axis=1) / r - 1.04) / 1.1, 0, 1); K[:, 2] = np.where(np.array(K[:, 2]) == 1, 0, K[:, 2]) if b.name == p["oogrand"][0] else K[:, 2]; K[:, 2] = np.maximum(K[:, 2], 1 - t * t * (3 - 2 * t))
    c = d.color_attributes.new("displayColor", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", K.ravel())
    # een materiaalvak per tegel, met de uv terug naar 0..1
    zachtvlies = [j for j, m in enumerate(d.materials) if m.name == "slijmvlies"]; mi = np.empty(len(d.polygons), np.int32); d.polygons.foreach_get("material_index", mi); ls = np.empty(len(mi), np.int32); d.polygons.foreach_get("loop_start", ls); nieuw = lt[ls]; nieuw[np.isin(mi, zachtvlies)] = nt; d.materials.clear()
    for n in p["tegelnamen"] + (["slijmvlies"] if zachtvlies else []): d.materials.append(bpy.data.materials.new("S_" + n))
    d.polygons.foreach_set("material_index", nieuw); uv[:, 0] -= lt; d.uv_layers["bak"].data.foreach_set("uv", uv.ravel())
    for u in [x.name for x in d.uv_layers if x.name != "bak"]: d.uv_layers.remove(d.uv_layers[u])
    d.uv_layers["bak"].name = "st"
    for a in [x.name for x in d.attributes if x.name not in ("st", "displayColor", "position", "material_index", "sharp_face") and not x.name.startswith(".") and not x.is_required]: d.attributes.remove(d.attributes[a])
    schrijf(o, uit / f"{naam}.usdc"); (uit / f"{naam}.json").write_text(json.dumps(feit, indent=1), encoding="utf8"); meld(naam, "klaar", feit["driehoeken"], "driehoeken"); o.hide_render = False; return o


def randlicht(d, V, N, oud, R, lz, feit, stralen=40, ver=.16):
    """Huid tegen een hard deel (slagtand): het raster met hemellicht is daar te grof en noemt alles donker, omdat het de tand zelf voor vacht aanziet. Hier per punt echt rondkijken:
    een straal die huid noch tand raakt, leest het hemellicht een stuk verderop in het raster."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    w = np.empty(len(V), np.float32); d.attributes[R["attribuut"]].data.foreach_get("value", w); i = np.flatnonzero(w > .02)
    if not len(i) or not lz.is_file(): return oud
    G = {k: v for k, v in np.load(lz).items()}; lo, hi = V[i].min(0) - ver, V[i].max(0) + ver; L = np.empty(len(d.loops), np.int32); d.loops.foreach_get("vertex_index", L); F = L.reshape(-1, 4); F = F[((V[F[:, 0]] > lo) & (V[F[:, 0]] < hi)).all(1)]; nr, G2 = np.unique(F, return_inverse=True); bomen = [BVHTree.FromPolygons(V[nr].tolist(), G2.reshape(-1, 4).tolist())]
    for n in R["hard"]: o = bpy.data.objects[n]; q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); M = np.array(o.matrix_basis); q = q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; bomen.append(BVHTree.FromPolygons(q.tolist(), [tuple(x.vertices) for x in o.data.polygons]))
    j = i[np.linspace(0, len(i) - 1, min(len(i), 14000)).astype(int)]; k = np.arange(stralen) + .5; z = np.sqrt(1 - k / stralen); f = np.pi * (1 + 5 ** .5) * k; B = np.stack([np.cos(f) * np.sqrt(1 - z * z), np.sin(f) * np.sqrt(1 - z * z), z], 1); r = np.zeros(len(j))
    for a, v in enumerate(j):
        n = N[v].astype(float); h = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); h /= np.linalg.norm(h); D = B @ np.stack([h, np.cross(n, h), n]); p = V[v] + n * .003; vrij = np.array([all(b.ray_cast(Vector(p), Vector(q), ver)[0] is None for b in bomen) for q in D]); x = np.clip(((p + D[vrij] * ver) - G["lo"]) / G["cel"], 0, np.array(G["L"].shape) - 1).astype(int); r[a] = G["L"][tuple(x.T)].sum() / stralen if vrij.any() else 0.
    from mathutils.kdtree import KDTree
    t = KDTree(len(j)); [t.insert(V[v], a) for a, v in enumerate(j)]; t.balance(); nieuw = oud.copy(); g = np.array([np.average([r[b] for _, b, _ in q], weights=[1 / (c + .002) for *_, c in q]) for q in (t.find_n(V[v], 5) for v in i)]); s = np.clip(w[i] * 2.2, 0, 1); nieuw[i] = oud[i] * (1 - s) + np.maximum(g, oud[i]) * s
    feit["randlicht"] = dict(punten=len(i), voor=np.percentile(oud[i], [5, 50, 95]).round(3).tolist(), na=np.percentile(nieuw[i], [5, 50, 95]).round(3).tolist()); meld("randlicht", feit["randlicht"]); return nieuw


def oogrust(P):
    """De oogstof rekent in objectruimte. In een andere houding zijn de punten verschoven en valt de iris weg. Daarom de ruststand als attribuut erbij, en de stof die laten lezen."""
    R = P["ogen"]
    with bpy.data.libraries.load(str(Path(bpy.data.filepath).parent / R["ruststand"]), link=False) as (b, n): n.objects = list(R["bollen"] + R["vocht"])
    for naam, r in zip(R["bollen"] + R["vocht"], n.objects):
        o = bpy.data.objects[naam]; k = r.data.shape_keys.key_blocks[0].data if r.data.shape_keys else r.data.vertices; q = np.empty(len(k) * 3, np.float32); k.foreach_get("co", q)
        if len(k) != len(o.data.vertices): raise SystemExit(f"{naam}: ruststand heeft een ander aantal punten")
        o.data.attributes.new("oogrust", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", q)
    for g in {bpy.data.node_groups[x] for x in ("GEN_Oogbol", "GEN_Vocht") if x in bpy.data.node_groups}:
        for t in [x for x in g.nodes if x.type == "TEX_COORD"]:
            a = g.nodes.new("ShaderNodeAttribute"); a.attribute_name = "oogrust"
            for l in list(t.outputs["Object"].links): g.links.new(a.outputs["Vector"], l.to_socket)


def ogen(P, uit):
    """Uv van voren (ruststand x, y), achterkant naar een hoek; daarna gewoon bakken. Vocht, vliezen en wimpers gaan als kaal net mee."""
    R = P["ogen"]
    for n in R["bollen"]:
        d = bpy.data.objects[n].data; X = np.empty(len(d.vertices) * 3, np.float32); d.attributes["oogrust"].data.foreach_get("vector", X); X = X.reshape(-1, 3); s = np.abs(X[:, :2]).max() * 1.04; L = np.empty(len(d.loops), np.int32); d.loops.foreach_get("vertex_index", L); q = X[:, :2] / (2 * s) + .5; z = X[:, 2] < -.2 * s; q[z] = .01 + .03 * q[z]; d.uv_layers.new(name="UVMap").data.foreach_set("uv", q[L].astype(np.float32).ravel()); print("BAK oog", n, "straal mm", round(float(s / 1.04 * 1e3), 1), "z", (X[:, 2].min() * 1e3).round(1), (X[:, 2].max() * 1e3).round(1))
    deel("ogen", dict(objecten=R["bollen"], tegelnamen=R["tegelnamen"], maat=2048, hoogtemaat=64, onderverdeling=0), uit)
    hoornvlies(R, uit)
    import bmesh
    for naam, lijst in R["kaal"].items():
        obs = []
        for n in lijst:
            o = bpy.data.objects[n]; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if not all(np.isfinite(v.co))], context="VERTS"); b.transform(o.matrix_basis); d = bpy.data.meshes.new(naam); b.to_mesh(d); b.free(); d.shade_smooth(); d.materials.clear(); d.materials.append(bpy.data.materials.get("S_" + n.split(".")[0]) or bpy.data.materials.new("S_" + n.split(".")[0])); d.uv_layers.new(name="st"); q = bpy.data.objects.new(naam, d); bpy.context.scene.collection.objects.link(q); obs.append(q)
        for x in [x.name for q in obs for x in q.data.attributes if x.name == "oogrust"]: [q.data.attributes.remove(q.data.attributes[x]) for q in obs if x in q.data.attributes]
        bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = obs[0]; V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); o.data.calc_loop_triangles(); schrijf(o, uit / f"{naam}.usdc"); (uit / f"{naam}.json").write_text(json.dumps(dict(punten=len(V), driehoeken=len(o.data.loop_triangles), min=V.min(0).round(4).tolist(), max=V.max(0).round(4).tolist())), encoding="utf8"); meld(naam, len(V), "punten")


def hoornvlies(R, uit):
    """Hoornvlies als dekkend net voor een oogstof die de kijkstraal zelf breekt. st = zelfde plek op de oogkaart, st1 = (afstand tot de oogbol eronder, oogas z), st2 = oogas x, y.
    Elke bol krijgt een eigen vak S_vlies_<kant>. De afstand komt uit de eigen vorm van de bol (gemiddeld per straal), dus een diepere iris schuift vanzelf meer."""
    obs = []
    for bol, vlies, tegel in zip(R["bollen"], R["vocht"], R["tegelnamen"]):
        def punten(n, eigen): d = bpy.data.objects[n].data; q = np.empty(len(d.vertices) * 3, np.float32); (d.vertices if eigen else d.attributes["oogrust"].data).foreach_get("co" if eigen else "vector", q); return q.reshape(-1, 3).astype(float)
        B, X, V = punten(bol, False), punten(vlies, False), punten(vlies, True); s = np.abs(B[:, :2]).max() * 1.04; v = B[:, 2] > 0; rb = np.hypot(*B[v, :2].T); vak = np.linspace(0, s, 81); t = np.digitize(rb, vak); z = np.array([B[v, 2][t == i].mean() if (t == i).any() else np.nan for i in range(1, 81)]); m = .5 * (vak[1:] + vak[:-1]); g = np.isfinite(z)
        diep = np.maximum(X[:, 2] - np.interp(np.hypot(*X[:, :2].T), m[g], z[g]), 0); a, b = X.mean(0), V.mean(0); U, _, W = np.linalg.svd((X - a).T @ (V - b)); D = np.diag([1, 1, np.sign(np.linalg.det((U @ W).T))]); o = bpy.data.objects[vlies]; as_ = np.array(o.matrix_basis)[:3, :3] @ (U @ D @ W).T @ np.array([0, 0, 1.]); as_ /= np.linalg.norm(as_)
        d = o.data.copy(); d.transform(o.matrix_basis); d.shade_smooth(); L = np.empty(len(d.loops), np.int32); d.loops.foreach_get("vertex_index", L); q = X[:, :2] / (2 * s) + .5
        for naam, w in (("st", q), ("st1", np.c_[diep * 100, np.full(len(X), as_[2])]), ("st2", np.tile(as_[:2], (len(X), 1)))): d.uv_layers.new(name=naam).data.foreach_set("uv", w[L].astype(np.float32).ravel())
        d.materials.clear(); d.materials.append(bpy.data.materials.new("S_vlies_" + tegel.split("_")[-1])); n = bpy.data.objects.new("vlies", d); bpy.context.scene.collection.objects.link(n); obs.append(n); meld(vlies, "diepte mm", (np.percentile(diep, [0, 50, 100]) * 1e3).round(2), "as", as_.round(3), "kaartmaat mm", round(2e3 * s, 1))
    bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = obs[0]; o.data.attributes.remove(o.data.attributes["oogrust"]); V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); o.data.calc_loop_triangles(); schrijf(o, uit / "hoornvlies.usdc")
    (uit / "hoornvlies.json").write_text(json.dumps(dict(punten=len(V), driehoeken=len(o.data.loop_triangles), min=V.min(0).round(4).tolist(), max=V.max(0).round(4).tolist(), kaartmaat_cm=round(200 * s, 3))), encoding="utf8")


def schrijf(o, pad):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.wm.usd_export(filepath=str(pad), selected_objects_only=True, export_animation=False, export_hair=False, export_uvmaps=True, export_normals=True, export_materials=True, generate_preview_surface=True, export_textures_mode="KEEP", convert_orientation=False, root_prim_path="/" + pad.stem, triangulate_meshes=False, evaluation_mode="RENDER")


NET, TEGEL = False, ()


def main():
    global NET, TEGEL
    a = sys.argv[sys.argv.index("--") + 1:]; NET = "alleen_net" in a; TEGEL = [q[6:] for q in a if q.startswith("tegel=")]; a = [q for q in a if q != "alleen_net" and not q.startswith("tegel=")]; uit = Path(a[0]).resolve(); P = json.loads(Path(a[1]).read_text(encoding="utf8")); kies = a[2:]; uit.mkdir(parents=True, exist_ok=True)
    for o in [q for q in bpy.data.objects if q.type == "CURVES"]: bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.view_layer.update()
    bpy.context.view_layer.update(); oogrust(P)
    if not bpy.context.scene.world: bpy.context.scene.world = bpy.data.worlds.new("w")
    for n, p in P["delen"].items():
        if not kies or n in kies: deel(n, p, uit)
    if not kies or "ogen" in kies: ogen(P, uit)


if __name__ == "__main__": main()
