"""Rig naar Unreal: schoon skelet, een skeletnet met lichtere standen, vormsleutels, en per proef een beweging met de waarden van de vormsleutels.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/uitvoer.py -- UITMAP PROEFMODULE SOORT      SOORT = net | beweging [01 02 ...]

Schrijft SKM.fbx, SKM_LOD1.fbx, SKM_LOD2.fbx, A_<proef>.fbx en <proef>.json (krommen). Alles in centimeters. De stuurlaag gaat niet mee: elke bot krijgt per beeld zijn uitkomst.
Slagtanden en nagels worden vereenvoudigd (hun detail zit in de normaalkaart). UV's van ogen en hoornvlies komen uit de statische overdracht, zodat dezelfde stoffen passen.
"""
import importlib, json, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import proef as PF
CM = 100.


def botten(r): return [b.name for b in r.data.bones if not b.name.startswith(("st_", "hlp_"))]


def schoon(r):
    """Kopie van alleen de vervormingsbotten in cm, zonder regels. De naam 'Armature' voorkomt een extra bot in Unreal."""
    a = bpy.data.armatures.new("Armature"); o = bpy.data.objects.new("Armature", a); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT")
    for n in botten(r): b = r.data.bones[n]; e = a.edit_bones.new(n); M = b.matrix_local.copy(); M.translation *= CM; e.head, e.tail = (0, 0, 0), (0, b.length * CM, 0); e.matrix = M; e.length = b.length * CM
    for n in botten(r):
        p = r.data.bones[n].parent
        if p: a.edit_bones[n].parent = a.edit_bones[p.name]
    bpy.ops.object.mode_set(mode="OBJECT"); f = max((a.bones[n].matrix_local.to_quaternion().rotation_difference(r.data.bones[n].matrix_local.to_quaternion()).angle for n in botten(r))); assert f < 1e-3, f; return o


def fbx(pad, ob, beweging=False):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active = ob[0]
    bpy.ops.export_scene.fbx(filepath=str(pad), use_selection=True, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, mesh_smooth_type="FACE", use_tspace=False, add_leaf_bones=False, bake_anim=beweging, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0., colors_type="LINEAR", path_mode="STRIP", use_mesh_modifiers=False)


def usd_uv(pad, namen):
    """UV-lagen per hoek uit de statische overdracht: {objectnaam: {laag: uv}} op volgorde van samenvoegen."""
    v = set(bpy.data.objects); bpy.ops.wm.usd_import(filepath=str(pad)); o = next(q for q in bpy.data.objects if q not in v and q.type == "MESH"); U = {}
    for u in o.data.uv_layers: a = np.empty(len(o.data.loops) * 2, np.float32); u.data.foreach_get("uv", a); U[u.name] = a.reshape(-1, 2)
    q = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", q); V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", V); U["_plek"] = V.reshape(-1, 3)[q]
    [bpy.data.objects.remove(q) for q in set(bpy.data.objects) - v]; return U


def draai(A, B):
    """Beste starre draaiing van punten A naar B, met de grootste restfout."""
    a, b = A - A.mean(0), B - B.mean(0); U, _, W = np.linalg.svd(a.T @ b); D = np.diag([1, 1, np.sign(np.linalg.det(U @ W))]); R = (U @ D @ W).T; return R, float(np.linalg.norm(a @ R.T - b, axis=1).max())


def oogas(d, as_rust):
    """Kijkas in de raakruimte van het oogoppervlak, zodat hij meedraait met het oog: st1.y = langs normaal, st2 = langs raaklijn en dwarslijn."""
    d.calc_tangents(uvmap="st"); n = len(d.loops); T, N = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32); s = np.empty(n, np.float32); d.loops.foreach_get("tangent", T); d.loops.foreach_get("normal", N); d.loops.foreach_get("bitangent_sign", s); T, N = T.reshape(-1, 3), N.reshape(-1, 3); B = np.cross(N, T) * s[:, None]; u = np.empty(n * 2, np.float32); d.uv_layers["st1"].data.foreach_get("uv", u); u = u.reshape(-1, 2); u[:, 1] = N @ as_rust; d.uv_layers["st1"].data.foreach_set("uv", u.ravel()); d.uv_layers["st2"].data.foreach_set("uv", np.stack([T @ as_rust, B @ as_rust], 1).astype(np.float32).ravel()); d.free_tangents()


