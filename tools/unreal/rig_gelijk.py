"""Staat het dier in Unreal in precies dezelfde houding als in Blender? Vergelijkt per testhouding de plek van elk bot en de sterkte van elke correctievorm.

python tools/unreal/rig_gelijk.py RIGNAAM profiel.json RIG.blend PROEFMODULE UIT.json     (alles; Blender eerst, dan Unreal)
"""
import json, os, subprocess, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent


def in_blender(mod, uit):
    import bpy, importlib; sys.path[:0] = [str(H.parent / "rig"), str(H.parent / "rig/profielen")]; import proef as PF; PM = importlib.import_module(mod); r = PF.rig(); [setattr(o, "hide_viewport", o.name != "huid_licht2") for o in bpy.data.objects if o.type == "MESH"]; L = bpy.data.objects["huid_licht2"]; B = [b.name for b in r.data.bones if not b.name.startswith(("st_", "hlp_"))]; R = []
    for n, rij in PM.PROEVEN.items():
        for t in sorted({rij[1][0], rij[len(rij) // 2][0], rij[-1][0] / 2.3}):          # sleutels en een moment onderweg
            t = round(t * 30) / 30; PF.zet(r, PF.tussen(rij, t)); K = L.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks; R.append(dict(proef=n, t=t, bot={b: [round(c * 100, 3) for c in (r.matrix_world @ r.pose.bones[b].head)] for b in B}, vorm={k.name: round(k.value, 4) for k in K[1:]}))
    Path(uit).write_text(json.dumps(R), encoding="utf8")


def in_spel():
    import unreal; sys.path.insert(0, str(H)); import beeld_spel as B; R = json.loads(Path(B.O["blender"]).read_text(encoding="utf8"))
    def verloop():
        yield 2.; D = B.met("dier"); c = D.get_component_by_class(unreal.SkeletalMeshComponent); w = B.GS.get_player_controller(B.wereld(), 0).get_controlled_pawn(); w.set_actor_tick_enabled(False); T = D.get_actor_transform(); uit = []
        for q in R:
            B.houding(D, q["proef"], q["t"]); yield .12; i = c.get_anim_instance(); P = {b: T.inverse_transform_location(c.get_socket_location(b)) for b in q["bot"]}; uit.append(dict(proef=q["proef"], t=q["t"], bot={b: [round(p.x, 3), round(-p.y, 3), round(p.z, 3)] for b, p in P.items()}, vorm={k: round(i.get_curve_value(k), 4) for k in q["vorm"]}))
        (B.UIT / "gelijk.json").write_text(json.dumps(uit), encoding="utf8"); yield .3
    B.KLOK.v = verloop()


def main(naam, profiel, blend, mod, uit):
    sys.path.insert(0, str(H)); import unreal as U, gpuwacht; m = U.UIT / "rig_gelijk"; m.mkdir(parents=True, exist_ok=True); bl = m / "blender.json"; doel = m / "gelijk.json"; [q.unlink(missing_ok=True) for q in (bl, doel, m / "beeld.fout")]; blender = os.environ.get("BLENDER") or str(sorted(Path("C:/Program Files/Blender Foundation").glob("*/blender.exe"))[-1])
    r = subprocess.run([blender, "-b", blend, "--python-exit-code", "1", "-P", __file__, "--", "blender", mod, str(bl)], capture_output=True, text=True, errors="replace")
    if not bl.is_file(): raise SystemExit((r.stdout + r.stderr)[-900:])
    j = m / "opdracht.json"; j.write_text(json.dumps(dict(naam=naam, profiel=str(Path(profiel).resolve()), uit=str(m), level="/Game/Genesis/Lab/L_MammothRigLab", rig=True, breed=960, wacht=1, opdrachten=[], reeks=[], blender=str(bl))), encoding="utf8")
    with gpuwacht.Wacht():
        p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), "/Game/Genesis/Lab/L_MammothRigLab", "-game", "-EnablePython", "-windowed", "-ResX=640", "-ResY=360", "-RenderOffscreen", "-NoSound", "-nosplash", "-unattended", f"-ExecCmds=py {Path(__file__).resolve().as_posix()}", f"-abslog={m / 'spel.log'}"], env={**os.environ, "GENESIS_BEELD": str(j)})
        try: p.wait(110)
        except subprocess.TimeoutExpired: p.kill()
    if not doel.is_file(): raise SystemExit((m / "beeld.fout").read_text(encoding="utf8") if (m / "beeld.fout").is_file() else f"zie {m / 'spel.log'}")
    A, B = json.loads(bl.read_text(encoding="utf8")), json.loads(doel.read_text(encoding="utf8")); S = {}
    for a, b in zip(A, B):
        d = {k: sum((x - y) ** 2 for x, y in zip(v, b["bot"][k])) ** .5 * 10 for k, v in a["bot"].items()}; k = max(d, key=d.get); v = max((abs(a["vorm"][n] - b["vorm"][n]), n) for n in a["vorm"]); o = S.setdefault(a["proef"], dict(bot_mm=0., bot="", vorm=0., welke="")); d[k] > o["bot_mm"] and o.update(bot_mm=round(d[k], 3), bot=k); v[0] > o["vorm"] and o.update(vorm=round(v[0], 4), welke=v[1])
    Path(uit).write_text(json.dumps(S, indent=1), encoding="utf8"); [print(f"{n:24s} bot {q['bot_mm']:.2f} mm {q['bot']}  vorm {q['vorm']:.3f} {q['welke']}") for n, q in S.items()]; g = max(q["bot_mm"] for q in S.values()) < 1 and max(q["vorm"] for q in S.values()) < .03; print("GOED" if g else "FOUT", "Unreal gelijk aan Blender"); sys.exit(not g)


if "GENESIS_BEELD" in os.environ and "--" not in sys.argv and "bpy" not in sys.modules: in_spel()
elif __name__ == "__main__": in_blender(*sys.argv[-2:]) if "--" in sys.argv else main(*sys.argv[1:]) if len(sys.argv) == 6 else sys.exit(__doc__)
