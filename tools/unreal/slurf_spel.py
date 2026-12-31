"""Draait in het spel (L_MammothTrunkLab): stuurt de slurf, speelt de proeven, laat voorwerpen hechten en vallen. Gestart door slurflab.py.

`Slurf` is de brug naar de Control Rig en is voor elk dier bruikbaar: zet(kanaal=waarde) en lees(). De tijdlijn en het hechten komen uit tools/rig/slurf_regie.py, dezelfde code als in Blender.
Soorten: speel (toetsen), film (vaste tijdstap, beelden wegschrijven), gelijk (standen wegschrijven om met Python te vergelijken), meet (beeldtijd en rekentijd).
"""
import json, math, os, re, sys, time, traceback
from pathlib import Path
import unreal
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "rig")]; import beeld_spel as B, slurf_regie as RG, proeven_slurf as PS
B.KLOK.v = None; O, UIT = B.O, B.UIT; J = json.loads(Path(O["gegevens"]).read_text(encoding="utf8")); SKC = unreal.SkeletalMeshComponent; V = unreal.Vector; GETAL = re.compile(r"-?\d+\.?\d*(?:e-?\d+)?"); PIN = re.compile(r"[XYZW]=(-?[\d.]+(?:e-?\d+)?)", re.I)
STEUN = dict(tak=(.6, .055), stam=(.3, .11))          # hoogte van het hart en straal, gelijk aan slurf_dingen.STEUN
wereld = lambda p: V(p[0] * 100, -p[1] * 100, p[2] * 100); vs = lambda p: "(X=%.6f,Y=%.6f,Z=%.6f)" % tuple(p); rij = lambda f, a: "(" + ",".join(map(f, a)) + ")"; fs = lambda x: "%.6f" % x


class Slurf:
    """Een slurf in de wereld. Hoeken gaan in graden naar binnen, plekken in meters in de ruimte van het dier (rechtshandig, neus naar -x)."""
    def __init__(s, dier): s.c = dier.get_component_by_class(SKC); s.r, s.oud = None, {}
    def rig(s):
        if s.r is None or not unreal.SystemLibrary.is_valid(s.r): s.r = next((r for r in unreal.ObjectIterator(unreal.ControlRig) if r.get_class().get_name().startswith(("CR_Slurf", "CR_Loop")) and r.get_typed_outer(SKC) == s.c), None); s.oud = {}
        return s.r
    def zet(s, **w):
        r = s.rig()
        for k, v in w.items():
            t = vs(v) if k in RG.VEC else (fs(math.radians(v)) if k in RG.GRADEN else (v if isinstance(v, str) else (str(v) if isinstance(v, int) else fs(v))))
            if s.oud.get(k) != t: r.set_variable_from_string(k, t); s.oud[k] = t
    def dingen(s, obstakels, grijp):
        s.zet(n_extra=len(obstakels), n_ding=len(grijp))
        if obstakels: s.zet(XA=rij(vs, [o[0] for o in obstakels]), XB=rij(vs, [o[1] for o in obstakels]), XR=rij(fs, [o[2] for o in obstakels]), XV=rij(str, [o[3] for o in obstakels]))
        if grijp: s.zet(DIA=rij(vs, [o[0] for o in grijp]), DIB=rij(vs, [o[1] for o in grijp]), DIR=rij(fs, [o[2] for o in grijp]), DIV=rij(fs, [o[3] for o in grijp]))
    def rijen(s, naam, n): a = [float(x) for x in PIN.findall(s.rig().get_variable_as_string(naam))]; return [tuple(a[i:i + n]) for i in range(0, len(a), n)]
    def lees(s): return s.rijen("P", 3), s.rijen("QS", 4), [float(x) for x in GETAL.findall(s.r.get_variable_as_string("RAAK"))]
    def rust(s): s.zet(**{k: v for k, v in RG.STANDAARD.items() if k not in ("ronden", "om", "zelf")}); s.dingen((), ()); s.r.set_variable_from_string("KLAAR", "0.0"); s.oud.pop("KLAAR", None)