def net(r, uit, statisch):
    A = schoon(r); nat = {"bindvlies": "bindvlies", "wimpers": "wimpers", "traanfilm": "traanfilm"}; Z = np.load(uit / "uv_laag2.npz"); feit = {}
    oog, vlies = usd_uv(statisch / "ogen.usdc", 0), usd_uv(statisch / "hoornvlies.usdc", 0)
    def stof(n): return bpy.data.materials.get("S_" + n) or bpy.data.materials.new("S_" + n)
    for lod, huid in enumerate(("huid", "huid_licht1", "huid_licht2")):
        delen = []; telling = {k: 0 for k in ("oog", "hoornvlies")}
        for bron in [bpy.data.objects[huid]] + sorted((o for o in bpy.data.objects if o.type == "MESH" and o.parent == r and not o.name.startswith("huid")), key=lambda o: o.name):
            o = bron.copy(); o.data = bron.data.copy(); bpy.context.scene.collection.objects.link(o); o.hide_viewport = o.hide_render = False; o.modifiers.clear(); wat = bron.name.split("_")[0]; k = bron.name[-1]; d = o.data
            if d.shape_keys and d.shape_keys.animation_data: d.shape_keys.animation_data_clear()
            if wat == "huid": namen = ["huid_kop", "huid_lijf"]; mi = np.empty(len(d.polygons), np.int32); d.polygons.foreach_get("material_index", mi)
            else: mi = np.zeros(len(d.polygons), np.int32); namen = [{"slagtand": f"tand_{k.lower()}", "nagels": f"nagel_{bron.name.split('_')[1][0]}{k.lower()}", "oog": f"oog_{k.lower()}", "hoornvlies": f"vlies_{k.lower()}"}.get(wat) or nat[wat]]
            if wat == "huid" and lod == 0:
                sl = [i for i, n in enumerate(Z["namen"]) if "slijm" in str(n)]; m = np.isin(Z["mat"], sl); mi[m] = 2; namen.append("slijmvlies")
            d.materials.clear(); [d.materials.append(stof(n)) for n in namen]; d.polygons.foreach_set("material_index", mi)
            if wat in telling:          # uv's van de statische versie, zelfde volgorde L, R
                U = oog if wat == "oog" else vlies; i, n = telling[wat], len(d.loops); telling[wat] += n; as_rust = None; [d.uv_layers.remove(u) for u in list(d.uv_layers)]
                R, fout = draai(U["_plek"][i:i + n], np.array([d.vertices[l.vertex_index].co for l in d.loops])); assert fout < 2e-3, fout; print("OOG", bron.name, "restfout mm", round(fout * 1e3, 3))
                if "st2" in U: as_rust = R @ np.array([*U["st2"][i], U["st1"][i][1]]); as_rust /= np.linalg.norm(as_rust); print("OOGAS", bron.name, as_rust.round(3), "bot", np.round(r.data.bones["oog_" + k].matrix_local.to_3x3().col[1], 3))
                for naam in (q for q in ("st", "st1", "st2") if q in U): d.uv_layers.new(name=naam).data.foreach_set("uv", U[naam][i:i + n].ravel())
            else:
                while len(d.uv_layers) > 1: d.uv_layers.remove(d.uv_layers[-1])
                if len(d.uv_layers): d.uv_layers[0].name = "st"
                else: d.uv_layers.new(name="st")
            if wat in ("slagtand", "nagels", "oog", "hoornvlies") or (lod and wat == "wimpers"):
                f = {"slagtand": .12, "nagels": .5, "oog": .3}.get(wat, .5) * (1, .5, .25)[lod]
                if not d.shape_keys: m = o.modifiers.new("d", "DECIMATE"); m.ratio = f; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
            if wat in telling and as_rust is not None: oogas(d, as_rust)
            if not d.color_attributes: c = d.color_attributes.new("displayColor", "BYTE_COLOR", "POINT"); w = np.ones((len(d.vertices), 4), np.float32); w[:, 2] = 0 if wat != "huid" else 1; c.data.foreach_set("color", w.ravel())
            M = np.array(o.matrix_world); delen.append(o); feit[f"{bron.name}_{lod}"] = len(d.polygons)
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in delen]; bpy.context.view_layer.objects.active = delen[0]; bpy.ops.object.join(); o = delen[0]; o.name = "SKM"; o.parent = None; d = o.data; d.transform(Matrix.Scale(CM, 4), shape_keys=True); d.shade_smooth(); o.parent = A; m = o.modifiers.new("skelet", "ARMATURE"); m.object = A
        d.calc_loop_triangles(); V = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", V); V = V.reshape(-1, 3); feit[f"lod{lod}"] = dict(driehoeken=len(d.loop_triangles), punten=len(V), min=V.min(0).round(2).tolist(), max=V.max(0).round(2).tolist(), sleutels=len(d.shape_keys.key_blocks) - 1, stoffen=[x.name for x in d.materials], uv=[u.name for u in d.uv_layers]); fbx(uit / ("SKM.fbx" if not lod else f"SKM_LOD{lod}.fbx"), [A, o]); print("UITVOER", lod, feit[f"lod{lod}"], flush=True); bpy.data.objects.remove(o)
    feit["botten"] = botten(r); (uit / "rig.json").write_text(json.dumps(feit, indent=1), encoding="utf8")


