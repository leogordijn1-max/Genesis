"""Film van testbewegingen, beeld voor beeld uit Unreal met vaste tijdstap. Blender voegt de beelden samen tot mp4.

python tools/unreal/rig_film.py RIGNAAM profiel.json UIT.mp4 LIJST.json [breed=1280] [fps=24] [vacht=400000]
LIJST: [{"proef": "04_voorpoot_op", "beeld": "r_schuin", "van": 0, "tot": 4, "tekst": "Voorpoot op", "vacht": true}, ...]; camera's staan in het profiel.
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; AANLOOP = 24          # beelden zonder opname: laat texturen, licht en vacht tot rust komen


def in_spel():
    import unreal; sys.path.insert(0, str(H)); import beeld_spel as B; B.KLOK.v = None; O = B.O; F = O["fps"]; plan = [(q, k) for q in O["lijst"] for k in range(-AANLOOP, int(round((q["tot"] - q["van"]) * F)))]; S = dict(i=-90, log=[])
    def tik(dt):
        i = S["i"]; S["i"] += 1
        try:
            if i == -80:
                pc = B.GS.get_player_controller(B.wereld(), 0); w = pc.get_controlled_pawn(); w.set_actor_tick_enabled(False); B.stil(pc); pc.set_view_target_with_blend(B.met("meetcamera"), 0.); [B.cmd(q) for q in O["opdrachten"]]; B.licht("dag"); B.haar(B.met("dier").get_component_by_class(unreal.GroomComponent), O["vacht"]); B.met("dier").get_component_by_class(unreal.SkeletalMeshComponent).set_forced_lod(1)
            if i < 0: return True
            if i >= len(plan): (B.UIT / "film.json").write_text(json.dumps(S["log"])); B.cmd("quit"); return False
            q, k = plan[i]; D = B.met("dier"); c = D.get_component_by_class(unreal.SkeletalMeshComponent)
            if k == -AANLOOP: B.camera(q["beeld"]); D.get_component_by_class(unreal.GroomComponent).set_visibility(q.get("vacht", True)); B.houding(D, q["proef"], q["van"])
            c.set_position(q["van"] + max(k, 0) / F, False)
            if k >= 0: n = f"b{len(S['log']):05d}"; S["log"].append(n); unreal.SystemLibrary.execute_console_command(B.wereld(), f'Shot filename="{(B.UIT / (n + ".png")).as_posix()}"')
        except Exception:
            import traceback; (B.UIT / "beeld.fout").write_text(traceback.format_exc(), encoding="utf8"); B.cmd("quit"); return False
        return True
    unreal.register_ticker_callback(tik)


def in_blender(uit, map_, lijst, fps):
    import bpy; sc = bpy.context.scene; L = json.loads(Path(lijst).read_text(encoding="utf8")); P = sorted(Path(map_).resolve().glob("b*.png")); im = bpy.data.images.load(str(P[0])); sc.render.resolution_x, sc.render.resolution_y = im.size; sc.render.resolution_percentage = 100; sc.render.fps = int(fps); sc.view_settings.view_transform = "Standard"; E = sc.sequence_editor_create(); T = E.strips if hasattr(E, "strips") else E.sequences; s = T.new_image("film", str(P[0]), 1, 1); [s.elements.append(p.name) for p in P[1:]]; s.frame_final_duration = len(P); f = 1
    for q in L:
        n = int(round((q["tot"] - q["van"]) * int(fps))); w = [k for k in ("length", "frame_end") if k in T.bl_rna.functions["new_effect"].parameters.keys()][0]; t = T.new_effect("t", "TEXT", 2, frame_start=f, **{w: n if w == "length" else f + n}); t.text = q["tekst"]; t.font_size = 30; t.location = (.02, .04); t.use_shadow = True
        for a, v in (("anchor_x", "LEFT"), ("anchor_y", "BOTTOM"), ("alignment_x", "LEFT")):
            if hasattr(t, a): setattr(t, a, v)
        f += n
    sc.frame_start, sc.frame_end = 1, len(P); r = sc.render; r.image_settings.media_type = "VIDEO"; r.image_settings.file_format = "FFMPEG"; g = r.ffmpeg; g.format = "MPEG4"; g.codec = "H264"; g.constant_rate_factor = "MEDIUM"; g.ffmpeg_preset = "GOOD"; r.filepath = str(Path(uit).resolve()); r.use_file_extension = False; bpy.ops.render.render(animation=True)


def main(naam, profiel, uit, lijst, *k):
    sys.path.insert(0, str(H)); import unreal as U, gpuwacht; k = dict(q.split("=", 1) for q in k); fps, breed = int(k.get("fps", 24)), int(k.get("breed", 1280)); m = U.UIT / "rig_film"; shutil.rmtree(m, ignore_errors=True); m.mkdir(parents=True); L = json.loads(Path(lijst).read_text(encoding="utf8")); n = sum(int(round((q["tot"] - q["van"]) * fps)) for q in L); P = json.loads(Path(profiel).read_text(encoding="utf8")); S = P["kwaliteit"]["ULTRA"]["opdrachten"]; gpuwacht.verbied(S)
    j = m / "opdracht.json"; j.write_text(json.dumps(dict(naam=naam, profiel=str(Path(profiel).resolve()), uit=str(m), level="/Game/Genesis/Lab/L_MammothRigLab", rig=True, viewerlicht=True, breed=breed, wacht=1, fps=fps, vacht=k.get("vacht", "400000"), lijst=L, opdrachten=S + ["DisableAllScreenMessages"], reeks=[])), encoding="utf8"); t = time.time()
    with gpuwacht.Wacht():
        p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), "/Game/Genesis/Lab/L_MammothRigLab", "-game", "-EnablePython", "-windowed", f"-ResX={breed}", f"-ResY={breed * 9 // 16}", "-ForceRes", "-NoSound", "-nosplash", "-unattended", "-BENCHMARK", f"-FPS={fps}", f"-ExecCmds=py {Path(__file__).resolve().as_posix()}", f"-abslog={m / 'film.log'}"], env={**os.environ, "GENESIS_BEELD": str(j)})
        try: p.wait(90 + n * .4)
        except subprocess.TimeoutExpired: p.kill(); print("TE LANG, gestopt")
    er = len(list(m.glob("b*.png"))); print(f"{er}/{n} beelden in {time.time() - t:.0f}s", (m / "beeld.fout").read_text(encoding="utf8") if (m / "beeld.fout").is_file() else "")
    if er != n: raise SystemExit(1)
    Path(uit).unlink(missing_ok=True); blender = os.environ.get("BLENDER") or str(sorted(Path("C:/Program Files/Blender Foundation").glob("*/blender.exe"))[-1]); r = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", __file__, "--", uit, str(m), lijst, str(fps)], capture_output=True, text=True, errors="replace"); print(uit, Path(uit).stat().st_size // 1024 if Path(uit).is_file() else r.stdout[-900:] + r.stderr[-900:], "kB")


if "GENESIS_BEELD" in os.environ and "--" not in sys.argv and "bpy" not in sys.modules: in_spel()
elif __name__ == "__main__": in_blender(*sys.argv[-4:]) if "--" in sys.argv else main(*sys.argv[1:]) if len(sys.argv) > 4 else sys.exit(__doc__)