class Proef:
    """Een proef uit proeven_slurf: lichaam, slurf en voorwerpen in de maat."""
    AANLOOP = 1.
    def __init__(s, slurf, naam, p=None, dingen=True):
        s.s, s.naam, s.p, s.t, s.dt, s.toon = slurf, naam, p or PS.P.get(naam) or PS.OUD[naam], -Proef.AANLOOP, None, dingen; s.g = RG.Regie(s.p, RG.STANDAARD, J["N"]); s.rec, s.over, s.vast = [], {}, {}; B.houding(slurf.c.get_owner(), s.p.get("lichaam", naam), 0.); slurf.rig(); slurf.rust(); dingen and s.beeld()
    def beeld(s):
        [a.set_actor_hidden_in_game(True) for a in DING.values()]; DING["helling"].set_actor_hidden_in_game("helling" not in s.p)
        for d in s.g.d.values():
            DING[d["wat"]].set_actor_hidden_in_game(False); k = DING.get("steun_" + d["wat"])
            if k: p, q = wereld(d["a"]), wereld(d["b"]); m = (p + q) * .5; h, r = STEUN[d["wat"]][:2]; k.set_actor_hidden_in_game(False); k.set_actor_location_and_rotation(V(m.x, m.y, 0), unreal.MathLibrary.make_rot_from_x(q - p), False, True); k.set_actor_scale3d(V(1, 1, (m.z / 100 - d["r"]) / (h - r)))          # stenen op maat van de hoogte
        s.plaats()
    def plaats(s):
        for n, d in s.g.d.items():
            a = DING[d["wat"]]; vast = d["staat"] == "vast"
            if not (vast and s.vast.get(n)): s.vast.get(n) and a.detach_from_actor(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD); p, q = wereld(d["a"]), wereld(d["b"]); a.set_actor_location_and_rotation((p + q) * .5, unreal.MathLibrary.make_rot_from_x(q - p), False, True)
            if vast and not s.vast.get(n): a.static_mesh_component.set_absolute(False, False, True); a.attach_to_component(s.s.c, J["botten"][min(d["i"], len(J["botten"]) - 1)], unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)          # aan het bot, zodat het in hetzelfde beeld meegaat
            s.vast[n] = vast
    def stap(s, dt=1 / 60):
        """Een beeld verder: eerst de uitkomst van het vorige beeld verwerken, dan de volgende stand klaarzetten. Geeft False als de proef klaar is. s.over = eigen stuurwaarden bovenop de tijdlijn."""
        if s.dt is not None:
            P, Q_, raak = s.s.lees()
            if s.t > 1e-6: s.g.na(s.t - s.dt, s.dt, P, Q_, J["R"], raak); s.toon and s.plaats()
            if s.t > 1e-6 and O["soort"] == "gelijk": s.rec.append(dict(P=P, raak=raak, FP=s.s.rijen("FP", 3), d=[(d["staat"], d["a"], d["b"]) for d in s.g.d.values()]))
            s.punt = P[-1]
        if s.t > s.p["duur"] - 1e-6: return False
        t = max(s.t, 0.); w, obs, din = s.g.voor(t); s.s.zet(**{**w, **s.over}); s.s.dingen(obs, din); s.s.c.set_position(min(t, s.p["duur"] - .01), False); s.nu = t; s.t = round((s.t + dt) * 60) / 60 if abs(dt - 1 / 60) < 1e-4 else s.t + dt; s.dt = dt; return True


def kijk(n):
    """Camera uit proeven_slurf: plek, kijkpunt, brandpunt op 36 mm."""
    p, d, f = PS.CAM[n]; p, d = wereld(p), wereld(d); c = B.met("meetcamera"); c.camera_component.set_editor_property("constrain_aspect_ratio", False); c.camera_component.set_field_of_view(math.degrees(2 * math.atan(18 / f))); c.set_actor_location_and_rotation(p, unreal.MathLibrary.find_look_at_rotation(p, d), False, True)


