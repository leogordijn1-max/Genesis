"""Draait in het spel (L_MammothLocomotionLab): laat het dier lopen. Gestart door looplab.py.

`Dier` is de brug tussen het rijgedrag (tools/rig/gang_regie.py) en de Control Rig: elk beeld gaan plek, koers, snelheid en tijdstap samen naar de actor en de rig. Voor elk viervoeterprofiel bruikbaar.
Soorten: speel (loop_speel.py), film (vaste tijdstap, beelden wegschrijven), gelijk (standen wegschrijven om met Python te vergelijken), meet (loop_meet.py).
"""
import importlib, json, math, re, sys
from pathlib import Path
import unreal
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "rig"), str(H.parent / "rig/profielen")]
import slurf_spel as S, gang_regie as GR, proeven_gang as PM
from slurf_spel import B, O, UIT, RG, SKC, vs, rij, fs, wereld
T = importlib.import_module(O.get("terrein", "terrein")); PG = importlib.import_module(O.get("gang", "mammoet_gang")); WM = O.get("wereldmap", "/Game/Genesis/LoopWereld"); SX0, SX1 = getattr(T.Wereld, "SNEEUW_X", (-30., 24.))
V = unreal.Vector; ZN = unreal.DrawDebugTrace.NONE; VIS = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; SLURF = dict(krul=6., tonus=.55, traag=.6, zwaar=1., wrijving=.6)
CAM = dict(zij=((0, -9.5, 1.5), (0, 0, 1.45), 42), voor=((-9.5, -1.2, 1.7), (0, 0, 1.5), 45), achter=((9.5, -1.2, 1.7), (0, 0, 1.45), 45), schuin=((-7.2, -7.4, 2.0), (-.3, 0, 1.45), 40), schuinachter=((7.0, -6.6, 2.2), (0, 0, 1.4), 40), laag=((-.2, -5.2, .7), (0, 0, .75), 38), voet=((-2.0, -3.4, .45), (-.85, -.4, .3), 42), hiel=((2.6, -3.0, .5), (1.2, -.3, .35), 42), ver=((-9.5, -12., 4.2), (0, 0, 1.2), 40), kop=((-6.0, -3.6, 2.3), (-2.0, 0, 1.9), 42), schouder=((-1.6, -5.0, 2.0), (-.55, 0, 1.75), 45))


def grond(x, y, z=0.):
    """Hoogte van wat er op (x, y) ligt, in meters."""
    r = unreal.SystemLibrary.line_trace_single(B.wereld(), V(x * 100, -y * 100, z * 100 + 250), V(x * 100, -y * 100, z * 100 - 400), VIS, False, [], ZN, True); return z if r is None else r.to_tuple()[4].z / 100


