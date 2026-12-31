"""Speelbare leefwereld met een zelfstandige mammoet. Start met tools\\unreal\\speel_genesis.cmd of: python tools/unreal/looplab.py speel_genesis

Drie standen: ZELFSTANDIG (het dier kiest zelf, standaard), HANDMATIG en DEMONSTRATIE.
B zelfstandig of handmatig   F demonstratie aan of uit   WASD lopen   Shift sneller   Ctrl langzaam   spatie stoppen   Q/E opzij   muis camera   scroll afstand   C camera   G vacht   V debug   T vertraagd   H tekst uit of aan   R herstellen
Extra: K wind (stil, licht, matig, stevig)   N geluid maken op de plek van de camera   1-8 een gedrag voorstellen (eten, onderzoeken, tasten, ruiken, drinken, rusten, oprollen, wandelen)   M nog een mammoet erbij
Met WASD in de zelfstandige stand neemt u het over; B geeft het dier zijn eigen wil terug. De tekst helemaal weg: H.
"""
import json, math, time
import unreal
import loop_spel as L, leef_spel as LS, loop_meet_hulp as MH
from loop_spel import B, GR, PG, T, V, S, O, UIT, wereld
from gedrag import NAMEN
SN = PG.SNELHEID; ST = dict(n=-90, cam=0, vacht=True, debug=False, traag=False, tekst=True, neer=set(), yaw=35., pitch=8., af=10.5, z=0., fps=60., stand="ZELFSTANDIG", cx=0., cy=0., scene=0., show=0, trap="", aantal=1, fout=0); KL = {}
CAMS = ["volgen", "zij", "kop", "slurf", "voet", "vrij"]; NAAM = dict(volgen="vrij rond het dier", zij="zijkant", kop="kop", slurf="slurf", voet="voeten", vrij="vrij vliegen")
VOORSTEL = dict(One="eten", Two="onderzoeken", Three="tasten", Four="ruiken", Five="drinken", Six="rusten", Seven="oprollen", Eight="wandelen")
DEMO = ["kijken", "eten", "onderzoeken", "ruiken", "elders", "tasten", "drinken", "rusten"]; BEELD = {"pakken": "slurf", "mond": "mond", "kauwen": "gezicht", "tasten": "slurf", "onderzoeken": "slurf", "drinken": "slurf", "rusten": "schuin", "ruiken": "kop", "kijken": "kop", "luisteren": "kop", "volgen": "schuin", "naar_voer": "wijd", "elders": "wijd", "wandelen": "zij"}; ROND = ["wijd", "zij", "schuin", "voor", "schuinachter"]


def toets(pc, n):
    if n not in KL: k = unreal.Key(); k.import_text(n); KL[n] = k
    return pc.is_input_key_down(KL[n])


def druk(pc, n): nu = toets(pc, n); e = nu and n not in ST["neer"]; (ST["neer"].add if nu else ST["neer"].discard)(n); return e
def tel(pc, n): toets(pc, n); return pc.was_input_key_just_pressed(KL[n])


def hand(pc):
    r = lambda a, b: float(toets(pc, a)) - float(toets(pc, b)); s, c = toets(pc, "LeftShift") or toets(pc, "RightShift"), toets(pc, "LeftControl") or toets(pc, "RightControl"); v = r("W", "S"); v = v * (SN["snel"] if s else SN["zeer"] if c else SN["normaal"]) if v > 0 else v * PG.ACHTERUIT * (.5 if c else 1.); return dict(v=v, draai=r("A", "D") * .3, zij=r("E", "Q") * PG.OPZIJ, nood=toets(pc, "SpaceBar"))


def dicht(van, naar):
    """Hoeveel van drie stralen (kop, romp, achterhand) er tussen camera en dier door een rots of heuvel wordt gestopt."""
    k = ST["D"][0].k; c, s = math.cos(k.koers) * 230, -math.sin(k.koers) * 230; n = 0
    for u in (-1., 0., .7): n += unreal.SystemLibrary.line_trace_single(B.wereld(), naar + V(c * u, s * u, -75), van, L.VIS, False, [], L.ZN, True) is not None
    return n


