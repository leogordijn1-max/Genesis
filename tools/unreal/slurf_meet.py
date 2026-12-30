"""Meet beeldtijd en rekentijd van de slurfbesturing in het spel. Wordt door slurf_spel.py geladen; gestart door slurflab.py meet.
Elke meting: proef 18 (alles beweegt) in een lus met een vaste camera; rig: uit (de animatie van fase 8A, nabewerking uit), of een kwaliteitsstand. dieren: extra kopieen met hun eigen slurf en contact."""
import json, time
import slurf_spel as S, unreal
from slurf_spel import B, O, UIT, Proef, SKC
V = unreal.Vector


def dieren(n):
    """Zorgt voor n dieren: het dier van het level plus kopieen op de lege plekken."""
    uit = [B.met("dier")]; K = uit[0].get_class()
    for i, q in enumerate(sorted(B.GS.get_all_actors_with_tag(B.wereld(), "plek"), key=lambda q: (q.get_actor_location().x, -abs(q.get_actor_location().y), q.get_actor_location().y))):
        h = q.get_component_by_class(unreal.ChildActorComponent); a = h.get_editor_property("child_actor"); wil = i < n - 1
        if wil != (a is not None): h.set_child_actor_class(K if wil else None); a = h.get_editor_property("child_actor")
        if wil: uit.append(a)
    return uit


def verloop():
    yield 1.; pc = B.GS.get_player_controller(B.wereld(), 0); S.klaar(pc, "400000"); G = B.met("dier").get_component_by_class(unreal.GroomComponent); yield 6.; fasen = []
    for v in O["reeks_meting"]:
        [B.cmd(q) for q in v["opdrachten"]]
        for a in dieren(v["dieren"]): a.get_component_by_class(SKC).set_editor_property("disable_post_process_blueprint", v["rig"] == "uit")          # hierna kan Unreal een kopie opnieuw opbouwen, dus daarna pas opzoeken
        yield .5; A = dieren(v["dieren"])
        [B.haar(a.get_component_by_class(unreal.GroomComponent), v["vacht"]) for a in A if v["vacht"] != "geen"]; [a.get_component_by_class(unreal.GroomComponent).set_visibility(v["vacht"] != "geen") for a in A]; P = []; yield .5
        for a in A:
            c = a.get_component_by_class(SKC); c.set_forced_lod(v["net"]); s = S.Slurf(a)
            if v["rig"] == "uit": B.houding(a, O["proef"], 0.); c.play(True); P.append(None)
            else: yield .1; s.rig(); s.zet(**S.STANDEN[v["rig"]]); P.append(Proef(s, O["proef"], dingen=a is A[0]))
        S.kijk(v["beeld"]); n = v["naam"]; af = time.perf_counter() + 2.5; dt, py = [], []; begin = time.time(); aan = False; vorig = time.perf_counter()
        while True:
            nu = time.perf_counter()
            if not aan and nu > af: aan = True; af = nu + O["duur"]; B.cmd(f"csvprofile startfile={n}.csv"); B.cmd("csvprofile start"); begin = time.time()
            elif aan and nu > af: break
            d = min(max(nu - vorig, .001), .034); aan and dt.append((nu - vorig) * 1000); vorig = nu
            for i, p in enumerate(P):
                if p and not p.stap(d): P[i] = Proef(p.s, O["proef"], dingen=not i)
            py.append((time.perf_counter() - nu) * 1000); yield 0.
        B.cmd("csvprofile stop"); fasen.append(dict(v, begin=begin, eind=time.time(), dt=[round(q, 3) for q in dt], python_ms=round(sum(py) / len(py), 3))); (UIT / "meet.json").write_text(json.dumps(fasen), encoding="utf8"); yield .6
    yield .5


class Klok:
    def __init__(s): s.v, s.tot = verloop(), 0.
    def __call__(s, dt):
        if time.perf_counter() < s.tot: return True
        try: s.tot = time.perf_counter() + next(s.v); return True
        except StopIteration: B.cmd("quit"); return False


S.bewaak(Klok())
