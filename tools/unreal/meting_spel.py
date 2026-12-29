"""Draait in het spel zelf (UnrealEditor -game -EnablePython). Zet een variant in oplopende aantallen neer en neemt per aantal een stilstaande en een wandelende meting op.

Opdracht komt uit het json-bestand in GENESIS_METING. Gestart door meting.py; niet los bedoeld.
"""
import json, math, os, time, traceback
from pathlib import Path
import unreal

O = json.loads(Path(os.environ["GENESIS_METING"]).read_text(encoding="utf8")); UIT = Path(O["uit"]); V = unreal.Vector; GS = unreal.GameplayStatics; SL = unreal.SystemLibrary


def wereld(): return unreal.find_object(None, O["level"] + "." + O["level"].split("/")[-1])


def cmd(t): SL.execute_console_command(wereld(), t)


def plekken():
    """De klaargezette plekken, op afstand van de camera: de volgorde van tools/unreal/bouw.py."""
    return sorted((a for a in GS.get_all_actors_of_class(wereld(), unreal.Actor) if a.get_class().get_name() == "BP_plek_C"), key=lambda a: int(a.get_name().split("_")[-1]) if a.get_name().split("_")[-1].isdigit() else 0)


def kijk(cam, x, y, z, p, g): cam.set_actor_location_and_rotation(V(x, y, z), unreal.Rotator(roll=0, pitch=p, yaw=g), False, True)


def rust(cam): kijk(cam, -250, 0, 165, -4, 0)


def loop(cam, t):
    """Vaste wandeling van 0 tot 1: 18,5 meter langs en door de groep, met rondkijken. Hangt van tijd af, niet van het aantal beelden."""
    kijk(cam, -250 + 1850 * t, 140 * math.sin(math.pi * t), 165, -4 - 5 * math.sin(math.pi * t), -22 * math.sin(2 * math.pi * t))


def verloop():
    yield 1.; fasen = []; pc = GS.get_player_controller(wereld(), 0); cam = GS.get_all_actors_of_class(wereld(), unreal.CameraActor)[0]; plek = plekken(); c = cam.camera_component; c.set_editor_property("constrain_aspect_ratio", False); c.set_field_of_view(80.); pc.set_view_target_with_blend(cam, 0.); pc.get_controlled_pawn() and pc.get_controlled_pawn().set_actor_hidden_in_game(True); rust(cam); [cmd(q) for q in O["opdrachten"]]
    K = unreal.load_object(None, O["klasse"]) if O["klasse"] else None; staan = []
    if O.get("animatie"): beweging = unreal.load_object(None, O["animatie"])
    for ronde, n in enumerate(O["aantallen"]):
        for q in plek[len(staan):n]:
            h = q.get_component_by_class(unreal.ChildActorComponent); h.set_child_actor_class(K); a = h.get_editor_property("child_actor"); staan.append(a)
            if O.get("animatie"):
                for i, m in enumerate(a.get_components_by_class(unreal.SkeletalMeshComponent)): m.play_animation(beweging, True); m.set_position((len(staan) * .37) % 2., False)
            yield 0.
        rust(cam); yield O["inloop"] if ronde else O["voorwarmen"]
        if not ronde:           # eerst alles een keer laten zien, zodat laden en compileren buiten de meting vallen
            t0 = time.time()
            while (t := (time.time() - t0) / 4.) < 1: loop(cam, t); yield 0.
            rust(cam); yield 2.
        if len(staan) != n: raise RuntimeError(f"{len(staan)} van {n} wezens geplaatst")
        for soort, duur in (("stil", O["stil"]), ("loop", O["loop"]), ("vlak", O["vlak"] if n else 0)):
            if not duur: continue
            if soort == "vlak": kijk(cam, 330, -95, 105, -4, 90); yield 2.          # zwaarste geval: vacht vult het beeld, 60 cm van de lens
            naam = f"{O['naam']}_{n}_{soort}"; f = dict(naam=naam, aantal=n, soort=soort, begin=time.time()); cmd(f"csvprofile startfile={naam}.csv"); cmd("csvprofile start"); yield .3; dt = []; t0 = vorig = time.perf_counter()
            while (t := time.perf_counter() - t0) < duur:
                if soort == "loop": loop(cam, t / duur)
                yield 0.; nu = time.perf_counter(); dt.append((nu - vorig) * 1000); vorig = nu
            (UIT / (O["naam"] + ".hart")).write_text(naam); f["eind"] = time.time(); cmd("csvprofile stop"); f["beeldtijden_ms"] = [round(q, 3) for q in dt]; fasen.append(f); rust(cam); yield .6
        if n == 1 and staan[0].get_component_by_class(unreal.GroomComponent):      # ligt de groom op de huid? In de editor zijn deze grenzen nog nul
            g = {k: SL.get_component_bounds(staan[0].get_component_by_class(q))[:2] for k, q in (("groom", unreal.GroomComponent), ("huid", unreal.MeshComponent))}; fasen.append(dict(soort="grenzen", **{k: [round(getattr(o, a) + t * getattr(e, a), 1) for t in (-1, 1) for a in "xyz"] for k, (o, e) in g.items()}))
        for naam, x, y, z, p, g in O.get("fotos", {}).get(str(n), []):
            kijk(cam, x, y, z, p, g); yield O["fotowacht"]; cmd(f'HighResShot 1920x1080 filename="{(UIT / (O["naam"] + "_" + naam + ".png")).as_posix()}"'); yield .8
    if O.get("reeks"):          # overgangen tussen trappen: langzaam achteruit, elk beeld op vaste afstand
        for i, d in enumerate(O["reeks"]): kijk(cam, 330 - d, 0, 110, 0, 0); yield .35; cmd(f'HighResShot 1920x1080 filename="{(UIT / f"{O["naam"]}_reeks{i:03d}.png").as_posix()}"'); yield .15
    (UIT / (O["naam"] + ".json")).write_text(json.dumps(fasen), encoding="utf8"); yield 1.


class Klok:
    def __init__(s): s.v = verloop(); s.tot = 0.; s.h = unreal.register_ticker_callback(s.tik)
    def tik(s, dt):
        if s.v is None: return False
        if time.perf_counter() < s.tot: return True          # niets teruggeven betekent voor Unreal: afmelden
        try: s.tot = time.perf_counter() + next(s.v)
        except StopIteration: s.v = None; unreal.log("METING KLAAR"); cmd("quit")
        except Exception: s.v = None; (UIT / (O["naam"] + ".fout")).write_text(traceback.format_exc(), encoding="utf8"); unreal.log_error(traceback.format_exc()); cmd("quit")
        return s.v is not None


(UIT / (O["naam"] + ".hart")).write_text("gestart"); KLOK = Klok()