STANDEN = [(a, b) for b in (0, 12, 24, 36) for a in (0, 25, -25, 50, -50)]          # graden opzij en omhoog


def zicht(mid, dt):
    """Plek van de volgcamera. Staat er iets in de weg, dan draait hij rustig om het dier heen of omhoog in plaats van in de vacht te duiken."""
    def plek(a, b): y, q = math.radians(ST["yaw"] + a), math.radians(min(ST["pitch"] + b, 80.)); p = mid + V(math.cos(q) * math.cos(y), math.cos(q) * math.sin(y), math.sin(q)) * (ST["af"] * 100); p.z = max(p.z, L.grond(p.x / 100, -p.y / 100, ST["z"]) * 100 + 35); return p
    ST["kijk"] = ST.get("kijk", 0) - 1
    if ST["kijk"] < 0:          # zes keer per seconde is genoeg
        ST["kijk"] = 10; nu = ST.get("om", (0, 0)); best = None
        for q in STANDEN:
            e = dicht(plek(*q), mid) * 100 + abs(q[0]) * .5 + q[1] * .7 + math.dist(q, nu) * .35
            if best is None or e < best[0]: best = (e, q)
            if e < 1: break
        ST["om"] = best[1]
    f = 1 - math.exp(-dt / .55); a, b = ST.get("omz", (0., 0.)); o = ST["om"]; ST["omz"] = (a + (o[0] - a) * f, b + (o[1] - b) * f); return plek(*ST["omz"])


def camera(pc, dt):
    n = CAMS[ST["cam"]]; d = ST["D"][0]
    if ST["stand"] == "DEMONSTRATIE":          # rustige wisselingen, passend bij wat hij doet
        ST["scene"] -= dt; g = d.d.brein.stapnaam
        if ST["scene"] < 0 and (BEELD.get(g, "x") != ST.get("beeld") or ST["scene"] < -9): ST["show"] += 1; nieuw = BEELD.get(g) or ROND[ST["show"] % len(ROND)]; ST["beeld"] = nieuw if nieuw != ST.get("beeld") else ROND[ST["show"] % len(ROND)]; ST["scene"] = 7.; ST["v"].zet(ST["beeld"], dt, True)
        ST["v"].zet(ST.get("beeld", "wijd"), dt); k = d.k; mid = V(k.x * 100, -k.y * 100, d.z * 100 + 150); ST["blind"] = ST.get("blind", 0.) + dt if dicht(B.met("meetcamera").get_actor_location(), mid) else 0.
        if ST["blind"] > .8 and ST["scene"] > 0: ST["scene"] = -10.; ST["blind"] = 0.          # rots voor de lens: ander beeld
        return
    if n == "vrij": return
    if n != "volgen": ST["v"].zet(n, dt); return
    m = pc.get_input_mouse_delta(); mx, my = (m if isinstance(m, tuple) else (m.x, m.y)); ST["yaw"] += mx * 2.2; ST["pitch"] = min(max(ST["pitch"] - my * 2.2, -6.), 70.); ST["af"] = min(max(ST["af"] * (.9 if tel(pc, "MouseScrollUp") else 1.) * (1.1 if tel(pc, "MouseScrollDown") else 1.), 3.2), 45.); k = d.k; f = 1 - math.exp(-dt / .35)
    ST["cx"] += (k.x - .4 * math.cos(k.koers) - ST["cx"]) * f; ST["cy"] += (k.y - .4 * math.sin(k.koers) - ST["cy"]) * f; ST["z"] += (d.z - ST["z"]) * (1 - math.exp(-dt / .5)); mid = V(ST["cx"] * 100, -ST["cy"] * 100, ST["z"] * 100 + 150); plek = zicht(mid, dt); c = B.met("meetcamera"); c.camera_component.set_field_of_view(55.); c.set_actor_location_and_rotation(plek, unreal.MathLibrary.find_look_at_rotation(plek, mid), False, True)


