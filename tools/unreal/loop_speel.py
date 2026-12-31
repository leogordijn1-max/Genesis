"""Speelbare mammoet. Wordt door loop_spel.py geladen; start met tools\\unreal\\speel_mammoet.cmd of: python tools/unreal/looplab.py speel

W/S vooruit en achteruit, A/D draaien, Q/E opzij, Shift sneller, Ctrl langzaam, spatie noodstop. Muis kijkt rond het dier, muiswiel afstand, C andere camera (volgen, zij, voeten, kop, vrij rondvliegen).
F testtraject, G vacht, V debug, T vertraagd, R herstellen, H tekst, 1 dichtbij-, 2 normale, 3 eenvoudige slurf (of 0 = vanzelf op afstand).
Slurf: pijltjes en PageUp/PageDown sturen de punt, O/I open en dicht, U oprollen, Y loslaten.
"""
import math
import loop_spel as L, unreal
from loop_spel import B, GR, PG, T, V, S, O, UIT, wereld
import proeven_slurf as PS
SN = PG.SNELHEID; ST = dict(n=-90, cam=0, vacht=True, debug=False, traag=False, tekst=True, traject=None, neer=set(), yaw=35., pitch=8., af=9.5, w=dict(doel=(-2.7, 0, .6), kracht=0., vinger=0., duim=0., rol=0.), z=0., fps=60., stand="0", trap="", stil=0.); KL = {}
CAMS = ["volgen", "zij", "voet", "kop", "vrij"]; NAAM = dict(volgen="vrij rond het dier", zij="zijkant", voet="voeten", kop="kop", vrij="vrij vliegen (WASD, muis)")
# (punten, snelheid, wat): het automatische testtraject
TRAJECT = [([(-9, 0)], 1.3, "normale stap"), ([(-22, -1), (-30, -4), (-35, -11), (-29, -17)], 1.2, "heuvels"), ([(-15, -18), (12, -18)], 1.0, "ongelijke grond"), ([(17, -22), (12, -27), (-8, -27)], .9, "stenen"), ([(-14, -31), (-9, -36), (8, -36)], .8, "boomstammen"), ([(15, -41), (13, -48), (-16, -48)], 1.1, "sneeuw"), ([(-24, -44), (-22, -30), (-16, -14), (-11, -9)], 2.1, "stevig door"),
    ([(-6.5, -6), (-3, -11), (2.5, -7), (8, -11.5)], .8, "slalom"), ([(14, -6), (8, 4), (0, 9.3), (-12, 9.3)], 1.0, "smalle doorgang"), ([(-18, 16), (-16, 27), (9, 27)], 1.0, "helling van 10 graden"), ([(15, 31), (9.5, 36), (-16, 36)], 1.0, "helling van 15 graden"), ([(-20, 28), (-16, 14), (-10, 3), (14, 0)], 3.4, "snel"), ([(18, 4), (10, 7), (4, 2), (0, 0)], 1.0, "terug")]


def toets(pc, n):
    if n not in KL: k = unreal.Key(); k.import_text(n); KL[n] = k
    return pc.is_input_key_down(KL[n])


def druk(pc, n): nu = toets(pc, n); e = nu and n not in ST["neer"]; (ST["neer"].add if nu else ST["neer"].discard)(n); return e
def tel(pc, n): toets(pc, n); return pc.was_input_key_just_pressed(KL[n])


