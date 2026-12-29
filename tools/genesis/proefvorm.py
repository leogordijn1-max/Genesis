"""Technische proefvorm: een romp op drie poten, in meters en met de neus naar +x. Geen dier en geen startpunt voor een dier.

Alles eraan is anders dan bij de mammoet (aantal voeten, eenheid, kijkrichting), dus een vaste mammoetwaarde in een algemene module valt hier door de mand.
blender -b --factory-startup --python-exit-code 1 -P tools/genesis/proefvorm.py -- UIT.blend [vacht]
"""
import sys
from pathlib import Path
import numpy as np
T = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(T / "mammoet"), str(T)]
import sdf

POTEN = ((.42, 0.), (-.34, .20), (-.34, -.20))


class Driepoot:
    def __call__(self, p):
        x, y, z = p; d = sdf.ellipsoide(p, (0, 0, .95), (.70, .34, .36))
        for a, b in POTEN:
            r = np.hypot(x - a, y - b) - (.085 + .03 * np.exp(-(z / .06) ** 2)); d = sdf.smin(d, np.maximum(np.maximum(r, z - .9), -z) , .06)
        return d


def spec(): return dict(paden=[str(T / "mammoet"), str(T), str(T / "genesis")], klasse="proefvorm:Driepoot", args=())


def main():
    import bpy, genesis
    from genesis import vormbouw
    a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); V, F, _ = vormbouw.huid(spec(), .022, (-.85, -.50, -.06), (.85, .50, 1.45), eenheid=.007, grond=0.)
    m = bpy.data.meshes.new("huid"); m.from_pydata(V.tolist(), [], F.tolist()); m.shade_smooth(); o = bpy.data.objects.new("huid", m); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(island_margin=.01); bpy.ops.object.mode_set(mode="OBJECT"); s = bpy.data.materials.new("proefhuid"); s.use_nodes = True; s.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.12, .09, .07, 1); m.materials.append(s)
    if "vacht" in a:
        with genesis.groep("vacht"): import groom, profielen.wolf as wolf; groom.maak(o, wolf)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[0]).resolve()), compress=True); print("PROEFVORM", len(V), "punten")


if __name__ == "__main__": main()