def beweging(r, uit, PM, kies, fps=30):
    [setattr(o, "hide_viewport", True) for o in bpy.data.objects if o.type == "MESH" and o.name != "huid_licht2"]; L = bpy.data.objects["huid_licht2"]; L.hide_viewport = False; B = botten(r); A = schoon(r); ou = {b: r.data.bones[b].parent.name if r.data.bones[b].parent else None for b in B}; K = [k.name for k in L.data.shape_keys.key_blocks[1:]]; sc = bpy.context.scene; sc.render.fps = fps
    rust = {b: np.array(A.data.bones[b].matrix_local) for b in B}; lok = {b: np.linalg.inv((np.linalg.inv(rust[ou[b]]) if ou[b] else np.eye(4)) @ rust[b]) for b in B}; [setattr(b, "rotation_mode", "QUATERNION") for b in A.pose.bones]
    for naam, rij in PM.PROEVEN.items():
        if kies and naam[:2] not in kies: continue
        t0 = time.time(); n = int(round(rij[-1][0] * fps)) + 1; W = np.zeros((n, len(B), 10)); C = np.zeros((n, len(K))); vorig = {}
        for f in range(n):
            PF.zet(r, PF.tussen(rij, f / fps)); M = {b: np.array(r.pose.bones[b].matrix) for b in B}
            for b in B: M[b][:3, 3] *= CM
            for j, b in enumerate(B):
                loc, q, s = Matrix(lok[b] @ (np.linalg.inv(M[ou[b]]) if ou[b] else np.eye(4)) @ M[b]).decompose()
                if b in vorig and vorig[b].dot(q) < 0: q.negate()
                vorig[b] = q; W[f, j] = (*loc, *q, *s)
            C[f] = [L.data.shape_keys.key_blocks[k].value if not L.data.shape_keys.animation_data else L.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks[k].value for k in K]
        a = bpy.data.actions.new("A_" + naam); A.animation_data_create(); s = a.slots.new("OBJECT", "Armature"); A.animation_data.action = a; A.animation_data.action_slot = s; zak = a.layers.new("l").strips.new(type="KEYFRAME").channelbag(s, ensure=True); fr = np.arange(n, dtype=np.float32)
        for j, b in enumerate(B):
            for pad, k0, m in (("location", 0, 3), ("rotation_quaternion", 3, 4), ("scale", 7, 3)):
                for c in range(m): f = zak.fcurves.new(f'pose.bones["{b}"].{pad}', index=c); f.keyframe_points.add(n); f.keyframe_points.foreach_set("co", np.stack([fr, W[:, j, k0 + c]], 1).astype(np.float32).ravel()); f.keyframe_points.foreach_set("interpolation", np.ones(n, np.int32)); f.update()
        sc.frame_start, sc.frame_end = 0, n - 1; fbx(uit / f"A_{naam}.fbx", [A], True); kr = {k: C[:, i].round(4).tolist() for i, k in enumerate(K) if C[:, i].max() > 1e-4}; (uit / f"A_{naam}.json").write_text(json.dumps(dict(beelden=n, fps=fps, krommen=kr)), encoding="utf8"); print("BEWEGING", naam, n, "beelden", len(kr), "krommen", round(time.time() - t0, 1), "s", flush=True)


def main():
    uit, mod, soort, *kies = sys.argv[sys.argv.index("--") + 1:]; uit = Path(uit).resolve(); uit.mkdir(parents=True, exist_ok=True); r = PF.rig(); bpy.context.scene.unit_settings.scale_length = .01
    if soort.startswith("net"): net(r, uit, Path(soort.partition("=")[2]).resolve())
    else: beweging(r, uit, importlib.import_module(mod), kies)


if __name__ == "__main__": main()