# ---- debugbeeld: bollen en staven die overal doorheen te zien zijn
KLEUR = dict(massa=(1, .8, .05), staat=(.1, 1, .25), los=(.5, .5, .55), plan=(.1, .45, 1), last=(1, .22, .08), weg=(.2, .8, 1), doel=(1, .1, .6), koers=(1, .8, .05)); DB = {}
def db(i, kleur, p=None, q=None, r=.05):
    a = DB.get(i) or DB.setdefault(i, [B.met(f"db_{i}"), None, None])
    if a[1] is None: a[1] = a[0].static_mesh_component.create_dynamic_material_instance(0)
    a[0].set_actor_hidden_in_game(p is None)
    if p is None: return
    if a[2] != kleur: a[2] = kleur; a[1].set_vector_parameter_value("kleur", unreal.LinearColor(*KLEUR[kleur], 1))
    if q is None: a[0].set_actor_location(p, False, True); a[0].set_actor_scale3d(V(r * 2, r * 2, r * 2)); return
    m = q - p; l = max(m.length(), .1); a[0].set_actor_location_and_rotation((p + q) * .5, unreal.MathLibrary.make_rot_from_z(m), False, True); a[0].set_actor_scale3d(V(r * 2, r * 2, l / 100))


def debug():
    """Voeten (groen staat, grijs los, blauw waar hij neerkomt), belasting (rood), route (lichtblauw), doel (roze) en slurfdoel (geel)."""
    if not ST["debug"]: [db(i, "los") for i in DB]; return ""
    d = ST["D"][0]; l, k, m, br = d.l, d.k, d.m, d.d.brein; mw = lambda p: wereld(tuple(q * m for q in p)); VP, DP, los, last = l.rijen("gVP", 3), l.rijen("gDP", 3), l.getal("gLos"), l.getal("gLast"); gz = lambda x, y, h=.3: wereld((x, y, L.grond(x, y, d.z) + h)); up = V(0, 0, 1)
    for i in range(4): p = mw(VP[i]); db(2 + i, "los" if los[i] else "staat", p, r=.07); db(6 + i, "plan", mw(DP[i]) if los[i] else None, r=.06); db(16 + i, "last", p if last[i] > .01 else None, p + up * (last[i] * 260), .035)
    pad = [(k.x, k.y)] + list(br.weg)[:5]
    for j in range(5): db(20 + j, "weg", *((gz(*pad[j]), gz(*pad[j + 1])) if j + 1 < len(pad) else (None,)), r=.03)
    db(0, "doel", gz(*br.doel, 1.) if br.doel else None, r=.16); u = d.u["slurf"]; db(1, "massa", wereld(u["doel"]) if u["doel_kracht"] > .05 else None, r=.045); db(14, "koers", gz(k.x - 2.6 * math.cos(k.koers), k.y - 2.6 * math.sin(k.koers), .5), gz(k.x - (2.7 + 1.5 * k.v) * math.cos(k.koers), k.y - (2.7 + 1.5 * k.v) * math.sin(k.koers), .5), .02)
    n = br.nood; S_ = getattr(br, "keuze", None) or {}; top = sorted(S_.items(), key=lambda q: -q[1])[:4]; return "belasting % " + "  ".join(f"{a} {last[i] * 100:.0f}" for i, a in enumerate(("LA", "LV", "RA", "RV"))) + f"     dorst {n['dorst']:.2f}  rust {n['rust']:.2f}  nieuwsgierig {n['nieuws']:.2f}  inspanning {d.d.leven.insp:.2f}  adem {d.d.leven.adem:.2f}     laatste keuze: " + "  ".join(f"{q} {w:.2f}" for q, w in top)