class Lijf(S.Slurf):
    """Schrijft en leest de variabelen van CR_Loop. Getallen van het lopen heten g..., de rest is de slurf."""
    def loop(s, **w):
        r = s.rig()
        for k, v in w.items():
            t = vs(v) if isinstance(v, tuple) else fs(v)
            if s.oud.get(k) != t: r.set_variable_from_string(k, t); s.oud[k] = t
    def getal(s, naam): return [float(x) for x in S.GETAL.findall(s.rig().get_variable_as_string(naam))]
    def vec(s, naam):
        """Losse vector; Unreal schrijft die anders op dan een rij vectoren."""
        t = s.rig().get_variable_as_string(naam); a = [float(x) for x in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", t)]
        if len(a) != 3: raise ValueError(f"{naam}: {t!r}")
        return a
    def wis(s): s.loop(gKlaar=0.); s.r.set_variable_from_string("KLAAR", "0.0"); s.oud.pop("gKlaar", None)


class Dier:
    def __init__(s, actor, x=0., y=0., koers=0.):
        s.a, s.l = actor, Lijf(actor); s.k = GR.Koers(PG, x, y, koers); s.z = grond(x, y); s.hel = 0.; s.over = {}; s.los = [0] * 4; s.in_sneeuw = False; s.l.rig(); s.l.rust(); s.l.zet(**SLURF); s.zet(1 / 60); s.l.wis()
    def naar(s, x, y, koers): s.k = GR.Koers(PG, x, y, koers); s.z = grond(x, y, 3.); s.hel = 0.; s.zet(1 / 60); s.l.wis()
    def zet(s, dt):
        k = s.k; s.a.set_actor_location_and_rotation(V(k.x * 100, -k.y * 100, s.z * 100), unreal.Rotator(roll=0, pitch=0, yaw=-math.degrees(k.koers)), False, False); s.l.loop(gDt=dt, gPlek=(k.x, k.y, s.z), **k.invoer())
    def stap(s, dt, vast=None, **wens):
        """Een beeld verder. wens: v, zij, draai, nood. vast: functie (x, y) -> hoogte, in plaats van stralen."""
        k, g = s.k, vast or (lambda x, y: grond(x, y, s.z)); c, q, e = math.cos(k.koers), math.sin(k.koers), .4; h = (g(k.x - e * c, k.y - e * q) - g(k.x + e * c, k.y + e * q)) / (2 * e); s.hel = h if vast else s.hel + (h - s.hel) * min(dt / .25, 1.); k.stap(dt, **wens, helling=s.hel)
        if not vast:          # rotsen en palen: twee cirkels, schouders en heupen
            for d in (-.9, 1.0): dx, dy = T.vrij(k.x + d * math.cos(k.koers), k.y + d * math.sin(k.koers), .80); k.x += dx * min(6 * dt, 1.); k.y += dy * min(6 * dt, 1.)
        s.z = g(k.x, k.y); s.zet(dt); s.sneeuw()
    def sneeuw(s):
        """Hoger optillen in de sneeuw, en een afdruk waar een voet neerkomt."""
        y0, y1 = T.Wereld.SNEEUW; nu = y0 - 1 < s.k.y < y1 + 1 and SX0 - 1 < s.k.x < SX1 + 1
        if nu != s.in_sneeuw: s.in_sneeuw = nu; m = s.l.getal("gMaat"); f = PG.GANG; m[10], m[11] = (f["hoog_v"] + T.Wereld.DIEP * .8, f["hoog_a"] + T.Wereld.DIEP * .75) if nu else (f["hoog_v"], f["hoog_a"]); s.l.r.set_variable_from_string("gMaat", rij(fs, m))
        if not nu: return
        los = [int(v) for v in s.l.getal("gLos")]; P = s.l.rijen("gVP", 3) if los != s.los else None
        for i in range(4):
            if P and s.los[i] and not los[i]: spoor(*P[i][:2])
        s.los = los


def spoor(x, y):
    y0, y1 = T.Wereld.SNEEUW; u, v = (x - SX0) / (SX1 - SX0), (-y + y1 + .6) / (y1 - y0 + 1.2)
    if not (0 < u < 1 and 0 < v < 1): return
    rt = unreal.load_object(None, WM + "/RT_spoor.RT_spoor"); R = unreal.RenderingLibrary; c, m, x_ = R.begin_draw_canvas_to_render_target(B.wereld(), rt); p = unreal.Vector2D(u * m.x, v * m.y); px = m.x / (SX1 - SX0)
    if c is None: return          # zonder videokaart (gelijk) is er niets om op te tekenen
    for r, d, w in ((.40, 0., .25), (.37, 0., .7), (.34, 0., 1.), (.315, .25, .9), (.295, .6, .5), (.275, .85, .1), (.25, 1., 0.)): c.draw_polygon(None, p, unreal.Vector2D(r * px, r * px), 32, unreal.LinearColor(d, w, 0, 1))
    R.end_draw_canvas_to_render_target(B.wereld(), x_)


def maat(d, variant):
    """Andere gangvariant op hetzelfde dier (mammoet_leeft.VARIANTEN), voor vergelijkingen."""
    global PG
    if variant is None: return
    import mammoet_gang as A8, gang_kern as K; basis = importlib.import_module(O["gang"]); PG = type("P", (), {**{k: getattr(basis, k) for k in dir(basis) if k.isupper()}, "GANG": {**A8.GANG, **basis.VARIANTEN[variant]}, **(dict(WACHT=0., SAMEN=0.) if variant == "A" else {})}); d.l.r.set_variable_from_string("gMaat", rij(fs, [float(PG.GANG[k]) for k in K.MAAT]))


class Proef:
    """Een proef uit proeven_gang. Rekent terug waar het dier moet beginnen om op t = 0 bij `start` te zijn."""
    def __init__(s, dier, naam, dt=1 / 60):
        s.d, s.p, s.naam, s.dt = dier, PM.P[naam], naam, dt; p = s.p; s.t0 = -p.get("aanloop", 0.) - 1.; s.f, s.F1 = int(round(s.t0 / dt)), int(round(p["duur"] / dt)); s.tl = GR.Tijdlijn(p); x, y, h = p["start"]; W = T.Wereld()
        if p.get("aanloop"):
            q, z = GR.Koers(PG, x, y, h), GR.Tijdlijn(p)
            for f in range(s.f, 0): t = f * dt; q.stap(dt, **({} if t < s.t0 + 1 else z.wens(t, q)))
            x, y = 2 * x - q.x, 2 * y - q.y
        s.g = W.grond; dier.naar(x, y, h)
        if p.get("slurf"): dier.l.zet(**p["slurf"])
    def stap(s):
        t = s.f * s.dt; s.t = t; s.d.stap(s.dt, s.g, **({} if t < s.t0 + 1 else s.tl.wens(t, s.d.k))); s.f += 1; return s.f <= s.F1


class Volg:
    """Camera die met het dier meeloopt zonder zijn schommelen over te nemen."""
    def __init__(s, d): s.d = d; s.h = d.k.koers; s.z = d.z
    def zet(s, naam, dt, hard=False):
        k = s.d.k; f = 1. if hard else 1 - math.exp(-dt / .6); vast = isinstance(naam, str) and naam.startswith("vast:"); naam = naam[5:] if vast else naam; s.h += 0. if vast and not hard else (k.koers - s.h) * f; s.z += (s.d.z - s.z) * f; p, d, br = CAM[naam] if isinstance(naam, str) else naam; c, q = math.cos(s.h), math.sin(s.h); g = lambda a: wereld((k.x + a[0] * c - a[1] * q, k.y + a[0] * q + a[1] * c, s.z + a[2])); p, d = g(p), g(d); m = B.met("meetcamera"); m.camera_component.set_field_of_view(math.degrees(2 * math.atan(18 / br))); m.set_actor_location_and_rotation(p, unreal.MathLibrary.find_look_at_rotation(p, d), False, True)


HAAR = dict(stijf=5., demp=.3, lucht=.02, mee=.25, draai=.4, bot="borst_1", aan=True)


def haarveer(g, **w):
    """Traagheid van de lange haren. stijf: buigstijfheid, demp: demping, lucht: luchtweerstand, mee: deel van de loopsnelheid dat het haar voelt, draai: hetzelfde voor draaien. Zwaartekracht blijft nul: de vacht is al hangend gemodelleerd."""
    k = {**HAAR, **w}; q = g.get_editor_property("simulation_settings").copy(); z = lambda o, **e: [o.set_editor_property(a, b) for a, b in e.items()] and o; d = {n: q.get_editor_property(n).copy() for n in ("simulation_setup", "solver_settings", "external_forces", "material_constraints")}
    z(d["simulation_setup"], local_simulation=True, linear_velocity_scale=k["mee"], angular_velocity_scale=k["draai"], local_bone=k["bot"], teleport_distance=150.); z(d["solver_settings"], enable_simulation=k["aan"]); z(d["external_forces"], gravity_vector=V(0, 0, 0), air_drag=k["lucht"]); z(d["material_constraints"], bend_stiffness=k["stijf"], bend_damping=k["demp"], stretch_damping=.01, stretch_stiffness=1.); g.set_editor_property("simulation_settings", z(q, override_settings=True, **d), unreal.PropertyAccessChangeNotifyMode.NEVER)          # met melding bouwt Unreal de actor opnieuw op en stuurt de code een dood dier


def waai(g, v, sterk=0.):
    """Zet de luchtsnelheid (m/s, wereld van Genesis) voor het haar. sterk (m/s) verhoogt de luchtweerstand mee; bij 0 blijft de vacht precies zoals zonder wind. Unreal leest die elk beeld opnieuw, dus dit mag tijdens het spelen."""
    q = g.get_editor_property("simulation_settings").copy(); e = q.get_editor_property("external_forces").copy(); e.set_editor_property("air_drag", HAAR["lucht"] + min(sterk * .06, .48)); e.set_editor_property("air_velocity", V(v[0] * 100, -v[1] * 100, v[2] * 100)); q.set_editor_property("external_forces", e); g.set_editor_property("simulation_settings", q, unreal.PropertyAccessChangeNotifyMode.NEVER)


def klaar(pc, vacht):
    """Zet het level klaar: kijker stil, licht, vacht. Geeft het dier terug. De grondstof wordt hier gezet omdat de kijkregels bij de start hun eigen grijze grond terugzetten."""
    global VACHT; D = B.met("dier"); w = pc.get_controlled_pawn(); w and (w.set_actor_tick_enabled(False), w.disable_input(pc)); B.stil(pc); [B.cmd(q) for q in O["opdrachten"]]; m = B.MID; g = B.met("grond").static_mesh_component; g.set_material(0, unreal.load_asset(WM + "/M_grond")); m["grond"] = g.create_dynamic_material_instance(0); B.licht("dag"); VACHT = D.get_component_by_class(unreal.GroomComponent); vacht and B.haar(VACHT, vacht); VACHT.set_visibility(bool(vacht)); haarveer(VACHT, aan=vacht == "400000"); c = D.get_component_by_class(SKC); c.set_forced_lod(1); B.met("meetcamera").camera_component.set_editor_property("constrain_aspect_ratio", False); pc.set_view_target_with_blend(B.met("meetcamera"), 0.); unreal.RenderingLibrary.clear_render_target2d(B.wereld(), unreal.load_object(None, WM + "/RT_spoor.RT_spoor"), unreal.LinearColor(0, 0, 0, 1)); return D


def reeks():
    Z = dict(i=-90, n=0, p=None, log=[], uit={}); L = O["lijst"]; dt = 1 / O.get("simfps", 60); om = max(int(round(1 / dt / O.get("fps", 60))), 1)
    def tik(_):
        i = Z["i"]; Z["i"] += 1
        if i == -85: Z["a"] = klaar(B.GS.get_player_controller(B.wereld(), 0), O.get("vacht"))
        if i == -60: Z["d"] = Dier(Z["a"]); Z["v"] = Volg(Z["d"])
        if i < 0: return True
        d = Z["d"]
        if Z["a"].get_component_by_class(SKC) != d.l.c: raise RuntimeError("Het dier is tijdens het spel opnieuw opgebouwd; de code bestuurt een oud onderdeel")
        if Z["p"] is None:
            if Z["n"] >= len(L): (UIT / f"{O['soort']}.json").write_text(json.dumps(Z["uit"] if O["soort"] == "gelijk" else Z["log"])); B.cmd("quit"); return False
            q = L[Z["n"]]; maat(d, q.get("variant")); Z["p"] = Proef(d, q["proef"], dt); Z["rec"] = []; Z["v"] = Volg(d); "vacht" in q and VACHT.set_visibility(q["vacht"]); haarveer(VACHT, **q.get("haar", {})); [x.set_actor_hidden_in_game(not q.get("palen", 0)) for x in B.GS.get_all_actors_with_tag(B.wereld(), "paal")]; return True
        p, q = Z["p"], L[Z["n"]]; f0 = p.f
        if O["soort"] == "gelijk" and f0 > 1: Z["rec"].append(dict(t=(f0 - 1) * dt, VP=d.l.rijen("gVP", 3), RP=d.l.rijen("gRP", 3)[0], P=d.l.rijen("P", 3)[-1], K=d.l.rijen("gRP", 3)[8], los=d.l.getal("gLos")))
        verder = p.stap(); film = O["soort"] == "film"
        if film:
            Z["v"].zet(q.get("beeld", "zij"), dt, p.t < q.get("van", 0.) - .5)
            if q.get("van", 0.) - 1e-6 <= p.t < q.get("tot", 99.) - 1e-6 and f0 % max(om // q.get("traag", 1), 1) == 0: n = f"b{len(Z['log']):05d}"; Z["log"].append([n, Z["n"], round(p.t, 3)]); B.cmd(f'Shot filename="{(UIT / (n + ".png")).as_posix()}"')
        if not verder or p.t >= q.get("tot", 99.): Z["uit"][q["proef"]] = Z["rec"]; Z["p"] = None; Z["n"] += 1
        return True
    S.bewaak(tik)


if __name__ == "loop_spel": __import__("leef_spel").film() if O["soort"] == "film" and O.get("soort_film") == "leef" else reeks() if O["soort"] in ("film", "gelijk") else __import__(O["soort"] if O["soort"].startswith("leef") else "loop_" + O["soort"])
else: import loop_spel
