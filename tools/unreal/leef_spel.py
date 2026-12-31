"""Een zelfstandig levend dier in het spel. Wordt door loop_spel.py geladen (film) en door leef_speel.py en leef_meet.py gebruikt.

Leefbeest = Dier uit loop_spel.py + Leefdier uit tools/rig/leefdier.py. Elk beeld: uitkomst van de slurf van het vorige beeld lezen, gedrag laten kiezen, en lopen, kop, oren, kaak, ogen, adem en slurf samen naar de rig.
Schaal: de rig rekent altijd in de maat van het referentiedier. Een kleiner of groter dier krijgt een geschaalde actor, en alles wat naar de rig gaat wordt daarvoor teruggerekend.
Wereld = voer, bewegend object en geluid, gedeeld door alle dieren.
"""
import importlib, json, math, time
import unreal
import loop_spel as L, slurf_spel as S
from loop_spel import B, GR, O, UIT, SKC, RG, V, vs, fs, rij, wereld
import leefdier, individu, route, slurf_doen, wind
GE = importlib.import_module(O.get("geest", "mammoet_geest")); T, PG = L.T, L.PG; KROM = ["adem_borst", "adem_buik", "kauw", "knipper_half_L", "knipper_half_R", "knipper_dicht_L", "knipper_dicht_R"]; LOS = ["kaak", "oog_L", "lid_boven_L", "lid_onder_L", "oog_R", "lid_boven_R", "lid_onder_R"]; NUL = (0., 0., 0.)


class Wereld:
    def __init__(s): s.t = 0.; s.kaart = route.Kaart(T); s.voer = [B.met(f"voer_{i}") for i in range(len(T.VOER))]; s.bol = B.met("beweger"); s.dieren = []; s.rol = 0.; s.oud = None; s.eigen = []; s.geluid = None; s.wind = 0.; s.beeld = 0; s.was = None
    def prikkels(s, dt):
        """Bewegend object en geluid van dit moment. s.eigen: geluiden die de speler maakt."""
        s.t += dt; P = []; b = T.bewegend(s.t); s.beeld += 1
        if s.beeld % 2 == 0 and (s.wind or s.was):          # alleen het voorste dier heeft bewegend haar
            s.was = s.wind; s.dieren and L.waai(s.dieren[0].a.get_component_by_class(unreal.GroomComponent), wind.wind(s.t, s.wind), wind.STERKTE.get(s.wind, s.wind) if isinstance(s.wind, str) else s.wind)
        if b[3]:
            x, y = b[0], b[1]
            for d in s.dieren:          # de struik rolt om een dier heen
                a, r = math.hypot(x - d.k.x, y - d.k.y), 3.4
                if a < r: x, y = d.k.x + (x - d.k.x) / max(a, .01) * r, d.k.y + (y - d.k.y) / max(a, .01) * r
            z = L.grond(x, y); o = s.oud or (x, y); s.rol += math.hypot(x - o[0], y - o[1]) / .35; s.oud = (x, y); h = math.atan2(-(y - o[1]), x - o[0]); s.bol.set_actor_location_and_rotation(V(x * 100, -y * 100, z * 100 + 31), unreal.MathLibrary.compose_rotators(unreal.Rotator(roll=0, pitch=-math.degrees(s.rol) % 360, yaw=0), unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(h))), False, True); P.append(("beweging", x, y))
        elif s.oud: s.oud = None; s.bol.set_actor_location(V(0, 0, -500), False, True)
        g = T.geluid(s.t); s.geluid = g or s.geluid; g and P.append(("geluid", *g)); P += [("geluid", *q) for q in s.eigen]; s.eigen = []; return P