def tekst(extra):
    W = B.wereld(); r = lambda t, i, c=(1, 1, 1): unreal.SystemLibrary.print_string(W, t, True, False, unreal.LinearColor(*c, 1), .5, f"leef{i}"); d = ST["D"][0]; k, br = d.k, d.d.brein; extra and r(extra, 3, (1, .85, .5))
    if not ST["tekst"]: return
    doel = "" if br.doel is None or ST["stand"] == "HANDMATIG" else f"   doel op {math.hypot(br.doel[0] - k.x, br.doel[1] - k.y):.0f} m"; lo, hi = br.nood["honger"], br.nood["energie"]
    r("B zelfstandig  F demonstratie  WASD QE Shift Ctrl spatie  |  muis, scroll en C camera  |  G vacht  V debug  T vertraagd  H tekst weg  R herstel  K wind  N geluid  M mammoet erbij  |  1 eten 2 onderzoeken 3 tasten 4 ruiken 5 sneeuw 6 rusten 7 oprollen 8 wandelen", 0, (.7, .8, .9))
    r(f"{ST['stand']}   {d.u['gedrag'] if ST['stand'] != 'HANDMATIG' else 'u stuurt'}   {abs(k.v):.1f} m/s{doel}   gang C   honger {lo * 100:.0f}%   energie {100 - hi * 100:.0f}%   alert {br.alert * 100:.0f}%   {ST['fps']:.0f} fps   slurf {ST['trap']}   wind {ST['W'].wind}" + ("   vertraagd" if ST["traag"] else "") + (f"   {len(ST['D'])} dieren" if len(ST["D"]) > 1 else ""), 1)


PLEK = ((0., 0., 0.), (8., 12., 2.2), (-14., 12., -.6), (14., -12., 2.6), (-12., -26., .8), (24., 20., -2.), (-30., 12., .4), (6., -32., 1.6))
def bouw(n):
    """Zet n dieren neer; het eerste blijft waar het is."""
    oud = ST.get("D"); W = ST["W"]; W.dieren = W.dieren[:1]; A = MH.dieren(n); ver = "200000"; D = [oud[0] if oud else LS.Leefbeest(A[0], W, 0, *PLEK[0])]
    for j, a in enumerate(A[1:], 1): g = a.get_component_by_class(unreal.GroomComponent); ver and B.haar(g, ver); g.set_visibility(bool(ver) and ST["vacht"]); L.haarveer(g, aan=False); a.get_component_by_class(LS.SKC).set_forced_lod(2); D.append(LS.Leefbeest(a, W, j, *PLEK[j % len(PLEK)], samen=D[0].d))
    ST["D"] = D


def stand(naam):
    ST["stand"] = naam; d = ST["D"][0]; br = d.d.brein; d.hand = None
    if naam == "DEMONSTRATIE": br.nood.update(honger=.7); br.plan = list(DEMO); ST["scene"] = 0.; br.bezig = None
    else: br.plan = []


