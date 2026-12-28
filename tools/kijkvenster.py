"""Zet een zojuist geopend kijkvenster klaar: materiaalweergave, kop in beeld. Slaat niets op.

blender KIJKKOPIE.blend -P tools/kijkvenster.py
"""
import bpy
from mathutils import Vector


def klaar():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type != "VIEW_3D": continue
            s = a.spaces.active; r = s.region_3d; s.shading.type = "MATERIAL"; s.overlay.show_overlays = False; s.clip_start = .02; r.view_perspective = "PERSP"; r.view_location = (-2.0, -.1, 2.0); r.view_distance = 3.6; r.view_rotation = Vector((-1, -.95, .10)).to_track_quat("Z", "Y")
    return None


bpy.app.timers.register(klaar, first_interval=1.5)