def slurf(pc, dt):
    """De punt sturen ten opzichte van het dier; de slurf zelf voelt de wereld."""
    w, d = ST["w"], ST["d"]; r = lambda a, b: float(toets(pc, a)) - float(toets(pc, b)); x, y, z = r("Up", "Down"), r("Right", "Left"), r("PageUp", "PageDown"); p = w["doel"]; naar = lambda k, v, s: w.__setitem__(k, GR.naar(w[k], v, s * dt))
    if x or y or z: w["doel"] = (min(max(p[0] - x * dt * .8, -3.7), -2.1), min(max(p[1] + y * dt * .8, -1.3), 1.3), min(max(p[2] + z * dt * .8, .02), 3.)); w["aan"] = True
    if druk(pc, "Y"): w["aan"] = False
    naar("kracht", 1. if w.get("aan") else 0., .8); naar("rol", .55 if toets(pc, "U") else 0., .35); g = PS.OPEN if toets(pc, "O") else PS.DICHT if toets(pc, "I") else None
    if g: naar("vinger", g["vinger"], 120.); naar("duim", g["duim"], 120.)
    k = d.k; c, q = math.cos(k.koers), math.sin(k.koers); d.l.zet(doel=(k.x + p[0] * c - p[1] * q, k.y + p[0] * q + p[1] * c, d.z + p[2]), doel_kracht=w["kracht"] * (1 - min(w["rol"] * 2, 1.)), vinger=w["vinger"], duim=w["duim"], rol=w["rol"])


def wens(pc):
    f = ST["traject"]; k = ST["d"].k
    if f:          # langs de punten lopen
        P, v, naam = TRAJECT[f["i"]]; x, y = P[f["j"]]; dx, dy = x - k.x, y - k.y; h = (math.atan2(-dy, -dx) - k.koers + math.pi) % (2 * math.pi) - math.pi
        if math.hypot(dx, dy) < 1.6 + .5 * k.v:
            f["j"] += 1
            if f["j"] >= len(P): f["i"] += 1; f["j"] = 0
            if f["i"] >= len(TRAJECT): ST["traject"] = None; return {}
        return dict(v=v * max(.35, 1 - abs(h) * .9), draai=min(max(h * .9, -.3), .3))
    if CAMS[ST["cam"]] == "vrij": return {}
    r = lambda a, b: float(toets(pc, a)) - float(toets(pc, b)); s = toets(pc, "LeftShift") or toets(pc, "RightShift"); c = toets(pc, "LeftControl") or toets(pc, "RightControl"); v = r("W", "S"); v = v * (SN["snel"] if s else SN["zeer"] if c else SN["normaal"]) if v > 0 else v * PG.ACHTERUIT * (.5 if c else 1.); return dict(v=v, draai=r("A", "D") * .3, zij=r("E", "Q") * PG.OPZIJ, nood=toets(pc, "SpaceBar"))


def camera(pc, dt):
    n = CAMS[ST["cam"]]; d = ST["d"]
    if n == "vrij": return
    if n != "volgen": ST["v"].zet(n, dt); return
    m = pc.get_input_mouse_delta(); mx, my = (m if isinstance(m, tuple) else (m.x, m.y)); ST["yaw"] += mx * 2.2; ST["pitch"] = min(max(ST["pitch"] - my * 2.2, -6.), 70.); ST["af"] = min(max(ST["af"] * (.9 if tel(pc, "MouseScrollUp") else 1.) * (1.1 if tel(pc, "MouseScrollDown") else 1.), 3.2), 40.)
    ST["z"] += (d.z - ST["z"]) * (1 - math.exp(-dt / .5)); y, p = math.radians(ST["yaw"]), math.radians(ST["pitch"]); k = d.k; mid = V(k.x * 100 - 40 * math.cos(k.koers), -k.y * 100, ST["z"] * 100 + 150); r = V(math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)); plek = mid + r * (ST["af"] * 100); g = L.grond(plek.x / 100, -plek.y / 100, ST["z"]) * 100 + 35; plek.z = max(plek.z, g); c = B.met("meetcamera"); c.camera_component.set_field_of_view(55.); c.set_actor_location_and_rotation(plek, unreal.MathLibrary.find_look_at_rotation(plek, mid), False, True)


