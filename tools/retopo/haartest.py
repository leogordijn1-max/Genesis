"""Proef: volgen Hair Curves de huid als die buigt? Plaatst losse proefharen op de vervormtest en meet de haarwortels.

blender -b VERVORMTEST.blend --python-exit-code 1 -P tools/retopo/haartest.py -- UIT.blend [aantal]
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from vervorm import co, faces, groep, HOUDING
from huid import uv_van


def main():
    a = sys.argv[sys.argv.index("--") + 1:]; uit = Path(a[0]).resolve(); N = int(a[1]) if len(a) > 1 else 6000; k = 6; sc = bpy.context.scene; sc.frame_set(1)
    if uit.exists(): raise SystemExit("Bestaat al: %s" % uit)
    o = bpy.data.objects["mammoet_huid"]; o.modifiers["Multires"].levels = 1; F0 = faces(o.data); V0 = co(o.data); U = uv_van(o.data); dicht, lang = groep(o, "vacht_dichtheid"), groep(o, "vacht_lengte")
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V1, F1, U1 = co(me), faces(me), uv_van(me); r = np.random.default_rng(7)
    # laag 1 heeft vier vlakken per basisvlak: kies daar plekken op, gewogen met oppervlak en dichtheid
    w4 = lambda w: np.repeat(w[F0].mean(1), 4); n = np.cross(V1[F1[:, 2]] - V1[F1[:, 0]], V1[F1[:, 3]] - V1[F1[:, 1]]) / 2; A = np.linalg.norm(n, axis=1); n /= np.maximum(A, 1e-12)[:, None]
    p = A * (w4(dicht) > .5); f = r.choice(len(F1), N, p=p / p.sum()); s, t = r.random((2, N, 1)) * .8 + .1; meng = lambda Q: (1 - s) * (1 - t) * Q[:, 0] + s * (1 - t) * Q[:, 1] + s * t * Q[:, 2] + (1 - s) * t * Q[:, 3]
    # De node verschuift elk haar met (huid nu - rest_position). De wortel hoort dus op rest_position en niet op de Multires-huid.
    rp = np.empty(len(V1) * 3, np.float32); me.attributes["rest_position"].data.foreach_get("vector", rp); rp = rp.reshape(-1, 3).astype(float)
    P, uv = meng(rp[F1[f]]), meng(U1[f]); L = (.05 + .45 * w4(lang)[f])[:, None]; neer = np.array([.25, 0, -1.0]); d = n[f] * .55 + (neer - (n[f] @ neer)[:, None] * n[f]) * .8; d /= np.linalg.norm(d, axis=1)[:, None]
    q = np.linspace(0, 1, k)[None, :, None]; punten = P[:, None] + d[:, None] * q * L[:, None] + np.array([0, 0, -.35]) * q ** 2 * L[:, None]
    c = bpy.data.hair_curves.new("proefharen"); c.surface = o; c.surface_uv_map = "UVMap"; c.add_curves([k] * N); c.position_data.foreach_set("vector", punten.astype(np.float32).ravel())
    c.attributes.new("surface_uv_coordinate", "FLOAT2", "CURVE").data.foreach_set("vector", uv.astype(np.float32).ravel()); c.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.tile(np.linspace(.0016, .0003, k), N).astype(np.float32))
    h = bpy.data.objects.new("proefharen", c); o.users_collection[0].objects.link(h); h.parent = o
    m = bpy.data.materials.new("proefhaar"); m.diffuse_color = (.28, .13, .05, 1); b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.20, .09, .035, 1); b.inputs["Roughness"].default_value = .6; c.materials.append(m)
    g = bpy.data.node_groups.new("volg_de_huid", "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    i, v, u = g.nodes.new("NodeGroupInput"), g.nodes.new("GeometryNodeDeformCurvesOnSurface"), g.nodes.new("NodeGroupOutput"); g.links.new(i.outputs[0], v.inputs[0]); g.links.new(v.outputs[0], u.inputs[0]); h.modifiers.new("volg_de_huid", "NODES").node_group = g
    o.add_rest_position_attribute = True; uitslag = {}
    for naam, fr in HOUDING.items():
        sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); e = h.evaluated_get(dg).data; x = np.empty(len(e.points) * 3, np.float32); e.position_data.foreach_get("vector", x); x = x.reshape(N, k, 3).astype(float)
        em = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); boom = BVHTree.FromPolygons(co(em).tolist(), faces(em).tolist()); a_ = np.array([boom.find_nearest(z)[3] for z in x[:, 0].tolist()]) * 1000; basis = x[:, 0].copy() if naam == "rust" else basis; verplaatst = np.linalg.norm(x[:, 0] - basis, axis=1)
        uitslag[naam] = dict(wortel_mediaan_mm=round(float(np.median(a_)), 2), wortel_p99_mm=round(float(np.quantile(a_, .99)), 2), wortel_max_mm=round(float(a_.max()), 1), bewogen_haren=int((verplaatst > .01).sum()), grootste_verplaatsing_m=round(float(verplaatst.max()), 2)); print("HAAR", naam, json.dumps(uitslag[naam]))
    sc.frame_set(1); uit.with_suffix(".json").write_text(json.dumps(uitslag, indent=1), encoding="utf8"); bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True)


if __name__ == "__main__": main()
