"""Zet berekende loopproeven als bewerkbare opname in een rigbestand.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/gang_opname.py -- UIT.blend SIMMAP PROEFMODULE PROEF [PROEF ...]

Er komt een skelet `gang_opname` bij met een actie per proef (loop_<proef>), een sleutel per beeld bij 30 beelden per seconde. Alle botten van de rig volgen het zolang de eigenschap `gang_opname` op het rig-object 1 is; op 0 werkt de gewone besturing weer.
De spieren staan als eigenschappen (spier_...) op hetzelfde object, in dezelfde actie; de vormsleutels van de huid lezen die. Kiest u een andere actie, dan loopt dus alles mee.
"""
import importlib, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import proef as PF
NAAM = "gang_opname"


def main():
    uit, sim, mod, *kies = sys.argv[sys.argv.index("--") + 1:]; P = importlib.import_module(mod).P; r = PF.rig(); Z0 = np.load(Path(sim) / f"{kies[0]}.npz"); N = [str(b) for b in Z0["botten"] if str(b) in r.data.bones]; ix = [list(map(str, Z0["botten"])).index(n) for n in N]; a = bpy.data.armatures.new(NAAM); o = bpy.data.objects.new(NAAM, a); r.users_collection[0].objects.link(o); a.display_type = "STICK"; o.matrix_world = r.matrix_world
    [q.select_set(False) for q in bpy.context.view_layer.objects]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT")
    for n in N: b = r.data.bones[n]; e = a.edit_bones.new(n); e.head, e.tail = (0, 0, 0), (0, b.length, 0); e.matrix = b.matrix_local; e.length = b.length
    bpy.ops.object.mode_set(mode="OBJECT"); r[NAAM] = 1.; r.id_properties_ui(NAAM).update(min=0., max=1., description="1 = berekend lopen, 0 = eigen besturing")
    for n in N:
        c = r.pose.bones[n].constraints.new("COPY_TRANSFORMS"); c.name = NAAM; c.target, c.subtarget = o, n; d = c.driver_add("influence").driver; d.type = "AVERAGE"; v = d.variables.new(); v.targets[0].id = r; v.targets[0].data_path = f'["{NAAM}"]'; o.pose.bones[n].rotation_mode = "QUATERNION"
    sp = [k.name for k in bpy.data.objects["huid"].data.shape_keys.key_blocks if k.name.startswith("spier_")]
    for s in sp:
        o[s] = 0.
        for h in ("huid", "huid_licht1", "huid_licht2"): d = bpy.data.objects[h].data.shape_keys.key_blocks[s].driver_add("value").driver; d.type = "AVERAGE"; v = d.variables.new(); v.targets[0].id = o; v.targets[0].data_path = f'["{s}"]'
    I = {n: r.data.bones[n].matrix_local.inverted() for n in N}; o.animation_data_create()
    for naam in kies:
        Z = np.load(Path(sim) / f"{naam}.npz"); T, S = Z["T"][::2], Z["S"][::2]; act = bpy.data.actions.new("loop_" + naam); act.use_fake_user = True; o.animation_data.action = act; F = len(T); K = np.empty((F, 2)); K[:, 0] = np.arange(F)
        def baan(pad, i, w, groep=None):
            if np.ptp(w) < 1e-6: w = w[:1]
            fc = act.fcurve_ensure_for_datablock(o, pad, index=i); fc.keyframe_points.add(len(w)); K[:len(w), 1] = w; fc.keyframe_points.foreach_set("co", K[:len(w)].ravel()); fc.update()
        for n, j in zip(N, ix):
            W = np.empty((F, 10)); vorig = None
            for f in range(F):
                l, q, s = (I[n] @ Matrix(T[f, j].tolist())).decompose()
                if vorig and q.dot(vorig) < 0: q.negate()
                vorig = q; W[f] = [*l, *q, *s]
            for k, (pad, i) in enumerate([("location", i) for i in range(3)] + [("rotation_quaternion", i) for i in range(4)] + [("scale", i) for i in range(3)]): baan(f'pose.bones["{n}"].{pad}', i, W[:, k])
        for s in sp: _, k, w, z = s.split("_"); baan(f'["{s}"]', 0, S[:, (dict(L=0, R=2)[z] + (w == "voor")) * 4 + int(k)])
        print("OPNAME", naam, F, flush=True)
    t = bpy.data.texts.new("LEES_gang_opname"); t.write(__doc__); naam = "06_normaal" if "06_normaal" in kies else kies[0]; o.animation_data.action = bpy.data.actions["loop_" + naam]; T = np.load(Path(sim) / f"{naam}.npz")["T"][::2]; sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 0, len(T) - 1; fout = 0.
    for f in (0, len(T) // 2, len(T) * 4 // 5): sc.frame_set(f); fout = max(fout, max(float(np.abs(np.array(r.pose.bones[n].matrix) - T[f, j]).max()) for n, j in zip(N, ix)))
    print("OPNAME fout", round(fout * 1e3, 3), "mm, spier", [round(bpy.data.objects["huid"].data.shape_keys.key_blocks[s].value, 2) for s in sp[:4]]); assert fout < 2e-3, fout; bpy.ops.wm.save_as_mainfile(filepath=str(Path(uit).resolve()), compress=True)


main()