# ---- debugbeeld: bollen en staven die door het dier heen te zien zijn
KLEUR = dict(massa=(1, .8, .05), staat=(.1, 1, .25), los=(.5, .5, .55), plan=(.1, .45, 1), last=(1, .22, .08), rand=(.95, .95, .95), koers=(1, .8, .05)); DB = {}
def db(i, kleur, p=None, q=None, r=.05):
    a = DB.get(i) or DB.setdefault(i, [B.met(f"db_{i}"), None, None])
    if a[1] is None: a[1] = a[0].static_mesh_component.create_dynamic_material_instance(0)
    a[0].set_actor_hidden_in_game(p is None)
    if p is None: return
    if a[2] != kleur: a[2] = kleur; a[1].set_vector_parameter_value("kleur", unreal.LinearColor(*KLEUR[kleur], 1))
    if q is None: a[0].set_actor_location(p, False, True); a[0].set_actor_scale3d(V(r * 2, r * 2, r * 2)); return
    m = q - p; l = max(m.length(), .1); a[0].set_actor_location_and_rotation((p + q) * .5, unreal.MathLibrary.make_rot_from_z(m), False, True); a[0].set_actor_scale3d(V(r * 2, r * 2, l / 100))


def debug():
    if not ST["debug"]: [db(i, "los") for i in DB]; return ""
    d = ST["d"]; l, k = d.l, d.k; VP, DP, los, last, lijf, hk = l.rijen("gVP", 3), l.rijen("gDP", 3), l.getal("gLos"), l.getal("gLast"), l.vec("gLijf"), l.getal("gHk"); c, q = math.cos(k.koers), math.sin(k.koers); u = lambda p: (k.x + p[0] * c - p[1] * q, k.y + p[0] * q + p[1] * c); z = PG_ZWAARTE; x, y = u((lijf[0] + z[0], lijf[1] + z[1])); m = wereld((x, y, lijf[2] + z[2])); g = L.grond(x, y, d.z); up = V(0, 0, 1)
    db(0, "massa", m, r=.10); db(1, "massa", wereld((x, y, g + .02)), r=.05); db(14, "massa", m, wereld((x, y, g)), .008); db(15, "koers", m, m + V(-c, q, 0) * (k.v * 60) + V(0, 0, .1), .025)
    for i in range(4): p = wereld(VP[i]); db(2 + i, "los" if los[i] else "staat", p, r=.07); db(6 + i, "plan", wereld(DP[i]) if los[i] else None, r=.06); db(16 + i, "last", p if last[i] > .01 else None, p + up * (last[i] * 260), .035)
    s = [i for i in (0, 1, 3, 2) if not los[i]]; R = [(s[j], s[(j + 1) % len(s)]) for j in range(len(s))] if len(s) > 2 else ([(s[0], s[1])] if len(s) == 2 else [])
    for j in range(4): db(20 + j, "rand", *( (wereld(VP[R[j][0]]) + up * 3, wereld(VP[R[j][1]]) + up * 3) if j < len(R) else (None,)), r=.012)
    n = ("LA", "LV", "RA", "RV"); return "belasting % (benadering): " + "  ".join(f"{n[i]} {last[i] * 100:.0f}" for i in range(4)) + "     knie/elleboog, enkel/pols in graden: " + "  ".join(f"{n[i]} {math.degrees(hk[i * 4]):+.0f} {math.degrees(hk[i * 4 + 1]):+.0f}" for i in range(4))


import mammoet as DIER; PG_ZWAARTE = DIER.ZWAARTEPUNT
def gang(k):
    v = abs(k.v)
    if v < .05: return "draait" if abs(k.draai) > .03 else "opzij" if abs(k.zij) > .03 else "stil"
    if k.v < 0: return "achteruit"
    return next((n for n, g in (("zeer langzaam", .6), ("ontspannen", 1.05), ("normaal", 1.7), ("stevig", 2.7)) if v < g), "snel") + (", remt" if k.a < -.12 else ", versnelt" if k.a > .12 else "")


