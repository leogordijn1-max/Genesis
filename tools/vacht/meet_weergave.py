"""Meet de previewprofielen in een echt Blender-venster: opbouwtijd, beeldjes per seconde bij draaien, videogeheugen en werkgeheugen. Sluit zichzelf af en slaat niets op.

blender DIER.blend -P tools/vacht/meet_weergave.py -- UITMAP [profiel,profiel]
"""
import json, subprocess, sys, time
from pathlib import Path
import bpy
from mathutils import Quaternion
W = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(W), str(W / "dier"), str(W / "vacht")]
import beeld, weergave, kijkvenster

a = sys.argv[sys.argv.index("--") + 1:]; uit = Path(a[0]).resolve(); uit.mkdir(parents=True, exist_ok=True); rij = a[1].split(",") if len(a) > 1 else ["Performance", "Balanced", "Quality"]; js = uit / "weergave.json"


def vram(): return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split()[0])


def meet():
    if not rij: bpy.ops.wm.quit_blender(); return None
    naam = rij.pop(0); w = bpy.context.window_manager.windows[0]; g = next(x for x in w.screen.areas if x.type == "VIEW_3D"); r3 = g.spaces.active.region_3d; T = json.loads(js.read_text()) if js.exists() else {}
    with bpy.context.temp_override(window=w, area=g, region=next(x for x in g.regions if x.type == "WINDOW")):
        t = time.time(); weergave.kies(naam); bpy.context.view_layer.update(); bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1); bouw = time.time() - t; bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=20); q = r3.view_rotation.copy(); t = time.time(); n = 0
        while n < 60 and time.time() - t < 12: r3.view_rotation = Quaternion((0, 0, 1), .01 * (n % 30)) @ q; bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1); n += 1
        fps = n / (time.time() - t); r3.view_rotation = q; bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=40); bpy.ops.screen.screenshot(filepath=str(uit / f"weergave_{naam.replace(' ', '_')}.png"))
    dg = bpy.context.evaluated_depsgraph_get(); h = sum(len(o.evaluated_get(dg).data.curves) for o in weergave.lagen()); T[naam] = dict(haren=h, opbouw_s=round(bouw, 1), beelden_per_s=round(fps, 1), vram_mb=vram(), ram_mb=beeld.geheugen(), venster=[g.width, g.height]); js.write_text(json.dumps(T, indent=1)); print("WEERGAVE", naam, T[naam], flush=True); return .5


bpy.app.timers.register(meet, first_interval=25)
