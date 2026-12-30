"""Speelbare slurf in het testlevel. Wordt door slurf_spel.py geladen; start met: python tools/unreal/slurflab.py speel

Proeven: N/B volgende/vorige, Enter opnieuw, K pauze, T vertraagd, G vacht aan/uit, C camera van de proef of zelf rondkijken (WASD en muis).
Vrij sturen: X aan/uit. Pijltjes en PageUp/PageDown bewegen het doel, O/I grijppunt open/dicht, U oprollen, J draaien, Y ontspannen/strak. Een takje en een tak liggen klaar.
"""
import slurf_spel as S, unreal
from slurf_spel import B, RG, PS, Proef
L = list(PS.P); ST = dict(i=0, p=None, pauze=False, traag=False, cam=True, vrij=False, vacht=True, neer=set(), n=-60, w={}, stand="dichtbij"); KL = {}
VRIJ = dict(tekst="Vrij sturen", beeld="s_schuin", duur=1e9, lichaam="01_ontspannen", sleutels=[(0, {})], dingen=dict(takje=PS.TAKJE, tak=dict(PS.P["12_wikkelen"]["dingen"]["tak"], a=(-3.05, .10, .75), b=(-3.05, 1.75, .75))))


def toets(pc, n):
    if n not in KL: k = unreal.Key(); k.import_text(n); KL[n] = k
    return pc.is_input_key_down(KL[n])


def druk(pc, n):
    """Waar op het moment dat een toets ingaat."""
    nu = toets(pc, n); eerst = nu and n not in ST["neer"]; (ST["neer"].add if nu else ST["neer"].discard)(n); return eerst


def begin():
    ST["w"] = dict(doel=(-2.65, -.12, .55), doel_kracht=0., vinger=0., duim=0., rol=0., punt_y=0., tonus=.7); ST["p"] = Proef(S.SL, "vrij", VRIJ) if ST["vrij"] else Proef(S.SL, L[ST["i"]]); S.kijk(ST["p"].p["beeld"])


def beeld(pc): pc.set_view_target_with_blend(B.met("meetcamera") if ST["cam"] else pc.get_controlled_pawn(), .3); pc.get_controlled_pawn().set_actor_tick_enabled(not ST["cam"])


def naar(k, doel, dt, snel): v = ST["w"][k]; ST["w"][k] = v + max(-snel * dt, min(snel * dt, doel - v))


def stuur(pc, dt):
    w = ST["w"]; r = lambda a, b: float(toets(pc, a)) - float(toets(pc, b)); a, b = r("Right", "Left"), r("Up", "Down"); d = (.7 * a + .7 * b, -.7 * a + .7 * b, r("PageUp", "PageDown")); p = w["doel"]          # rechts en van je af, gezien door de camera schuin van voren
    if any(d):
        if w["doel_kracht"] < .05: w["doel"] = p = ST["p"].punt
        w["doel"] = (min(max(p[0] + d[0] * dt * .9, -3.6), -2.1), min(max(p[1] + d[1] * dt * .9, -1.3), 1.3), min(max(p[2] + d[2] * dt * .9, -.05), 2.6)); w["los"] = False
    naar("doel_kracht", 0. if w.get("los", True) else 1., dt, .8); v, u = (PS.OPEN, "open") if toets(pc, "O") else (PS.DICHT, "dicht") if toets(pc, "I") else (None, "")
    if v: [naar(k, v[k], dt, 120.) for k in ("vinger", "duim")]
    naar("rol", .55 if toets(pc, "U") else 0., dt, .35); naar("punt_y", 60. if toets(pc, "J") else 0., dt, 90.)
    if druk(pc, "Y"): w["los"] = True
    ST["p"].over = {**{k: x for k, x in w.items() if k != "los"}, "doel_kracht": w["doel_kracht"] * (1. - min(w["rol"] * 2., 1.)), "doel_richting": PS.SCHUIN, "richting_kracht": .8 * w["doel_kracht"] if p[2] < .5 else 0.}


def tekst():
    p = ST["p"]; W = B.wereld(); r = lambda t, k, c=(1, 1, 1): unreal.SystemLibrary.print_string(W, t, True, False, unreal.LinearColor(*c, 1), 1., f"slurf{k}")
    r("C camera   G vacht   K pauze   T vertraagd   X vrij sturen   N/B proef   Enter opnieuw   " + ("| pijltjes PgUp PgDn doel, O open, I dicht, U oprollen, J draaien, Y ontspannen" if ST["vrij"] else ""), 0, (.7, .8, .9)); r(f"{p.p['tekst'] if ST['vrij'] else p.naam[:2] + '  ' + p.p['tekst']}   {p.t:.1f} s   " + ", ".join(f"{n}: {d['staat']}" for n, d in p.g.d.items()) + f"   stand {ST['stand']}", 1)


def tik(dt):
    n = ST["n"]; ST["n"] += 1; pc = B.GS.get_player_controller(B.wereld(), 0)
    if n == -50: S.klaar(pc, S.O["vacht"], False); w = pc.get_controlled_pawn(); w.set_editor_property("tekst", False); begin(); beeld(pc)
    if n < 0: return True
    if druk(pc, "N") or druk(pc, "B"): ST["i"] = (ST["i"] + (1 if "N" in ST["neer"] else -1)) % len(L); ST["vrij"] = False; begin()
    if druk(pc, "Enter"): begin()
    if druk(pc, "X"): ST["vrij"] = not ST["vrij"]; begin()
    if druk(pc, "K"): ST["pauze"] = not ST["pauze"]; S.SL.zet(tempo=0. if ST["pauze"] else (.25 if ST["traag"] else 1.))
    if druk(pc, "T"): ST["traag"] = not ST["traag"]; S.SL.zet(tempo=.25 if ST["traag"] else 1.)
    if druk(pc, "C"): ST["cam"] = not ST["cam"]; beeld(pc)
    if druk(pc, "G"): ST["vacht"] = not ST["vacht"]; S.SL.c.get_owner().get_component_by_class(unreal.GroomComponent).set_visibility(ST["vacht"])
    dt = min(max(dt, .001), .034) * (.25 if ST["traag"] else 1.)
    if not ST["pauze"]:
        if ST["vrij"] and ST["p"].dt: stuur(pc, dt)
        if not ST["p"].stap(dt): begin()
    if n % 6 == 0: ST["stand"] = S.trap(S.SL); tekst()
    if S.O.get("toets") and n in (240, 700): B.cmd(f'Shot showui filename="{(S.UIT / f"speel{n}.png").as_posix()}"'); ST["vrij"] = n == 240; n == 240 and begin()
    if S.O.get("toets") and 300 < n < 700: ST["w"].update(doel=(-2.9, -.5, 1.), los=False)
    if S.O.get("toets") and n > 760: B.cmd("quit")
    return True


S.bewaak(tik)