def tekst(extra):
    W = B.wereld(); r = lambda t, i, c=(1, 1, 1): unreal.SystemLibrary.print_string(W, t, True, False, unreal.LinearColor(*c, 1), .5, f"loop{i}"); k = ST["d"].k; f = ST["traject"]
    extra and r(extra, 3, (1, .85, .5))
    if ST["tekst"]: r("WASD lopen  QE opzij  Shift snel  Ctrl langzaam  spatie noodstop  |  muis en wiel camera  C " + NAAM[CAMS[ST["cam"]]] + "  |  F testtraject  G vacht  V debug  T vertraagd  R herstel  H tekst  |  slurf: pijltjes PgUp PgDn O I U Y", 0, (.7, .8, .9)); r(f"{abs(k.v):.1f} m/s   {gang(k)}   {ST['fps']:.0f} fps" + ("   vertraagd" if ST["traag"] else "") + (f"   test: {TRAJECT[f['i']][2]}" if f else ""), 1)


def herstel(): ST["traject"] = None; ST["d"].naar(0, 0, 0); ST["w"].update(aan=False, kracht=0.)


def tik(dt):
    n = ST["n"]; ST["n"] += 1; pc = B.GS.get_player_controller(B.wereld(), 0)
    if n == -80: ST["a"] = L.klaar(pc, O["vacht"])
    if n == -50: ST["d"] = L.Dier(ST["a"]); ST["v"] = L.Volg(ST["d"])
    if n < 0: return True
    ST["fps"] += (1 / max(dt, 1e-4) - ST["fps"]) * .05; d = ST["d"]; dt = min(max(dt, .001), .034) * (.25 if ST["traag"] else 1.)
    if druk(pc, "C"): ST["cam"] = (ST["cam"] + 1) % len(CAMS); w = pc.get_controlled_pawn(); vr = CAMS[ST["cam"]] == "vrij"; w.set_actor_tick_enabled(vr); w.enable_input(pc) if vr else w.disable_input(pc); pc.set_view_target_with_blend(w if vr else B.met("meetcamera"), .3)
    if druk(pc, "G"): ST["vacht"] = not ST["vacht"]; L.VACHT.set_visibility(ST["vacht"])
    if druk(pc, "V"): ST["debug"] = not ST["debug"]
    if druk(pc, "T"): ST["traag"] = not ST["traag"]
    if druk(pc, "H"): ST["tekst"] = not ST["tekst"]
    if druk(pc, "F"): ST["traject"] = None if ST["traject"] else dict(i=0, j=0)
    if druk(pc, "R"): herstel()
    for q in "0123":
        if druk(pc, dict(zip("0123", ("Zero", "One", "Two", "Three")))[q]): ST["stand"] = q
    if O.get("toets"): proefspel(n)
    w = ST.get("nep") if ST.get("nep") is not None and not ST["traject"] else wens(pc); d.stap(dt, **w); slurf(pc, dt); camera(pc, dt); extra = debug() if ST["debug"] or DB else ""
    if n % 10 == 0:
        if ST["stand"] == "0": ST["trap"] = S.trap(d.l)
        else: d.l.zet(**S.STANDEN[("dichtbij", "midden", "ver")[int(ST["stand"]) - 1]])
    if n % 6 == 0: tekst(extra)
    return True


def proefspel(n):
    """Zonder handen: loopt, draait, zet debug aan, start het traject en maakt beelden."""
    if n == 1: ST["nep"] = dict(v=1.3)
    if n == 300: ST["nep"] = dict(v=1.3, draai=.2)
    if n == 420: ST["debug"] = True
    if n == 700: ST["traject"] = dict(i=3, j=1); ST["d"].naar(13, -27, 0)
    if n == 1300: ST["debug"] = False; ST["traject"] = dict(i=5, j=2); ST["d"].naar(12, -48, 0)
    if n in (280, 560, 1200, 2000): B.cmd(f'Shot showui filename="{(UIT / f"speel{n}.png").as_posix()}"')
    if n > 2030: B.cmd("quit")


S.bewaak(tik)
