"""Stap 2 van de rig: netten met gewichten, gezichtsdelen, vormsleutels en stuurlaag bij elkaar in een bestand.

blender -b SKELET.blend --python-exit-code 1 -P tools/rig/maak_rig.py -- UIT.blend PROFIEL LAGEN.npz ONTWERP.blend KAARTENMAP
"""
import importlib, sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import besturing as BS, gewicht as GW


def co(k, n): a = np.empty(n * 3, np.float32); k.foreach_get("co", a); return a.reshape(-1, 3).astype(float)


def geef(o, namen, A):
    for j, n in enumerate(namen):
        w = np.round(A[:, j], 4); i = np.flatnonzero(w > 0)
        if len(i):
            g = o.vertex_groups.new(name=str(n))
            for x in np.unique(w[i]): g.add(i[w[i] == x].tolist(), float(x), "REPLACE")


def net(naam, V, F, rig, stof=None):
    d = bpy.data.meshes.new(naam); d.from_pydata(V.tolist(), [], F if isinstance(F, list) else F.tolist()); d.shade_smooth(); o = bpy.data.objects.new(naam, d); bpy.context.scene.collection.objects.link(o); o.parent = rig; m = o.modifiers.new("skelet", "ARMATURE"); m.object = rig; m.use_deform_preserve_volume = False          # gewone lineaire skinning, precies wat Unreal ook doet
    for s in stof or []: d.materials.append(s)
    return o


def sleutel(o, naam, D, V):
    if not o.data.shape_keys: o.shape_key_add(name="rust", from_mix=False)
    k = o.shape_key_add(name=naam, from_mix=False); k.data.foreach_set("co", (V + D).astype(np.float32).ravel()); k.value = 0; return k


def stof(naam, kleur, kaart=None, normaal=None, ruw=.6):
    m = bpy.data.materials.get(naam) or bpy.data.materials.new(naam); m.diffuse_color = (*kleur, 1); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*kleur, 1); b.inputs["Roughness"].default_value = ruw; T = m.node_tree
    if kaart:
        for pad, soort in ((kaart, "sRGB"), (normaal, "Non-Color")):
            i = T.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(str(pad), check_existing=True); i.image.colorspace_settings.name = soort
            if soort == "sRGB": T.links.new(i.outputs[0], b.inputs["Base Color"])
            else: s = T.nodes.new("ShaderNodeSeparateColor"); q = T.nodes.new("ShaderNodeCombineColor"); f = T.nodes.new("ShaderNodeMath"); f.operation = "SUBTRACT"; f.inputs[0].default_value = 1; n = T.nodes.new("ShaderNodeNormalMap"); T.links.new(i.outputs[0], s.inputs[0]); T.links.new(s.outputs[0], q.inputs[0]); T.links.new(s.outputs[1], f.inputs[1]); T.links.new(f.outputs[0], q.inputs[1]); T.links.new(s.outputs[2], q.inputs[2]); T.links.new(q.outputs[0], n.inputs["Color"]); T.links.new(n.outputs[0], b.inputs["Normal"])          # kaart staat in de DirectX-stand van Unreal
    return m


def eilanden(n, E):
    k = np.arange(n)
    while True:
        o = k.copy(); np.minimum.at(k, E[:, 0], k[E[:, 1]]); np.minimum.at(k, E[:, 1], k[E[:, 0]]); k = k[k]
        if (o == k).all(): return k


