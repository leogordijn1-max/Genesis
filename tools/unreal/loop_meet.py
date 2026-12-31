"""Meet in het spel wat lopen kost. Wordt door loop_spel.py geladen; gestart door looplab.py meet. Elk dier heeft zijn eigen voeten, stralen en slurf."""
import json, time
import loop_spel as L, unreal
from loop_spel import B, O, UIT, S, SKC


def dieren(n):
    uit = [B.met("dier")]; K = uit[0].get_class()
    for i, q in enumerate(sorted(B.GS.get_all_actors_with_tag(B.wereld(), "plek"), key=lambda q: (q.get_actor_location().x, q.get_actor_location().y))):
        h = q.get_component_by_class(unreal.ChildActorComponent); a = h.get_editor_property("child_actor"); wil = i < n - 1
        if wil != (a is not None): h.set_child_actor_class(K if wil else None); a = h.get_editor_property("child_actor")
        if wil: uit.append(a)
    return uit


def leefbeest(a, i, D):
    """Levende dieren in de leefwereld: samen in beeld, elk met eigen zaad."""
    global WE; import leef_spel as LS
    if i == 0: WE = LS.Wereld()
    d = LS.Leefbeest(a, WE, i, *((0., 0., 0.), (3., 8., .4), (9., -1.5, -.2), (12., 7.5, .3), (16., -7., 0.), (19., 14., .2), (22., 0., -.3), (-9., 9., 2.4))[i], samen=D[0].d if i else None); d.d.brein.plan = ["wandelen", "eten"]; return d


def verloop():
    yield 1.; L.klaar(B.GS.get_player_controller(B.wereld(), 0), "400000"); yield 6.; F = []
    for v in O["reeks_meting"]:
        for a in dieren(v["dieren"]): a.get_component_by_class(SKC).set_editor_property("disable_post_process_blueprint", v["rig"] == "uit")
        yield .5; A = dieren(v["dieren"])
        for a in A: g = a.get_component_by_class(unreal.GroomComponent); v["vacht"] != "geen" and B.haar(g, v["vacht"] if a is A[0] else v.get("vacht_ver", v["vacht"])); L.haarveer(g, aan=v["vacht"] == "400000" and v["zwaai"]); g.set_visibility(v["vacht"] != "geen"); a.get_component_by_class(SKC).set_forced_lod(v["net"])
        yield .8; D = []
        for i, a in enumerate(A):
            if v["rig"] == "uit": D.append(None); a.set_actor_location(unreal.Vector(0, 0, 0), False, True); continue
            d = leefbeest(a, i, D) if O.get("wereldmap") else L.Dier(a, 14 + 7 * (i // 2), (0, 4.6)[i % 2] + 0.); d.l.zet(**S.STANDEN[v["rig"]]); d.l.loop(gVeer=v["veer"]); D.append(d)
        nep = type("N", (), dict(k=L.GR.Koers(L.PG), z=0.))(); volg = L.Volg(D[0] or nep); volg.zet(v["beeld"], .1, True); n = v["naam"]; af = time.perf_counter() + 3.5; dt, py = [], []; begin = time.time(); aan = False; vorig = time.perf_counter()
        while True:
            nu = time.perf_counter()
            if not aan and nu > af: aan = True; af = nu + O["duur"]; B.cmd(f"csvprofile startfile={n}.csv"); B.cmd("csvprofile start"); begin = time.time()
            elif aan and nu > af: break
            d_ = min(max(nu - vorig, .001), .034); aan and dt.append((nu - vorig) * 1000); vorig = nu
            if O.get("wereldmap"): P = WE.prikkels(d_); [(d.leef(d_, P), d.spul()) for d in D if d]
            else: [d.stap(d_, v=v["v"]) for d in D if d]
            volg.zet(v["beeld"], d_); py.append((time.perf_counter() - nu) * 1000); yield 0.
        B.cmd("csvprofile stop"); F.append(dict(v, begin=begin, eind=time.time(), dt=[round(q, 3) for q in dt], python_ms=round(sum(py) / len(py), 3))); (UIT / "meet.json").write_text(json.dumps(F), encoding="utf8"); yield .6
    yield .5


class Klok:
    def __init__(s): s.v, s.tot = verloop(), 0.
    def __call__(s, dt):
        if time.perf_counter() < s.tot: return True
        try: s.tot = time.perf_counter() + next(s.v); return True
        except StopIteration: B.cmd("quit"); return False


S.bewaak(Klok())
