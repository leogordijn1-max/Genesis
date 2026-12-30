"""Draait in het spel: meet per vachtgroom en afstand de beeldtijd met een langzaam ronddraaiende camera. Gestart door dier_meting.py."""
import json, math, os, sys, time
from pathlib import Path
import unreal
sys.path.insert(0, os.environ["GENESIS_MAP"]); os.environ["GENESIS_BEELD"] = os.environ["GENESIS_METING"]; import beeld_spel as B
O, UIT, V = B.O, B.UIT, unreal.Vector


def baan(cam, afstand, t):
    """Kwart ronde om het dier op ooghoogte; 'dicht' is 60 cm van de flank."""
    a = math.radians(200 + 90 * t); mid = V(-60, 0, 170)
    if afstand == "dicht": p = V(-50 + 120 * t, 175, 190); r = unreal.Rotator(roll=0, pitch=-3, yaw=-90)
    else: d = float(afstand) * 100; p = mid + V(-math.cos(a) * d, -math.sin(a) * d, 0); r = unreal.MathLibrary.find_look_at_rotation(p, mid)
    cam.set_actor_location_and_rotation(p, r, False, True)


def lod(cam, G, vast=[None]):
    """Zelfde regel als in de kijker: minder haren naarmate de camera verder van de vacht is (Unreal's schermmaat voor haar stopt bij 1 en ziet dichtbij geen verschil)."""
    A = O.get("lod_afstand") or []; o, e, _ = unreal.SystemLibrary.get_component_bounds(G); p = cam.get_actor_location(); d = math.sqrt(sum(max(abs(getattr(p, q) - getattr(o, q)) - getattr(e, q), 0) ** 2 for q in "xyz")) / 100; n = sum(d > a for a in A)
    if A and n != vast[0]: vast[0] = n; B.cmd(f"r.HairStrands.MinLOD {n}")
    return n


def verloop():
    yield 1.; pc = B.GS.get_player_controller(B.wereld(), 0); cam = B.met("meetcamera"); pc.set_view_target_with_blend(cam, 0.); B.stil(pc); cam.camera_component.set_editor_property("constrain_aspect_ratio", False); cam.camera_component.set_field_of_view(70.); B.licht("dag"); G = B.met("dier").get_component_by_class(unreal.GroomComponent); fasen = []; eerste = True
    for v in O["reeks"]:
        [B.cmd(q) for q in O["vast"] + v["opdrachten"]]; h = v["vacht"]; [c.set_visibility(bool(O.get("schillen"))) for c in B.met("dier").get_components_by_class(unreal.StaticMeshComponent) if c.get_name().startswith("schil")]; G.set_visibility(h != "geen"); h != "geen" and G.set_groom_asset(unreal.load_object(None, f"/Game/Genesis/{O['naam']}/GR_{h}.GR_{h}")); baan(cam, "4", .5); yield 8. if eerste else 2.5; eerste = False
        for af in v["afstanden"]:
            baan(cam, af, 0.); lod(cam, G); stap = []; yield 1.; naam = f"{O['label']}_{v['naam']}_{af}"; B.cmd(f"csvprofile startfile={naam}.csv"); B.cmd("csvprofile start"); yield .2; dt = []; begin = time.time(); t0 = vorig = time.perf_counter()
            while (t := time.perf_counter() - t0) < O["duur"]: baan(cam, af, t / O["duur"]); stap.append(lod(cam, G)); yield 0.; nu = time.perf_counter(); dt.append((nu - vorig) * 1000); vorig = nu
            B.cmd("csvprofile stop"); fasen.append(dict(naam=naam, stand=v["naam"], vacht=h, afstand=af, begin=begin, eind=time.time(), lod=sorted(set(stap)), dt=[round(q, 3) for q in dt])); yield .4
    (UIT / f"{O['label']}.json").write_text(json.dumps(fasen), encoding="utf8"); yield .5


B.KLOK.v = verloop()