def main():
    uit, prof, lagen, ontwerp, kaarten = sys.argv[sys.argv.index("--") + 1:]; P = importlib.import_module(prof); G = np.load(lagen); basis = Path(bpy.data.filepath); Z = np.load(basis.with_suffix(".npz")); rig = bpy.data.objects["skelet"]; namen = Z["namen"].tolist(); V3 = Z["V3"].astype(float); K = Path(kaarten).resolve()
    with bpy.data.libraries.load(str(Path(ontwerp).resolve()), link=False) as (b, n): n.objects = [q for q in b.objects if q.split(".")[0] in ("huid", "slagtand", "oog", "hoornvlies", "bindvlies", "traanfilm", "wimpers", "nagels_voor", "nagels_achter")]
    D = {o.name: o for o in n.objects}; D["huid"].name = "bronhuid"; h = D["huid"].data; S = h.shape_keys.key_blocks; N = len(h.vertices); rust = co(S["rust"].data, N); oog = {k: co(S[k].data, N) - rust for k in ("oog_half", "oog")}; uv = np.empty(len(h.loops) * 2, np.float32); h.uv_layers["HuidUV"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    kop = [stof("huid_kop", (.37, .33, .29), K / "T_huid_kop_kleur.png", K / "T_huid_kop_normaal.png"), stof("huid_lijf", (.37, .33, .29), K / "T_huid_lijf_kleur.png", K / "T_huid_lijf_normaal.png")]
    r = BS.bouw(rig, P, [f"slurf_{i + 1:02d}" for i in range(P.SLURF["aantal"])], [b.name for b in rig.data.bones if b.name.startswith("staart")])
    W = {2: Z["A2"], 1: Z["A1"]}; W[0] = W[1][np.argsort(G["i1"])[np.searchsorted(np.sort(G["i1"]), G["i0"])]]
    for l in (2, 1, 0):
        i, F = G[f"i{l}"], G[f"f{l}"]; o = net("huid" if l == 2 else f"huid_licht{3 - l - 1}", V3[i], F, rig, kop); geef(o, namen, W[l])
        q = uv.reshape(-1, 4, 2)[G[f"c{l}"], G[f"h{l}"]]; tegel = (q[:, :, 0].mean(1) >= 1).astype(np.int32); q[:, :, 0] -= tegel[:, None]; o.data.uv_layers.new(name="st").data.foreach_set("uv", q.ravel()); o.data.polygons.foreach_set("material_index", tegel); kl = o.data.color_attributes.new("displayColor", "BYTE_COLOR", "POINT"); kl.data.foreach_set("color", Z["kleur"][i].ravel())
        for naam, d in oog.items():
            for k, z in (("L", -1), ("R", 1)): sleutel(o, f"knipper_{'half' if 'half' in naam else 'dicht'}_{k}", np.where((V3[i][:, 1] * z > 0)[:, None], d[i], 0), V3[i])
        if l < 2: o.hide_viewport = o.hide_render = True
        print("NET", o.name, len(V3[i]), "tegel 1:", int(tegel.sum()))
    # harde en natte delen
    from mathutils.kdtree import KDTree
    V2 = V3[G["i2"]]; t = KDTree(len(V2)); [t.insert(p, i) for i, p in enumerate(V2.tolist())]; t.balance(); ns = np.array(namen); ivoor, hoorn, nat, oogs = stof("ivoor", (.80, .72, .56), ruw=.4), stof("nagel", (.33, .28, .22)), stof("nat", (.10, .05, .04), ruw=.2), stof("oog", (.05, .03, .02), ruw=.1)
    for n_, o in sorted(D.items()):
        if n_ == "huid": continue
        d = o.data; sk = d.shape_keys.key_blocks if d.shape_keys else {}; M = np.array(o.matrix_basis); X = lambda k: co(k, len(d.vertices)) @ M[:3, :3].T + M[:3, 3]; V = X(sk["rust"].data if "rust" in sk else d.vertices); wat, k = n_.split("."); goed = np.isfinite(V).all(1); nr = np.cumsum(goed) - 1; F = [[int(nr[v]) for v in p.vertices] for p in d.polygons if goed[list(p.vertices)].all()]; hoek = [l for p in d.polygons if goed[list(p.vertices)].all() for l in p.loop_indices]; V = V[goed]
        q = net(n_.replace(".", "_"), V, F, rig, [dict(slagtand=ivoor, oog=oogs, nagels_voor=hoorn, nagels_achter=hoorn).get(wat, nat)])
        for u in d.uv_layers: a = np.empty(len(d.loops) * 2, np.float32); u.data.foreach_get("uv", a); q.data.uv_layers.new(name=u.name).data.foreach_set("uv", a.reshape(-1, 2)[hoek].ravel())
        A = np.zeros((len(V), len(ns)), np.float32); kol = lambda b: int(np.flatnonzero(ns == b)[0]) if (ns == b).any() else None
        if wat in ("oog", "hoornvlies"): q.vertex_groups.new(name=f"oog_{k}").add(range(len(V)), 1., "REPLACE"); continue
        if wat == "slagtand": A[:, kol("kop")] = 1
        elif wat.startswith("nagels"):          # elke nagel star: gemiddelde van de huid eronder
            e = np.array([x.vertices[:] for x in q.data.edges]); ei = eilanden(len(V), e); w = np.array([W[2][t.find(p)[1]] for p in V.tolist()])
            for x in np.unique(ei): m = ei == x; g = w[m].mean(0); g[g < .02] = 0; A[m] = g / g.sum()
        else: A = np.array([W[2][t.find(p)[1]] for p in V.tolist()])
        geef(q, namen, A)
        for naam in ("oog_half", "oog"):
            if naam in sk: sleutel(q, f"knipper_{'half' if 'half' in naam else 'dicht'}_{k}", X(sk[naam].data)[goed] - V, V)
        print("DEEL", n_, len(V))
    for o in bpy.data.objects:          # knipperen: eerst half, dan dicht, zodat het ooglid over de bol loopt in plaats van erdoorheen
        if o.type == "MESH" and o.data.shape_keys and o.parent == rig:
            for k in "LR":
                for n_, f in (("half", "1-abs(2*min(max(max(a,b),0),1)-1)"), ("dicht", "max(2*min(max(a,b),1)-1,0)")):
                    s = o.data.shape_keys.key_blocks.get(f"knipper_{n_}_{k}")
                    if s: r.drijf(s, "value", f, a=("st_blik", "knipper"), b=(f"st_blik_{k}", "knipper"))
    for o in D.values(): bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True); bpy.context.scene.render.fps = 30; bpy.context.view_layer.update(); f = max((b.matrix.translation - b.bone.matrix_local.translation).length for b in rig.pose.bones); g = max((b.matrix.to_quaternion().rotation_difference(b.bone.matrix_local.to_quaternion()).angle for b in rig.pose.bones if b.bone.use_deform)); print("RUST grootste afwijking mm", round(f * 1e3, 3), "graden", round(float(np.degrees(g)), 4), max(rig.pose.bones, key=lambda b: (b.matrix.translation - b.bone.matrix_local.translation).length).name)
    fouten = [(d_.data_path) for d_ in rig.animation_data.drivers if not d_.driver.is_valid]; print("FOUTE REGELS", fouten[:5], len(rig.animation_data.drivers)); bpy.ops.wm.save_as_mainfile(filepath=str(Path(uit).resolve()), compress=True); print("KLAAR", uit)


if __name__ == "__main__": main()
