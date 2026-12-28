"""Proef: wat levert QuadriFlow, de ingebouwde automatische retopologie, op bij v005?

blender -b models/local/mammoth-v005.blend --python-exit-code 1 -P tools/retopo/proef_quadriflow.py -- UIT.blend [vlakken]
QuadriFlow krijgt een lichtere kopie, want op de volle sculpt is het traag en geheugenhongerig.
Een kopie via Voxel Remesh werd geweigerd (niet gesloten genoeg), Decimate houdt de gesloten huid heel.
"""
import sys, time, json
import bpy, bmesh, numpy as np
uit, n = sys.argv[sys.argv.index("--") + 1], int((sys.argv[sys.argv.index("--") + 2:] or [12000])[0])
bron = bpy.data.objects["huid"]; o = bron.copy(); o.data = bron.data.copy(); o.name = "quadriflow"; bpy.context.scene.collection.objects.link(o)
bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
m = o.modifiers.new("licht", "DECIMATE"); m.ratio = .08; bpy.ops.object.modifier_apply(modifier=m.name); t = time.time()
print("QF", bpy.ops.object.quadriflow_remesh(mode="FACES", target_faces=n, use_mesh_symmetry=False, use_preserve_sharp=False, seed=1), round(time.time() - t, 1), "s")
bm = bmesh.new(); bm.from_mesh(o.data)
v = np.array([len(q.link_edges) for q in bm.verts]); c = np.array([q.co for q in bm.verts])
print("QF", json.dumps(dict(vlakken=len(bm.faces), vierhoeken=sum(len(f.verts) == 4 for f in bm.faces), polen=int((v != 4).sum()), open=sum(e.is_boundary for e in bm.edges),
      polen_slurf=int(((v != 4) & (c[:, 0] < -2.15) & (c[:, 2] < 1.8)).sum()), polen_onderbenen=int(((v != 4) & (c[:, 2] < 1.1) & (c[:, 0] > -1.2)).sum()))))
bpy.ops.wm.save_as_mainfile(filepath=uit, compress=True)
