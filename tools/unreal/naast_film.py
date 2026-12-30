"""Zet twee reeksen beelden naast elkaar in een film, met een kop boven elke helft. Voor vergelijkingen met dezelfde camera, belichting en beweging.

blender -b --factory-startup --python-exit-code 1 -P tools/unreal/naast_film.py -- UIT.mp4 MAP_LINKS KOP_LINKS MAP_RECHTS KOP_RECHTS LIJST.json [fps=30] [sla=0]
LIJST: zoals bij slurflab film (tekst, van, tot). sla = aantal beelden vooraan overslaan.
"""
import json, sys
from pathlib import Path
import bpy
a = sys.argv[sys.argv.index("--") + 1:]; uit, ml, kl, mr, kr, lijst = a[:6]; k = dict(q.split("=") for q in a[6:]); fps, sla = int(k.get("fps", 30)), int(k.get("sla", 0)); B, BH, KOP, VOET = 960, 540, 60, 60
sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 2 * B, BH + KOP + VOET, 100, fps; sc.view_settings.view_transform = "Standard"; T = sc.sequence_editor_create(); T = T.strips if hasattr(T, "strips") else T.sequences; w = [q for q in ("length", "frame_end") if q in T.bl_rna.functions["new_effect"].parameters.keys()][0]; n = 0
for i, m in enumerate((ml, mr)):
    P = sorted(Path(m).resolve().glob("b*.png"))[sla:]; n = n or len(P); assert len(P) == n, "de reeksen zijn niet even lang"; s = T.new_image(f"film{i}", str(P[0]), 1 + i, 1); [s.elements.append(p.name) for p in P[1:]]; s.frame_final_duration = n; b = s.elements[0].orig_width or 1280; s.blend_type = "ALPHA_OVER"; t = s.transform; t.scale_x = t.scale_y = B / b if s.elements[0].orig_width else .75; t.offset_x = (i - .5) * B; t.offset_y = (VOET - KOP) / 2


def tekst(s, x, y, f, d, g):
    t = T.new_effect("t", "TEXT", 4 if y > .5 else 3, frame_start=f, **{w: d if w == "length" else f + d}) if y < .5 or x < .5 else T.new_effect("t", "TEXT", 5, frame_start=f, **{w: d if w == "length" else f + d}); t.text, t.font_size, t.location = s, g, (x, y)
    for q, v in (("anchor_x", "CENTER"), ("anchor_y", "CENTER"), ("alignment_x", "CENTER")): hasattr(t, q) and setattr(t, q, v)


tekst(kl, .25, 1 - KOP / 2 / r.resolution_y, 1, n, 30); tekst(kr, .75, 1 - KOP / 2 / r.resolution_y, 1, n, 30); f = 1 - sla
for q in json.loads(Path(lijst).read_text(encoding="utf8")):
    d = int(round((q["tot"] - q["van"]) * fps)); f >= 1 and tekst(q["tekst"], .5, VOET / 2 / r.resolution_y, f, d, 28); f += d
sc.frame_start, sc.frame_end = 1, n; r.image_settings.media_type = "VIDEO"; r.image_settings.file_format = "FFMPEG"; g = r.ffmpeg; g.format, g.codec, g.constant_rate_factor, g.ffmpeg_preset = "MPEG4", "H264", "MEDIUM", "GOOD"; r.filepath = str(Path(uit).resolve()); r.use_file_extension = False; bpy.ops.render.render(animation=True); print("GOED", uit, n)
