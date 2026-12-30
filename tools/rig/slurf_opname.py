"""Zet de berekende slurfproeven als bewerkbare opname in een rigbestand.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/slurf_opname.py -- UIT.blend GEGEVENS.json SIMMAP PROEFMODULE

Er komt een tweede skelet `slurf_opname` bij met een actie per proef (slurf_<proef>). De slurf- en vingerbotten van de rig nemen die stand over zolang de eigenschap `slurf_opname` op het rig-object 1 is; op 0 werkt de gewone besturing.
De lichaamsactie van dezelfde proef heet zoals proef.py hem maakt. Kies beide acties om een proef af te spelen. Een sleutel per beeld bij 30 beelden per seconde.
"""
import importlib, json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import proef as PF
NAAM = "slurf_opname"


def main():
    uit, geg, sim, mod = sys.argv[sys.argv.index("--") + 1:]; J = json.loads(Path(geg).read_text(encoding="utf8")); P = importlib.import_module(mod).P; r = PF.rig(); N = J["botten"] + J["vingerbotten"]; a = bpy.data.armatures.new(NAAM); o = bpy.data.objects.new(NAAM, a); r.users_collection[0].objects.link(o); a.display_type = "STICK"; o.show_in_front = True; o.matrix_world = r.matrix_world
    [q.select_set(False) for q in bpy.context.view_layer.objects]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT")
    for n in N: b = r.data.bones[n]; e = a.edit_bones.new(n); e.head, e.tail = (0, 0, 0), (0, b.length, 0); e.matrix = b.matrix_local; e.length = b.length
    bpy.ops.object.mode_set(mode="OBJECT"); r[NAAM] = 1.; r.id_properties_ui(NAAM).update(min=0., max=1., description="1 = berekende slurf, 0 = eigen besturing")
    for n in N:
        p = r.pose.bones[n]; c = p.constraints.new("COPY_TRANSFORMS"); c.name = NAAM; c.target, c.subtarget = o, n; d = c.driver_add("influence").driver; d.type = "AVERAGE"; v = d.variables.new(); v.targets[0].id = r; v.targets[0].data_path = f'["{NAAM}"]'; o.pose.bones[n].rotation_mode = "QUATERNION"
    I = {n: r.data.bones[n].matrix_local.inverted() for n in N}; o.animation_data_create()
    for naam in P:
        T = np.load(Path(sim) / f"{naam}.npz")["T"][::2]; act = bpy.data.actions.new("slurf_" + naam); act.use_fake_user = True; o.animation_data.action = act; F = len(T); K = np.empty((F, 2)); K[:, 0] = np.arange(F)
        for j, n in enumerate(N):
            W = np.empty((F, 10)); vorig = None
            for f in range(F):
                l, q, s = (I[n] @ Matrix(T[f, j].tolist())).decompose()
                if vorig and q.dot(vorig) < 0: q.negate()
                vorig = q; W[f] = [*l, *q, *s]
            for k, (pad, i) in enumerate([("location", i) for i in range(3)] + [("rotation_quaternion", i) for i in range(4)] + [("scale", i) for i in range(3)]):
                fc = act.fcurve_ensure_for_datablock(o, f'pose.bones["{n}"].{pad}', index=i); fc.keyframe_points.add(F); K[:, 1] = W[:, k]; fc.keyframe_points.foreach_set("co", K.ravel()); fc.update()
        print("OPNAME", naam, F, flush=True)
    t = bpy.data.texts.new("LEES_slurf_opname"); t.write(__doc__)
    # nameten: komt de rig uit op wat de kern berekende?
    n0 = "10_takje_pakken" if "10_takje_pakken" in P else list(P)[0]; o.animation_data.action = bpy.data.actions["slurf_" + n0]; l = [x for x in bpy.data.actions if x.name.endswith(n0) and not x.name.startswith("slurf_")]
    if l: r.animation_data_create(); r.animation_data.action = l[0]
    T = np.load(Path(sim) / f"{n0}.npz")["T"][::2]; sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 0, len(T) - 1; fout = 0.
    for f in (0, len(T) // 2, len(T) * 4 // 5): sc.frame_set(f); fout = max(fout, max(float(np.abs(np.array(r.pose.bones[n].matrix) - T[f, j]).max()) for j, n in enumerate(N)))
    print("OPNAME fout", round(fout * 1e3, 3), "mm"); assert fout < 2e-3, fout; bpy.ops.wm.save_as_mainfile(filepath=str(Path(uit).resolve()), compress=True)


main()
