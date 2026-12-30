"""Draait in het spel: beelden tijdens draaien, stilstaand op dezelfde plek en acht keer na elkaar. Gestart door beweging.py."""
import json, os, sys, time
import unreal
sys.path.insert(0, os.environ["GENESIS_MAP"]); os.environ["GENESIS_BEELD"] = os.environ["GENESIS_METING"]; import dier_meting_spel as D
B, O, UIT = D.B, D.O, D.UIT


def foto(n): B.cmd(f'Shot filename="{(UIT / n).as_posix()}.png"')


def verloop():
    yield 1.; pc = B.GS.get_player_controller(B.wereld(), 0); cam = B.met("meetcamera"); pc.set_view_target_with_blend(cam, 0.); B.stil(pc); cam.camera_component.set_editor_property("constrain_aspect_ratio", False); cam.camera_component.set_field_of_view(70.); B.licht("dag"); G = B.met("dier").get_component_by_class(unreal.GroomComponent); eerste = True
    for v in O["reeks"]:
        [B.cmd(q) for q in O["vast"] + v["opdrachten"]]; G.set_groom_asset(unreal.load_object(None, f"/Game/Genesis/{O['naam']}/GR_{v['vacht']}.GR_{v['vacht']}")); n = v["naam"]; D.baan(cam, "2.5", .4); yield 8. if eerste else 3.; eerste = False
        for i in range(61): D.baan(cam, "2.5", .4 + i / 60 * .22 * .5); yield 0.          # 20 graden per seconde bij 60 beelden per seconde
        foto(f"{n}_draai"); D.baan(cam, "2.5", .51); yield 2.; foto(f"{n}_stil"); yield .6
        for i in range(8): foto(f"{n}_f{i}"); yield .12
        for a in O["afstanden"]: D.baan(cam, str(a), .5); yield 1.5; foto(f"{n}_a{a}"); yield .4
    yield 1.


B.KLOK.v = verloop()