class Leefbeest(L.Dier):
    def __init__(s, actor, W, zaad=0, x=0., y=0., koers=0., samen=None):
        s.e = individu.maak(zaad); s.m = s.e["schaal"]; actor.set_actor_scale3d(V(s.m, s.m, s.m)); s.W = W; s.vast = {}; s.lagt = None; s.hand = None; s.duw = 0.; super().__init__(actor, x, y, koers); s.N = S.J["N"]; g = PG.GANG; import gang_kern as K
        s.maat = {**g, **{k: g[k] * f for k, f in s.e["gang"].items() if k in g}}; s.l.r.set_variable_from_string("gMaat", rij(fs, [float(s.maat[k]) for k in K.MAAT]))
        s.d = leefdier.Leefdier(PG, GE, T, W.kaart, s.N, zaad, s.e, vloer=lambda x, y: L.grond(x, y, s.z), L=S.J["L0"][-2] * s.m, samen=samen); W.dieren.append(s)
    def zet(s, dt):
        k, m = s.k, s.m; i = k.invoer(); i.update({q: i[q] / m for q in ("gVoor", "gZij", "gWensV", "gWensZ", "gRem")}); s.a.set_actor_location_and_rotation(V(k.x * 100, -k.y * 100, s.z * 100), unreal.Rotator(roll=0, pitch=0, yaw=-math.degrees(k.koers)), False, False); s.l.loop(gDt=dt, gPlek=(k.x / m, k.y / m, s.z / m), **i)
    def ruw(s, naam, t):
        if s.l.oud.get(naam) != t: s.l.rig().set_variable_from_string(naam, t); s.l.oud[naam] = t
    def lees(s):
        """Wat er in het vorige beeld met de slurf gebeurde. Alleen nodig als er iets te pakken of te dragen is."""
        D, m = s.d, s.m
        if s.lagt is None or D.regie is None: return
        P, Q_, raak = s.l.lees(); kop = (tuple(q * m for q in s.l.rijen("gRP", 3)[8]), s.l.rijen("gRQ", 4)[8]); D.na(s.lagt, [tuple(a * m for a in p) for p in P], Q_, [r * m for r in raak], kop)
    def leef(s, dt, prikkels=()):
        """Een beeld verder. s.hand = dict(wens=..., slurf=...) als de speler stuurt."""
        s.lees(); k, m, D = s.k, s.m, s.d; an = [(q.k.x, q.k.y) for q in s.W.dieren if q is not s]; u = s.u = D.voor(dt, k.x, k.y, s.z, k.koers, k.v, prikkels, max(s.hel, 0.) * 3, s.hand, an); s.lagt = dt; x0, y0 = k.x, k.y
        for x, y in an:          # twee dieren lopen nooit door elkaar
            for a in (-1.1, 0., 1.1):
                for b in (-1.1, 0., 1.1):
                    q = next(z for z in s.W.dieren if (z.k.x, z.k.y) == (x, y)).k; dx, dy = k.x + a * math.cos(k.koers) - x - b * math.cos(q.koers), k.y + a * math.sin(k.koers) - y - b * math.sin(q.koers); r = math.hypot(dx, dy)
                    if 1e-3 < r < 2.: k.x += dx / r * (2. - r) * min(3 * dt, 1.); k.y += dy / r * (2. - r) * min(3 * dt, 1.)
        s.stap(dt, **u["wens"]); w = u["slurf"]; w = {**w, "doel": tuple(q / m for q in w["doel"])}; w["tonus"] = min(max(w["tonus"] + s.e["slurf"].get("tonus", 0.), .2), 1.); s.l.zet(**w); s.l.dingen([(tuple(q / m for q in a), tuple(q / m for q in b), r / m, v) for a, b, r, v in u["obstakels"]], [(tuple(q / m for q in a), tuple(q / m for q in b), r / m, v) for a, b, r, v in u["grijp"]])
        s.l.loop(**u["gang"]); s.ruw("gXK", rij(fs, [u["krom"][q] for q in KROM])); s.ruw("gXH", rij(vs, [u["hoek"][q] for q in LOS]))
    def spul(s):
        """Zet het voer waar het hoort; wat in de slurf zit hangt aan het bot, zodat het in hetzelfde beeld meegaat."""
        for i, a, b, zicht in s.d.dingen():
            act = s.W.voer[i]; mijn = s.d.i == i and s.d.greep; was = s.vast.get(i); t = (a, b, zicht, mijn)
            if was == t: continue
            if was and was[3] and not mijn: act.detach_from_actor(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD)
            if not (mijn and was and was[3]):
                p, q = wereld(a), wereld(b); act.set_actor_hidden_in_game(not zicht); act.set_actor_location_and_rotation((p + q) * .5, unreal.MathLibrary.make_rot_from_x(q - p), False, True)
                if mijn: act.static_mesh_component.set_absolute(False, False, True); act.attach_to_component(s.l.c, S.J["botten"][min(s.N - 2, len(S.J["botten"]) - 1)], unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            s.vast[i] = t


CAMS = {**L.CAM, "gezicht": ((-4.6, -2.5, 2.35), (-2.0, -.1, 2.15), 62), "oog": ((-3.3, -2.1, 2.55), (-1.75, -.3, 2.45), 95), "slurf": ((-5.4, -3.6, 1.3), (-2.4, -.1, .75), 45), "mond": ((-6.2, -.9, 1.35), (-2.1, 0, 1.55), 52), "kin": ((-1.75, -2.7, .95), (-1.9, 0, 1.78), 48), "flank": ((-.2, -6.4, 1.7), (0, 0, 1.6), 45), "wijd": ((-11., -9., 3.6), (-.5, 0, 1.3), 34), "front": ((-9., .8, 1.8), (-1., 0, 1.6), 50), "bovenop": ((2., -7., 9.), (0, 0, .8), 32)}; L.CAM = CAMS


def film():
    """Scenes van een levend dier: lijst van dict(start=(x, y, koers), zaad, nood, plan=[gedrag], van, tot, beeld of beelden=[(t, naam)], klok, vacht, dieren, nabij). Vaste tijdstap, dus herhaalbaar."""
    Z = dict(i=-90, n=0, log=[], st=None); Q = O["lijst"]; dt = 1 / 60; om = max(int(round(60 / O.get("fps", 60))), 1)
    def tik(_):
        i = Z["i"]; Z["i"] += 1
        if i == -85: Z["a"] = L.klaar(B.GS.get_player_controller(B.wereld(), 0), O.get("vacht")); [x.set_actor_hidden_in_game(False) for x in B.GS.get_all_actors_with_tag(B.wereld(), "paal")]
        if i < -40: Z["echt"] = time.time(); return True
        if Z["n"] == 0 and Z["st"] is None and O.get("vacht") and time.time() - Z["echt"] < 9: return True          # het haar laadt op de achtergrond; te vroeg beginnen geeft een kaal dier
        q = Q[Z["n"]] if Z["n"] < len(Q) else None
        if q is None: (UIT / "film.json").write_text(json.dumps(Z["log"])); (UIT / "gedrag.json").write_text(json.dumps(Z.get("ged", []))); B.cmd("quit"); return False
        if Z["st"] is None:
            W = Z["W"] = Wereld(); W.t = q.get("klok", 0.); W.wind = q.get("wind", 0.); A = [Z["a"]]
            if q.get("dieren", 1) > 1 or Z.get("meer"): import loop_meet_hulp as MH; A = MH.dieren(q.get("dieren", 1)); Z["meer"] = True
            P = q.get("plekken") or [q.get("start", (0., 0., 0.))]; Z["D"] = []
            for j, a in enumerate(A):
                g = a.get_component_by_class(unreal.GroomComponent); v = q.get("vacht", O.get("vacht")); v and B.haar(g, v if j == 0 or not q.get("vacht_ver") else q["vacht_ver"]); g.set_visibility(bool(v)); L.haarveer(g, aan=v == "400000", **q.get("haar", {})); d = Leefbeest(a, W, q.get("zaad", 0) + j, *P[j % len(P)], samen=Z["D"][0].d if j else None); d.d.brein.nood.update(q.get("nood", {})); d.d.brein.plan = list(q.get("plan", [])) if j == 0 else []; Z["D"].append(d)
            Z["v"] = L.Volg(Z["D"][0]); Z["st"] = 0; return True
        f = Z["st"]; Z["st"] += 1; t = f * dt; P = Z["W"].prikkels(dt); P = [] if q.get("stil") else P
        if "hand" in q: Z["D"][0].hand = next((dict(wens={**dict(v=0., draai=0., zij=0., nood=False), **w.get("wens", {})}, blik=tuple(w["blik"]) if w.get("blik") else None, alert=w.get("alert", 0.), kauwt=w.get("kauwt", 0.), moe=w.get("moe", 0.), slurf=(w["slurf"], w.get("waarden", {})) if w.get("slurf") and abs(t - t0) < dt / 2 else None) for t0, w in reversed(q["hand"]) if t >= t0 - 1e-6), None)
        for d in Z["D"]: d.leef(dt, P); d.spul()
        if q.get("meet") and f % 15 == 0:
            d = Z["D"][0]; r = d.d.regie; k = d.k; lok = lambda p: [round(v, 3) for v in (*d.d.brein.lokaal(p[0], p[1]), p[2] - d.z)]; Z.setdefault("ged", []).append(dict(t=round(t, 2), wat=d.d.brein.stapnaam, doen=d.d.doen.wat, k=[round(v, 2) for v in (k.x, k.y, k.koers, d.z)], voer=d.d.i, **(dict(a=lok(r.d["voer"]["a"]), b=lok(r.d["voer"]["b"]), staat=r.d["voer"]["staat"], punt=lok([v * d.m for v in d.l.rijen("P", 3)[-1]]), raak=[round(v, 3) for v in d.l.getal("RAAK")], hoek=[round(v, 2) for v in d.l.getal("HOEK")], doel=lok(d.u["slurf"]["doel"]), n=d.l.rig().get_variable_as_string("n_ding"), dia=d.l.rig().get_variable_as_string("DIA")[:60]) if r else {})))
        if q["van"] - .7 <= t:
            n = next((c for t0, c in reversed(q.get("beelden", [])) if t >= t0), q.get("beeld", "schuin")); wis = n != Z.get("cam") or f == int((q["van"] - .7) / dt) + 1; Z["cam"] = n; Z["v"].zet(tuple(n) if isinstance(n, list) else n, dt, wis)
            if q["van"] - 1e-6 <= t < q["tot"] - 1e-6 and f % max(om // q.get("traag", 1), 1) == 0: b = f"b{len(Z['log']):05d}"; Z["log"].append([b, Z["n"], round(t, 3)]); B.cmd(f'Shot filename="{(UIT / (b + ".png")).as_posix()}"')
        if t >= q["tot"]: Z.setdefault("ged", []).append([d.d.brein.log for d in Z["D"]]); [d.vast.clear() for d in Z["D"]]; [x.detach_from_actor(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD) for x in Z["W"].voer]; Z["st"] = None; Z["n"] += 1
        return True
    S.bewaak(tik)