def tik(dt):
    n = ST["n"]; ST["n"] += 1; pc = B.GS.get_player_controller(B.wereld(), 0)
    if n == -80: ST["a"] = L.klaar(pc, O["vacht"])
    if n == -50: ST["W"] = LS.Wereld(); ST["W"].wind = "licht"; bouw(1); ST["v"] = L.Volg(ST["D"][0])
    if n < 0: return True
    ST["fps"] += (1 / max(dt, 1e-4) - ST["fps"]) * .05; d = ST["D"][0]; dt = min(max(dt, .001), .034) * (.25 if ST["traag"] else 1.)
    if druk(pc, "C"): ST["cam"] = (ST["cam"] + 1) % len(CAMS); w = pc.get_controlled_pawn(); vr = CAMS[ST["cam"]] == "vrij"; w.set_actor_tick_enabled(vr); w.enable_input(pc) if vr else w.disable_input(pc); pc.set_view_target_with_blend(w if vr else B.met("meetcamera"), .3)
    if druk(pc, "G"): ST["vacht"] = not ST["vacht"]; [q.a.get_component_by_class(unreal.GroomComponent).set_visibility(ST["vacht"] and (i == 0 or len(ST["D"]) < 4)) for i, q in enumerate(ST["D"])]
    for t, k in (("V", "debug"), ("T", "traag"), ("H", "tekst")):
        if druk(pc, t): ST[k] = not ST[k]
    if druk(pc, "B"): stand("HANDMATIG" if ST["stand"] == "ZELFSTANDIG" else "ZELFSTANDIG")
    if druk(pc, "F"): stand("ZELFSTANDIG" if ST["stand"] == "DEMONSTRATIE" else "DEMONSTRATIE")
    if druk(pc, "R"): d.naar(0, 0, 0); d.d.brein.bezig = None; d.d.regie = None; d.d.doen.stop(); stand("ZELFSTANDIG")
    if druk(pc, "K"): W = ST["W"]; r = list(LS.wind.STERKTE); W.wind = r[(r.index(W.wind) + 1) % len(r)]
    if druk(pc, "N"): p = B.GS.get_player_camera_manager(B.wereld(), 0).get_camera_location(); ST["W"].eigen.append((p.x / 100, -p.y / 100)); [q.d.brein.gewend.pop("geluid", None) for q in ST["D"]]
    if druk(pc, "M"): bouw(len(ST["D"]) % 8 + 1 if len(ST["D"]) < 2 else (4 if len(ST["D"]) == 2 else 8 if len(ST["D"]) == 4 else 1))
    for t, g in VOORSTEL.items():
        if druk(pc, t): (ST["stand"] == "HANDMATIG" and stand("ZELFSTANDIG")); d.d.brein.plan = [g]; d.d.brein.wissel(d.d.brein.plan.pop(0)) if d.d.brein.stapnaam not in ("pakken", "mond") else None
    if CAMS[ST["cam"]] != "vrij" and ST["stand"] == "ZELFSTANDIG" and any(toets(pc, q) for q in "WASDQE"): stand("HANDMATIG")
    if O.get("toets"): proefspel(n)
    if ST["stand"] == "HANDMATIG": d.hand = dict(wens=ST["nep"] if ST.get("nep") else hand(pc) if CAMS[ST["cam"]] != "vrij" else dict(v=0., draai=0., zij=0., nood=False))
    P = ST["W"].prikkels(dt)
    for q in ST["D"]: q.leef(dt, P); q.spul()
    camera(pc, dt); extra = debug() if ST["debug"] or DB else ""
    if n % 10 == 0:
        for q in ST["D"]: t = S.trap(q.l); q is d and ST.update(trap=t)
    if n % 6 == 0: tekst(extra)
    return True


def proefspel(n):
    """Zonder handen: alle standen en toetsen achter elkaar, met beelden."""
    if n == 1: d = ST["D"][0]; d.d.brein.nood["honger"] = 1.; d.d.brein.plan = ["eten"]
    if n == 500: ST["debug"] = True
    if n == 900: ST["debug"] = False; stand("HANDMATIG"); ST["nep"] = dict(v=1.3, draai=.15, zij=0., nood=False)
    if n == 1300: ST["nep"] = None; stand("DEMONSTRATIE")
    if n == 1900: stand("ZELFSTANDIG"); ST["W"].eigen.append((10., 10.))
    if n == 2100: bouw(2)
    if n == 2300: ST["tekst"] = False
    if n in (450, 700, 1100, 1200, 1500, 1700, 1850, 2000, 2280, 2500): B.cmd(f'Shot showui filename="{(UIT / f"speel{n}.png").as_posix()}"')
    if n > 2530: (UIT / "log.json").write_text(json.dumps(ST["D"][0].d.brein.log)); B.cmd("quit")


S.bewaak(tik)