def klaar(pc, vacht, meetcam=True):
    global DING, SL; w = pc.get_controlled_pawn(); DING = {n: B.GS.get_all_actors_with_tag(B.wereld(), "ding_" + n)[0] for n in ("takje", "vrucht", "tak", "stam", *("steun_" + k for k in STEUN))} | dict(helling=B.met("helling")); D = B.met("dier"); [B.cmd(q) for q in O["opdrachten"]]; B.licht("dag"); G = D.get_component_by_class(unreal.GroomComponent)
    if vacht: B.haar(G, vacht)
    G.set_visibility(bool(vacht)); SL = Slurf(D); SL.c.set_forced_lod(1)
    if meetcam: w and w.set_actor_tick_enabled(False); B.stil(pc); pc.set_view_target_with_blend(B.met("meetcamera"), 0.)


def bewaak(f):
    """Voert f per beeld uit; een fout komt in een bestand en sluit het spel."""
    def tik(dt):
        try: return f(dt)
        except Exception: (UIT / "beeld.fout").write_text(traceback.format_exc(), encoding="utf8"); B.cmd("quit"); return False
    global HAAK; HAAK = unreal.register_ticker_callback(tik)


def reeks():
    """film en gelijk: een lijst proeven achter elkaar met vaste tijdstap."""
    S = dict(i=-90, n=0, p=None, k=0, uit={}, log=[], vacht=None); L = O["lijst"]
    def tik(dt):
        i = S["i"]; S["i"] += 1
        if i == -85: klaar(B.GS.get_player_controller(B.wereld(), 0), O.get("vacht"))
        if i < 0: return True
        if S["p"] is None:
            if S["n"] >= len(L): (UIT / f"{O['soort']}.json").write_text(json.dumps(S["uit"] if O["soort"] == "gelijk" else S["log"])); B.cmd("quit"); return False
            q = L[S["n"]]; S["p"] = Proef(SL, q["proef"]); O["soort"] == "film" and kijk(q.get("beeld", S["p"].p["beeld"])); "vacht" in q and SL.c.get_owner().get_component_by_class(unreal.GroomComponent).set_visibility(q["vacht"]); return True
        p, q = S["p"], L[S["n"]]; v = p.stap()
        for tw, cam in q.get("wissel", []): O["soort"] == "film" and p.nu >= tw and S.get("cam") != (S["n"], cam) and (S.update(cam=(S["n"], cam)), kijk(cam))          # ander camerastandpunt vanaf dit moment
        f = int(round(p.nu * 60)); eerst = p.t < 1e-6
        if O["soort"] == "film" and v and not eerst and q.get("van", 0.) - 1e-6 <= p.nu < q.get("tot", 99.) - 1e-6 and f % (60 // O["fps"]) == 0: n = f"b{len(S['log']):05d}"; S["log"].append([n, S["n"], round(p.nu, 3)]); B.cmd(f'Shot filename="{(UIT / (n + ".png")).as_posix()}"')
        if not v or p.nu >= q.get("tot", 99.): S["uit"][q["proef"]] = dict(log=p.g.log, beelden=p.rec); S["p"] = None; S["n"] += 1
        return True
    bewaak(tik)


STANDEN = dict(dichtbij=dict(ronden=6, om=1, zelf=1.), midden=dict(ronden=4, om=2, zelf=1.), ver=dict(ronden=2, om=4, zelf=0.))          # rondes oplossen, contact zoeken om de zoveel beelden, contact met zichzelf
AFSTAND = dict(dichtbij=9., midden=20.)          # tot zoveel meter van de camera


def trap(slurf):
    """Kiest de kwaliteitsstand op afstand van de camera."""
    d = B.GS.get_player_camera_manager(B.wereld(), 0).get_camera_location().distance(slurf.c.get_world_location()) / 100; n = next((k for k, m in AFSTAND.items() if d < m), "ver"); slurf.zet(**STANDEN[n]); return n


if __name__ == "slurf_spel" and O.get("spel") == "loop": pass          # loop_spel.py gebruikt alleen de onderdelen
elif __name__ == "slurf_spel": reeks() if O["soort"] in ("film", "gelijk") else __import__("slurf_" + O["soort"])
else: import slurf_spel          # Unreal draait dit bestand zonder eigen modulenaam; als module kunnen slurf_speel en slurf_meet eruit lezen
