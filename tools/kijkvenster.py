"""Zet een zojuist geopend kijkvenster klaar: materiaalweergave, kop in beeld, knoppen voor de vachtweergave. Slaat niets op.

blender KIJKKOPIE.blend -P tools/kijkvenster.py
Zijbalk (toets N) > Vacht: Performance, Balanced, Quality, Final Render, en Studiorender in bestanden met een camera.
"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent / "vacht")); import weergave


class VACHT_OT_weergave(bpy.types.Operator):
    bl_idname = "genesis.vachtweergave"; bl_label = "Vachtweergave"; bl_description = "Aantal haren in het werkvenster. De render blijft op 100%"; naam: bpy.props.StringProperty()

    def execute(self, context): weergave.kies(self.naam, context.scene); return {"FINISHED"}


class VACHT_PT_weergave(bpy.types.Panel):
    bl_label = "Vachtweergave"; bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "Vacht"

    @classmethod
    def poll(cls, context): return weergave.SLEUTEL in context.scene

    def draw(self, context):
        k = self.layout.column(align=True); nu = context.scene[weergave.SLEUTEL]
        for i, (n, _, _) in enumerate(weergave.PROFIELEN): k.operator("genesis.vachtweergave", text=weergave.LABEL[i], depress=i == nu).naam = n
        if context.scene.camera: self.layout.operator("render.render", text="Studiorender (F12)", icon="RENDER_STILL")


def klaar():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type != "VIEW_3D": continue
            s = a.spaces.active; r = s.region_3d; s.shading.type = "MATERIAL"; s.overlay.show_overlays = False; s.clip_start = .02; r.view_perspective = "PERSP"
            if weergave.SLEUTEL in bpy.context.scene: r.view_location = (-1.0, -.1, 1.55); r.view_distance = 7.6
            else: r.view_location = (-2.0, -.1, 2.0); r.view_distance = 3.6
            r.view_rotation = Vector((-1, -.95, .10)).to_track_quat("Z", "Y")
    return None


for k in (VACHT_OT_weergave, VACHT_PT_weergave):
    if not hasattr(bpy.types, k.__name__): bpy.utils.register_class(k)
bpy.app.timers.register(klaar, first_interval=1.5)
