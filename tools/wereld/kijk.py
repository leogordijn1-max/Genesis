"""Zet een geopend wereldbestand klaar: camerabeeld, rustige weergave en een renderknop. Slaat niets op.

blender WERELD.blend -P tools/wereld/kijk.py
"""
import bpy


class WERELD_PT_paneel(bpy.types.Panel):
    bl_label = "Wereld"; bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "Wereld"

    def draw(self, context):
        k = self.layout.column(); s = context.space_data; k.prop(s.shading, "type", text="Weergave"); k.operator("view3d.view_camera", text="Camerabeeld aan of uit", icon="CAMERA_DATA"); k.prop(context.scene.view_settings, "exposure", text="Belichting"); k.prop(context.scene.camera.data, "lens", text="Brandpunt"); k.operator("render.render", text="Render (F12)", icon="RENDER_STILL").use_viewport = False


def klaar():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == "VIEW_3D": s = a.spaces.active; s.shading.type = "MATERIAL"; s.shading.use_scene_lights = True; s.shading.use_scene_world = True; s.overlay.show_overlays = False; s.clip_start = .05; s.clip_end = 90000; s.region_3d.view_perspective = "CAMERA"; s.region_3d.view_camera_zoom = 20


if not hasattr(bpy.types, "WERELD_PT_paneel"): bpy.utils.register_class(WERELD_PT_paneel)
bpy.app.timers.register(klaar, first_interval=1.5)
