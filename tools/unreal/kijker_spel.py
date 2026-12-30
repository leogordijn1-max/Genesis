"""Draait in het spel: schrijft de stand van de kijker weg en maakt foto's op verzoek. Gestart door toets_kijker.py."""
import json, os, time
from pathlib import Path
import unreal
UIT = Path(os.environ["GENESIS_KIJKER"]); GS = unreal.GameplayStatics; RIJ = []; FOTO = set(); N = os.environ.get("GENESIS_LEVEL", "L_MammothShowcase"); W = f"/Game/Genesis/Lab/{N}.{N}"; RIG = "Rig" in N



def naam(s):
    """Naam van de animatie die nu speelt. Het veld animation_data blijft leeg als een blauwdruk PlayAnimation aanroept."""
    n = s.get_anim_instance(); a = n and hasattr(n, "get_animation_asset") and n.get_animation_asset(); return a.get_name() if a else ""


def tik(dt):
    w = unreal.find_object(None, W); p = w and GS.get_player_pawn(w, 0)
    if not p: return True
    l = p.get_actor_location(); r = p.get_control_rotation(); v = {k: p.get_editor_property(k) for k in ("licht", "stand", "vlieg", "tekst", "meten", "snelheid", "standnaam", "lichtnaam", "lod") + (("proef", "houding", "traag", "loopt", "kaal", "skelet", "proefnaam") if RIG else ())}; G = GS.get_all_actors_with_tag(w, "dier")[0].get_component_by_class(unreal.GroomComponent); g = G.get_editor_property("groom_asset"); o, e, _ = unreal.SystemLibrary.get_component_bounds(G); c = GS.get_player_camera_manager(w, 0).get_camera_location(); af = sum(max(abs(getattr(c, q) - getattr(o, q)) - getattr(e, q), 0) ** 2 for q in "xyz") ** .5 / 100; z = GS.get_all_actors_with_tag(w, "zon")[0]; pp = [str(a.tags[0]) for a in GS.get_all_actors_of_class(w, unreal.PostProcessVolume) if a.get_editor_property("enabled")]
    if RIG: s = GS.get_all_actors_with_tag(w, "dier")[0].get_component_by_class(unreal.SkeletalMeshComponent); v.update(tijd=round(s.get_position(), 3), speelt=s.is_playing(), beweging=naam(s), vacht_aan=G.is_visible(), binding=getattr(G.get_editor_property("binding_asset"), "get_name", str)(), net_lod=s.get_forced_lod())
    RIJ.append(dict(t=time.time(), x=l.x, y=l.y, z=l.z, oog=GS.get_player_camera_manager(w, 0).get_camera_location().z, pitch=r.pitch, yaw=r.yaw, groom=g.get_name(), pad=g.get_path_name(), afstand=round(af, 3), zon=round(z.light_component.intensity, 2), pp=pp, **v))
    if len(RIJ) % 8 == 0:
        try: (UIT / "kijker.tmp").write_text(json.dumps(RIJ[-4000:]), encoding="utf8"); os.replace(UIT / "kijker.tmp", UIT / "kijker.json")
        except PermissionError: pass          # de toets leest net; over acht beelden weer
    for f in UIT.glob("foto-*"):
        if f.name not in FOTO: FOTO.add(f.name); unreal.SystemLibrary.execute_console_command(w, f'Shot showui filename="{(UIT / (f.name[5:] + ".png")).as_posix()}"')
    if (UIT / "stop").is_file(): unreal.SystemLibrary.execute_console_command(w, "quit"); return False
    return True


HAAK = unreal.register_ticker_callback(tik)
