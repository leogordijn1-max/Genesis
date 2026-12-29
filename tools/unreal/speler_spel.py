"""Draait in het spel: houdt bij waar de speler staat en kijkt. Gestart door toets_speler.py."""
import json, os, time
from pathlib import Path
import unreal
UIT = Path(os.environ["GENESIS_SPELER"]); GS = unreal.GameplayStatics; T0 = time.time(); RIJ = []; FOTO = []


def tik(dt):
    w = unreal.find_object(None, "/Game/Genesis/Lab/L_testlab.L_testlab"); p = GS.get_player_pawn(w, 0)
    if not p: return True
    l = p.get_actor_location(); r = GS.get_player_controller(w, 0).get_control_rotation(); c = GS.get_player_camera_manager(w, 0).get_camera_location(); RIJ.append([round(q, 2) for q in (time.time(), l.x, l.y, l.z, r.pitch, r.yaw, c.z)])
    if len(RIJ) % 10 == 0: (UIT / "speler.json").write_text(json.dumps(dict(soort=p.get_class().get_name(), rij=RIJ)), encoding="utf8")
    for naam in ("begin", "eind"):
        if (UIT / ("foto-" + naam)).is_file() and naam not in FOTO: FOTO.append(naam); unreal.SystemLibrary.execute_console_command(w, f'HighResShot 1920x1080 filename="{(UIT / f"speler_{naam}.png").as_posix()}"')
    if (UIT / "foto-stop").is_file(): unreal.SystemLibrary.execute_console_command(w, "quit"); return False
    return True


HAAK = unreal.register_ticker_callback(tik)
