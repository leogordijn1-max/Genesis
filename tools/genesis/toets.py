"""Toetst de bibliotheek. Elk deel staat los, dus je kunt ze naast elkaar draaien.

python tools/genesis/toets.py [deel ...]       zonder deel: alles, met drie tegelijk. Gebruik de Python van Blender of een eigen Python 3.
  gegevens     profielen, technieken, verwijzingen en documentatie (geen Blender)
  modules      losse onderdelen op zelfgemaakte proefgegevens
  mammoet      nieuwe vormbouw, houding, terrein en voetafdrukken tegen de oorspronkelijke code en vastgelegde waarden
  keten        proefvorm: vorm, vacht, bakken, sneeuw; daarna een kleine wereld met render
  rig          skelet, spiegeling, gewichten, slurfkromme en rafelharen op een zelfgemaakt proefskelet; een echt dier toetst tools/rig/toets_rig.py
  slurf        de rekenkern voor slurf, staart of tentakel op een verzonnen keten: rust, doel, lengte, oprollen, obstakel, vloer, grijpen en loslaten (geen Blender)
  gang         de rekenkern voor lopen: stilstand, voeten vast in de wereld, tempo, bocht, helling, obstakel en stoppen, op de gegevens van de mammoet in docs/fase8b (geen Blender)
  leven        gangvarianten, rakende poten met vaste zaden, en een dier dat zelf voedsel zoekt, op docs/fase8c (geen Blender, ruim een minuut)
  realtime     proefvorm klaarzetten voor Unreal, maten en trappen; het Unreal-deel zelf toetst tools/unreal
  bestanden    lokale modellen: aanwezig, keuring van v014, contact met de grond
Uitvoer komt in cache/toets. Ontbrekende lokale bestanden geven 'overgeslagen', geen goedkeuring.
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; T = H.parent; R = T.parent; UIT = R / "cache/toets"; sys.path.insert(0, str(T))
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf8")
UITSLAG = []


def eis(naam, goed, extra=""): UITSLAG.append((naam, bool(goed))); print(("GOED  " if goed else "FOUT  ") + naam + (f"  ({extra})" if extra != "" else ""), flush=True)


def over(naam, reden): UITSLAG.append((naam, None)); print(f"OVER  {naam}  ({reden})", flush=True)


def blender():
    for p in (os.environ.get("BLENDER"), shutil.which("blender"), *sorted(Path("C:/Program Files/Blender Foundation").glob("*/blender.exe"), reverse=True)):
        if p and Path(p).is_file(): return str(p)
    raise SystemExit("Blender niet gevonden; zet de omgevingsvariabele BLENDER")


def draai(script, *arg, bestand=None):
    r = subprocess.run([blender(), "-b", *([str(bestand)] if bestand else ["--factory-startup"]), "--python-exit-code", "1", "-P", str(script), "--", *map(str, arg)], capture_output=True, text=True, encoding="utf8", errors="replace", cwd=R); return r.returncode, r.stdout + r.stderr


def namen_in(pad):
    import ast
    uit = set()
    for n in ast.parse(pad.read_text(encoding="utf8")).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): uit.add(n.name)
        for t in getattr(n, "targets", []): uit |= {q.id for q in ast.walk(t) if isinstance(q, ast.Name)}
    return uit


def bestaat(verwijzing):
    """'groep/module:naam' of 'genesis.module:naam' -> bestaat het bestand en de naam erin?"""
    m, _, naam = verwijzing.partition(":"); pad = T / (m.replace(".", "/") + ".py"); return pad.is_file() and (not naam or naam in namen_in(pad))


def gegevens():
    import re, genesis
    from genesis import schema, zoek
    for soort, haal in (("creatures", genesis.creature), ("werelden", genesis.wereld)):
        for n in genesis.namen(soort):
            p = haal(n); fout, bouw = schema.controleer(p, soort); eis(f"profiel {soort}/{n}", not fout, "; ".join(fout)); weg = [v for v in schema.verwijzingen(p) if not bestaat(v.split(":")[0]) or not bestaat(v) and "_winter" not in v]; eis(f"verwijzingen {n}", not weg, ", ".join(weg)); weg = [v for v in p.VERSLAGEN if not (R / v).is_dir()]; eis(f"verslagen {n}", not weg, ", ".join(weg))
    ids = [t["id"] for t in zoek.TECHNIEKEN]; eis("technieken hebben een eigen id", len(set(ids)) == len(ids), len(ids)); velden = {"id", "domein", "wat", "modules", "wanneer", "niet", "knoppen", "combineert", "fouten", "waarom", "status", "hergebruik", "bewijs"}
    mis = [t["id"] for t in zoek.TECHNIEKEN if set(t) != velden or t["status"] not in ("getest", "deels", "experimenteel", "afgeraden") or t["hergebruik"] not in ("direct", "aanpassen", "naslag")]; eis("technieken zijn compleet", not mis, ", ".join(mis))
    mis = [f"{t['id']}: {m}" for t in zoek.TECHNIEKEN for m in t["modules"] if not bestaat(m)]; eis("modules van technieken bestaan", not mis, ", ".join(mis)); mis = [f"{t['id']}: {c}" for t in zoek.TECHNIEKEN for c in t["combineert"] if c not in ids]; eis("combinaties bestaan", not mis, ", ".join(mis)); mis = [t["bewijs"] for t in zoek.TECHNIEKEN if not (R / t["bewijs"]).is_file()]; eis("bewijs bestaat", not mis, ", ".join(mis))
    weg = []
    for d in [*(R / "docs").rglob("*.md"), *(R / ".claude/skills").rglob("*.md"), R / "README.md"]:
        for l in re.findall(r"\]\(([^)#\s]+)", d.read_text(encoding="utf8")):
            if not l.startswith(("http", "mailto")) and not (d.parent / l).exists(): weg.append(f"{d.relative_to(R).as_posix()} -> {l}")
    eis("links in documentatie en skills", not weg, "; ".join(weg)[:600]); r = subprocess.run([sys.executable, str(T / "controle.py")], capture_output=True, text=True, encoding="utf8", errors="replace"); eis("controle.py", r.returncode == 0, (r.stdout + r.stderr).strip()[-160:])


def modules():
    import bpy, numpy as np, genesis
    from genesis import vormbouw, houding, keuring, kader, meten, proefvorm
    for a in ("wereld/stoffen", "dier/stoffen", "wereld/scene", "wereld/gebergte", "wereld/weer", "wereld/detail", "vacht/groom", "vacht/sneeuw", "vacht/weergave", "vacht/profielen.wolf", "vacht/profielen.mammoet_v014", "wereld/profielen.mammoetsteppe_winter", "dier/beeld", "dier/lijfvelden", "huidstudie/velden", "huidstudie/kaart", "retopo/net", "retopo/huid", "retopo/diagnose", "retopo/herstel", "retopo/uvherstel", "retopo/vervorm", "mammoet/sdf", "mammoet/plooi", "mammoet/houding"):
        try: genesis.haal(a); f = ""
        except Exception as e: f = repr(e)
        eis("laden " + a, not f, f)
    eis("twee keer stoffen.py blijft gescheiden", hasattr(genesis.haal("wereld/stoffen"), "sneeuw") and hasattr(genesis.haal("dier/stoffen"), "ivoor") and not hasattr(genesis.haal("wereld/stoffen"), "ivoor"))
    # vorm in meters en dezelfde vorm op een andere maas
    V, F, _ = vormbouw.huid(proefvorm.spec(), .03, (-.85, -.5, -.06), (.85, .5, 1.45), eenheid=.007, grond=0., n=4, melding=lambda s: None); V2, F2, _ = vormbouw.huid(proefvorm.spec(), .022, (-.85, -.5, -.06), (.85, .5, 1.45), eenheid=.007, grond=0., n=4, melding=lambda s: None); a, b = keuring.net(V, F), keuring.net(V2, F2)
    eis("vormbouw: gesloten, een deel, vierhoeken", a["open_randen"] == a["niet_manifold"] == 0 and a["delen"] == 1 and a["vierhoeken"] == 1, a); eis("vormbouw: inhoud gelijk bij andere maas", abs(a["inhoud_m3"] / b["inhoud_m3"] - 1) < .01, f"{a['inhoud_m3']} en {b['inhoud_m3']} m3"); c = keuring.contact(V2, .03); eis("contact: drie poten op hun plek", len(c) == 3 and max(min(np.hypot(q["midden"][0] - x, q["midden"][1] - y) for q in c) for x, y in proefvorm.POTEN) < .01, [q["midden"] for q in c])
    m, f = keuring.keur(V2, F2, dict(voeten=4)); eis("keuring meldt een fout aantal voeten", len(f) == 1 and "voeten" in f[0], f); G = [g for g in F[1:]]; eis("keuring ziet een gat", keuring.net(V, np.array(G))["open_randen"] == 4)
    t = np.linspace(0, 1, 30); pad = np.stack([t, 0 * t, .3 * t * t, .05 * (1 - .8 * t), .05 * (1 - .8 * t)], 1); v, f = vormbouw.veeg(pad, 24); q = keuring.net(v, [np.array(x) for x in f]); eis("veeg: gesloten buis", q["open_randen"] == q["niet_manifold"] == 0 and q["inhoud_m3"] > 0, q["inhoud_m3"])
    W = houding.pas_toe(V, [dict(soort="draai", as_=(0, 0, 1), punt=(0, 0, 0), graden=90, gewicht=lambda R: np.ones(len(R))), dict(soort="schuif", vector=(9, 9, 9), alleen=("tand",), gewicht=lambda R: np.ones(len(R)))]); eis("houding: vol gewicht is een starre draaiing", np.abs(W - np.stack([-V[:, 1], V[:, 0], V[:, 2]], 1)).max() < 1e-9)
    for r in ("driekwart", "zij", "voor", "boven"):
        plek, doel, mm = kader.kader(V, r); k = (doel - plek) / np.linalg.norm(doel - plek); op = np.array([0, 0, 1.]); u = np.cross(k, op); u /= np.linalg.norm(u); w = np.cross(u, k); d = (V - plek) @ k; x, y = np.abs((V - plek) @ u / d).max() / (18 / mm), np.abs((V - plek) @ w / d).max() / (18 / mm * .5625); eis(f"kader {r}: past en vult het beeld", max(x, y) <= 1 and max(x, y) > .85, f"{x:.2f} x {y:.2f}")
    # wereld zonder rivier, zonder dier, en met een spoor in een andere richting
    af, te, pr = genesis.haal("wereld/afdruk"), genesis.haal("wereld/terrein"), genesis.haal("wereld/profielen.mammoetsteppe"); p = {k: w for k, w in pr.TERREIN.items() if k not in ("rivier", "vrij")}; x, y = np.meshgrid(np.linspace(-30, 60, 120), np.linspace(-30, 60, 120)); x, y = x.ravel(), y.ravel(); z = te.Terrein(p).alles(x, y); eis("terrein zonder rivier en zonder dier", np.isfinite(z["z"]).all() and np.ptp(z["z"]) < 8 and (z["z"] >= z["bodem"] - 1e-9).all(), f"hoogteverschil {np.ptp(z['z']):.1f} m")
    voet = dict(midden=(0., 0.), straal=np.full(48, .1), zool=0., zaad=3); s = np.array([q["midden"] for q in af.spoor([{**voet, "richting": (0, 1)}], 1., 5)]); eis("spoor loopt tegen de looprichting in", (np.diff(s[:, 1]) > 0).all() and s[:, 1].max() < -.7 and np.abs(s[:, 0]).max() < .4)
    gb = genesis.haal("wereld/gebergte"); g = dict(net=(160, 60), lengte=9000., diepte=3000., hoogte=600., golf=1500., zaad=5, stappen=8, snij=.03, dicht=2., flank=(20., 35.), helt=(.8, .6), wind=(1, 0), breuk=48., macht=.42, fijn=1); h1, h2 = gb.groei(g), gb.groei(g); eis("bergen: zelfde zaad, zelfde berg", np.array_equal(h1[0], h2[0]) and np.isfinite(h1[0]).all())
    # rimpels: na het gelijktrekken moet de fase tussen buren kloppen met de gevraagde breedte
    ve = genesis.haal("huidstudie/velden"); n = 70; gx, gy = np.meshgrid(np.arange(n) * .002, np.arange(n) * .002); P = np.stack([gx, gy, 0 * gx], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n)[:-1, :-1].ravel(); Q = np.stack([i, i + 1, i + n + 1, i + n], 1); a_, b_ = ve.ribben(Q); N = np.tile([0, 0, 1.], (len(P), 1)); d = np.tile([0, 1., 0], (len(P), 1)); z, w = ve.golf(P, N, d, np.full(len(P), .016), a_, b_, 1, 200); D = P[b_] - P[a_]; f = (D * w[a_]).sum(1) * 2 * np.pi / .016; e = np.abs(np.angle(z[b_] * np.conj(z[a_] * np.exp(1j * f)))); eis("rimpelveld: gevraagde breedte komt terug", np.median(e) < .15, f"mediane fasefout {np.median(e):.3f} rad")
    hu = genesis.haal("retopo/huid"); K = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float); k = np.array([[0, 1, 3, 2], [4, 6, 7, 5]]); U = np.array([[[0, 0], [.2, 0], [.2, .2], [0, .2]], [[.5, 0], [.7, 0], [.7, .2], [.5, .2]]]); s, om, _ = hu.rek(K, k, U); eis("uv: twee eilanden, geen rek", len(set(hu.eilanden(U, k))) == 2 and np.abs(s - 1).max() < 1e-6)
    M = meten.meet(lambda: time.sleep(.6), 200); eis("meten: tijd en geheugen", .5 < M["seconden"] < 5 and (M["ram_mb"] > 50 or sys.platform != "win32"), M)
    sn = genesis.haal("vacht/sneeuw"); vv = sn.verwering("auto", np.array([-.7, -.4, 0]), np.array([.7, .4, 1.3])); eis("verwering schaalt mee met de hoogte", vv["laag"][1] < .25 and vv["kop"][1] < 1.3, vv["laag"])


def mammoet():
    import bpy, numpy as np, genesis
    from genesis import vormbouw, houding, keuring
    w = genesis.creature("mammoet"); q = w.TECHNIEK; s = q["schaal"]; oud = UIT / "mammoet-oud.blend"; UIT.mkdir(parents=True, exist_ok=True); oud.unlink(missing_ok=True); c, t = draai(T / "mammoet/bouw.py", oud, "--voxel", .03); eis("oorspronkelijke bouw.py draait", c == 0, t[-300:] if c else "")
    V, F, _ = vormbouw.huid(dict(paden=[T / q["vorm"]["map"]], klasse=q["vorm"]["klasse"], args=q["vorm"]["args"]), .03 / s, q["laag"], q["hoog"], q["dicht"], grond=q["grond"], melding=lambda s: None); V = (V - np.array(q["oorsprong"])) * s
    bpy.ops.wm.open_mainfile(filepath=str(oud)); A, G = keuring.punten(bpy.data.objects["huid"]); gelijk = np.array_equal(F, G); eis("vormbouw geeft dezelfde huid als bouw.py", gelijk and np.abs(A - V).max() < 1e-5, f"{len(V)} punten, grootste verschil {np.abs(A - V).max() * 1000 if gelijk else -1:.5f} mm")
    m, f = keuring.keur(V, F, w.KEUR, w.STAND); eis("keuring van de basisvorm", not f, f or f"{m['schoft']} m schoft, {m['voeten']} voeten"); oudh = genesis.haal("mammoet/houding")
    for deel, slurf in (("huid", True), ("slagtand", False)): d = np.abs(oudh.warp(V, slurf) - houding.pas_toe(V, w.houding(), deel)).max(); eis(f"houding als gegevens is gelijk ({deel})", d < 1e-9, f"{d:.1e} m")
    # terrein met de vastgelegde zolen van v014
    ref = json.loads((H / "referentie.json").read_text(encoding="utf8")); af, te = genesis.haal("wereld/afdruk"), genesis.haal("wereld/terrein"); Z = [dict(midden=tuple(q["midden"]), straal=np.array(q["straal"]), zool=q["zool"], oud=0., zaad=q["zaad"], richting=(-1, 0), rand=.045) for q in ref["zolen"]]
    for naam in ("mammoetsteppe", "mammoetsteppe_winter"):
        x = terreinproef(te, af, genesis.haal("wereld/profielen." + naam), w.STAND, Z); d = {k: max(abs(a - b) for a, b in zip(x[k], ref[naam][k])) for k in ref[naam]}; eis(f"terrein {naam} gelijk aan fase 6B", max(d.values()) < 1e-5, f"grootste afwijking {max(d.values()):.1e}")


def terreinproef(te, af, pr, stand, Z):
    """Een paar kentallen per veld op vaste plekken; genoeg om elke wijziging in de formules te zien."""
    import numpy as np
    p = {**pr.TERREIN, "wind": pr.WIND, "kern": stand["kern"], "vlakte": stand["vlakte"]}; TT = te.Terrein(p, af.spoor(Z, pr.STAP["pas"], pr.STAP["eerder"]) + Z, [dict(x=x, y=y, straal=s, zaad=z) for x, y, s, z in pr.ROTSEN]); r = np.random.default_rng(1); n = 60000; d = 200 * r.random(n) ** 2.5; h = r.random(n) * 6.2832; u = TT.alles(d * np.cos(h), d * np.sin(h), np.maximum(d * .002, .01)); return {k: [round(float(q), 7) for q in (w.astype(float).mean(), w.astype(float).std(), *w[::6000])] for k, w in u.items()}


def keten():
    import genesis
    UIT.mkdir(parents=True, exist_ok=True); w, b, s = UIT / "werk-vorm.blend", UIT / "bak-vorm.blend", UIT / "winter-vorm.blend"
    for naam, scr, arg, bron in (("proefvorm met vacht", H / "proefvorm.py", (w, "vacht"), None), ("bakken", T / "vacht/bak.py", (b, 1, 1, "PROEF_KLAAR"), w), ("sneeuw op maat van de vorm", T / "vacht/sneeuw.py", (b, s, "--wezen", "auto", "--korrels", 20000), None)):
        c, t = draai(scr, *arg, bestand=bron); eis(naam, c == 0 and arg[0].is_file(), t[-500:] if c else next((l for l in reversed(t.splitlines()) if l.startswith(("PROEF", "GEBAK", "VERW"))), ""))
        if c: return
    p = UIT / "wereld-vorm.png"; p.unlink(missing_ok=True); c, t = draai(T / "wereld/scene.py", p, "--profiel", "mammoetsteppe_winter", "--licht", "gezicht_zon", "--dier", s, "--wezen", "auto", "--plek=5.2,-4.4,1.1,0,0,.8,50,5.6", "--fijn", .03, "--breed", 640, "--samples", 32, "--zonder", "ADEM"); eis("wereld met de proefvorm", c == 0 and p.is_file(), t[-500:] if c else next((l for l in t.splitlines() if l.startswith("BEELD")), "")); eis("wereld vindt drie zolen zonder profiel", t.count("ZOOL") == 3, t.count("ZOOL"))

    p = UIT / "wereld-kaal.png"; p.unlink(missing_ok=True); c, t = draai(T / "wereld/scene.py", p, "--profiel", "proefvlakte", "--camera", "A", "--licht", "ochtend", "--dier", "geen", "--fijn", .04, "--breed", 640, "--samples", 24); eis("kleinste wereldprofiel, zonder rivier, stenen en dier", c == 0 and p.is_file(), t[-700:] if c else next((l for l in t.splitlines() if l.startswith("BEELD")), ""))

def realtime():
    UIT.mkdir(parents=True, exist_ok=True); w, u = UIT / "unreal-vorm.blend", UIT / "unreal"; [q.unlink() for q in u.glob("*") if q.is_file()]
    for p in (T / "unreal").glob("*.py"): compile(p.read_text(encoding="utf8"), str(p), "exec")
    import types, numpy as np
    for m in ("pxr",): sys.modules.setdefault(m, types.SimpleNamespace(Usd=0, UsdGeom=0, Sdf=0, Vt=0, Gf=0))
    sys.path.insert(0, str(T / "unreal")); import vacht_usd, kijker; r = np.random.default_rng(1); W = r.random((20000, 3)).astype(np.float32); L = r.uniform(.01, .2, 20000); open_ = np.where(W[:, 0] > .5, 4., 1.)
    i, _ = vacht_usd.kies(W, L, 4000, .5, [], np.random.default_rng(2)); j, _ = vacht_usd.kies(W, L, 4000, 0., [], np.random.default_rng(2), open_); eis("haarkeuze: juiste aantal, geen dubbele", abs(len(i) - 4000) < 3 and len(set(i)) == len(i), len(i)); eis("haarkeuze: lange haren vaker", L[i].mean() > 1.1 * L.mean(), round(float(L[i].mean() / L.mean()), 2)); q = (W[j, 0] > .5).mean(); eis("haarkeuze: korte wol naar open plekken", .74 < q < .86, round(float(q), 2))
    for f in (T / "unreal/profielen").glob("*.json"):
        P = json.loads(f.read_text(encoding="utf8"))
        if "kwaliteit" in P: k = kijker.kijker("Proef", P) + kijker.hud(P); eis(f"viewer uit {f.stem}: haakjes en alle standen", k.count("(") == k.count(")") and all(n + ": " in k for n in P["kwaliteit"]) and all(f"weergave_{n}" in k for n in P["licht"]))
        for a, l in P.get("vacht", {}).get("lods", {}).items(): eis(f"uitdunning {f.stem} {a}: aflopend en nooit altijd aan", l[0][0] == 1 and all(p[0] > q[0] and p[1] >= q[1] for p, q in zip(l, l[1:])) and all(q[0] < 1 for q in l[1:]))
    import gpuwacht
    def geweigerd(o):
        try: gpuwacht.verbied([o]); return False
        except SystemExit: return True
    eis("gevaarlijke instelling geweigerd", geweigerd("r.HairStrands.Visibility.ComputeRaster 1") and not geweigerd("r.HairStrands.MinLOD 1"))
    c, t = draai(H / "proefvorm.py", w, "vacht"); eis("proefvorm met vacht", c == 0 and w.is_file(), t[-300:] if c else "")
    if c: return
    c, t = draai(T / "unreal/uitvoer.py", u, T / "unreal/profielen/driepoot.json", bestand=w); eis("uitvoer voor Unreal", c == 0 and (u / "overdracht.json").is_file(), t[-500:] if c else "")
    if c: return
    f = json.loads((u / "overdracht.json").read_text(encoding="utf8")); h, d = f["huid"], f["delen"]; eis("maten in centimeters", 120 < h["max"][2] < 145 and abs(h["min"][2]) < 1, h["max"]); eis("haren liggen om de huid", all(0 < b - a < 8 for a, b in zip(h["max"], f["haren"]["max"])), f["haren"]["max"])
    for s in ("kaarten", "plukken", "onder"): n = [d[f"{s}_{i}"]["driehoeken"] for i in range(3)]; eis(f"{s}: elke trap minstens de helft lichter", n[0] >= 2 * n[1] >= 4 * n[2], n)
    weg = [n for n in ("ijk.fbx", "huid.fbx", "dier.fbx", "dier_onder_2.fbx", "T_kleur.png", "T_normaal.png", "T_ruw.png", "T_haar.png", *[f"vacht_{n}.abc" for n in f["haren"]["dichtheden"]]) if not (u / n).is_file()]; eis("alle bestanden geschreven", not weg, weg or "")



def rig():
    """De algemene rigdelen op een dier dat geen mammoet is: andere maat, twee poten per kant, korte staart."""
    import bpy, numpy as np; from types import SimpleNamespace as N; sys.path[:0] = [str(T / "rig"), str(T / "rig/profielen")]
    import skelet, gewicht, vachtveld; from besturing import basis
    X = np.stack([np.linspace(.5, .9, 5), np.zeros(5), np.linspace(.8, .4, 5)], 1); P = N(BOTTEN={"wortel": (None, (0, 0, 0), (-.2, 0, 0), (0, 0, 1)), "romp": ("wortel", (.5, 0, .8), (-.4, 0, .9), (0, 0, 1)), "dij_R": ("romp", (.4, .2, .75), (.35, .2, .4), (-1, 0, 0)), "scheen_R": ("dij_R", (.35, .2, .4), (.42, .2, .05), (-1, 0, 0))}, HALF={"knie_h": ("dij", "scheen")}); r = skelet.bouw("proef", P, skelet.keten("staart", "romp", X, (0, 0, 1))); b = r.data.bones
    eis("skelet: gespiegeld met eigen ouder", b["scheen_L"].parent.name == "dij_L" and abs(b["scheen_L"].head_local.y + .2) < 1e-6 and b["knie_h_L"].parent.name == "dij_L"); eis("skelet: links en rechts buigen om dezelfde as", (b["dij_L"].matrix_local.col[0].xyz - b["dij_R"].matrix_local.col[0].xyz).length < 1e-5); eis("skelet: keten sluit aan", all((b[f"staart_{i:02d}"].tail_local - b[f"staart_{i + 1:02d}"].head_local).length < 1e-6 for i in range(1, 4))); eis("skelet: wortel vervormt niet", not b["wortel"].use_deform); eis("skelet: namen passen in Unreal", not any("." in q.name for q in b))
    W = {f"b{i}": np.r_[np.full(50, .1), np.random.default_rng(i).random(50)] for i in range(12)}; A = gewicht.beperk(W, list(W)); eis("gewicht: hooguit 8 botten, ook bij gelijke waarden, som 1", (A > 0).sum(1).max() == 8 and abs(A.sum(1) - 1).max() < 1e-9); eis("gewicht: naar zwaarder net is het gemiddelde van de ouders", np.allclose(gewicht.mee(A, np.array([[0, 60], [3, 3]])), [(A[0] + A[60]) / 2, A[3]]))
    B = basis(40, 7); eis("slurfkromme: gewichten tellen op tot 1 en raken begin en eind", abs(B.sum(1) - 1).max() < 1e-9 and B[0, 0] == 1 and abs(B[-1, -1] - 1) < 1e-9)
    s = np.linspace(0, .3, 6); lok = np.stack([np.stack([np.full(6, q * .002), 0 * s, s], 1) for q in range(40)]); los = np.stack([np.stack([np.full(6, .001), .001 + .1 * s, .15 + s / 3], 1)]); H = np.concatenate([lok, los]).astype(np.float32).reshape(-1, 3); d = np.full(len(H), 1e-4, np.float32); v = N(van=np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0.]]), F=np.array([[0, 1, 2, 3]])); oud = H[-1].copy(); n = vachtveld.aan_lok(v, [H], [d], [6]); eis("rafelhaar krijgt de wortel van zijn lok, het uiteinde blijft", n == 1 and abs(H[-6, 2]) < 1e-6 and d[-6] == 0 and np.allclose(H[-1], oud, atol=1e-6), n)


def slurf():
    """De rekenkern op een staart die niets met de mammoet te maken heeft."""
    import numpy as np; sys.path.insert(0, str(T / "rig")); import slurf_keten as KT, slurf_sim as SS, slurf_regie as RG; UIT.mkdir(parents=True, exist_ok=True); f = UIT / "keten.json"; n = 12; X = np.stack([np.linspace(0, 1.1, n + 1), 0 * np.arange(n + 1.), np.linspace(1, .75, n + 1)], 1); R = np.linspace(.07, .015, n + 1); f.write_text(json.dumps(KT.maak(X, R)), encoding="utf8"); stil = lambda b: np.eye(4)
    def loop(w, duur=4., stang=()):
        S = SS.Slurf(f); B = []
        for i in range(int(duur * 60)): S.stap(1 / 60, stil, w(i / 60), stang); B.append(S.P)
        return np.array(B)
    P = loop(lambda t: {}, 2.); eis("slurf: rust blijft rust", abs(P[-1] - X).max() < .01 and np.linalg.norm(np.diff(P[-30:], axis=0), axis=2).max() < 1e-4, round(float(abs(P[-1] - X).max()), 4))
    d = np.array([.6, .3, .5]); P = loop(lambda t: dict(doel=tuple(d), doel_kracht=min(t, 1.))); e = np.linalg.norm(P[-1, -1] - d); eis("slurf: punt haalt een doel", e < .01, f"{e * 1e3:.1f} mm")
    P = loop(lambda t: dict(rol=min(t / 2, .8))); L = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1); D = np.linalg.norm(P[-1][:, None] - P[-1][None], axis=2) - R[:, None] - R[None]; i, j = np.triu_indices(n + 1, 4); eis("slurf: oprollen houdt lengte en dikte", abs(L / L[0] - 1).max() < .03 and D[i, j].min() > -.02, f"lengte {L.min() / L[0]:.3f}-{L.max() / L[0]:.3f}, eigen contact {D[i, j].min() * 1e3:.0f} mm")
    P = loop(lambda t: dict(doel=(.8, 0, .3), doel_kracht=min(t, 1.)), stang=[((.5, -.6, .7), (.5, .6, .7), .05, 2)]); m = (np.linalg.norm(P[..., [0, 2]] - [.5, .7], axis=2) - R - .05)[:, 2:].min(); eis("slurf: raakt een stang en gaat er niet doorheen", -.005 < m < .01, f"{m * 1e3:.0f} mm")
    P = loop(lambda t: dict(krul=-140 * min(t, 1.), gr_p=(0, 0, .45))); m = (P[..., 2] - R - .45)[-60:].min(); eis("slurf: ligt na een krul op de vloer en niet eronder", m > -.002, f"{m * 1e3:.1f} mm")
    G = RG.Regie(dict(duur=1, sleutels=[(0, {}), (1., dict(krul=10.))], dingen=dict(bal=dict(a=(0, 0, 1.), b=(.01, 0, 1.), r=.03, grijp=True))), RG.STANDAARD, 1); P, Q = [(0, 0, 1.1), (0, 0, 1.)], [(0, 0, 0, 1)]; [G.na(k / 60, 1 / 60, P, Q, [.1, .03], (0., 1.)) for k in range(20)]; los = G.d["bal"]["staat"]; [G.na(k / 60, 1 / 60, P, Q, [.1, .03], (1., 1.)) for k in range(20)]; vast = G.d["bal"]["staat"]; eis("slurf: een ding hecht pas bij contact aan twee kanten", los == "ligt" and vast == "vast", f"een kant: {los}, twee kanten: {vast}")


def leven():
    """Gangvarianten, botsing tussen poten en een kort eigen leven, op de gegevens in docs/fase8c. Vaste zaden: elke fout is te herhalen."""
    sys.path[:0] = [str(T / "rig"), str(T / "rig/profielen")]; import gang_bots as GB, leef_sim as LS, namen
    d = R / "docs/fase8c"; geg, sl = str(d / "gang.json"), str(d / "slurf.json"); q = namen.botst(); eis("leven: rekenkernen delen geen namen", not q, q)
    B = GB.alles(geg, n=8, zaad=1, kern=5); erg = {k: v["ergst"][2] for k, v in B.items()}; k = min(erg, key=erg.get); eis("leven: poten raken elkaar niet in 28 vaste bochten en 8 ritten", erg[k] > -1., f"krapst {k} {erg[k]} cm"); eis("leven: geen poot rekt te ver", max(v["rek"] for v in B.values()) < 1.06, max(v["rek"] for v in B.values()))
    A = GB.alles(geg, maat_8b(), 0, 1, "mammoet_gang", 5); eis("leven: de toets ziet wel de botsingen van fase 8B", min(v["ergst"][2] for v in A.values()) < -5., min(v["ergst"][2] for v in A.values()))
    z, m, F, log, dl = LS.een((geg, sl, 4, dict(duur="150", nood="honger:1.0"))); eis("leven: pakt voedsel en brengt het naar de mond", m["gepakt"] >= 1 and m["bek"] and max(m["bek"]) < .3, f"{m['gepakt']} gepakt, afstand tot de bek {m['bek']}"); eis("leven: 150 s zonder fout", not F, F[:3]); eis("leven: steeds iets anders", len({x["wat"] for x in log}) >= 5, len({x["wat"] for x in log}))
    a, b = LS.een((geg, sl, 3, dict(duur="20"))), LS.een((geg, sl, 3, dict(duur="20"))); eis("leven: zelfde zaad, zelfde leven", a[3] == b[3] and a[1]["poot_cm"] == b[1]["poot_cm"])


def maat_8b():
    import mammoet_gang as G; return G.GANG


def bestanden():
    import genesis
    for soort, haal in (("creatures", genesis.creature), ("werelden", genesis.wereld)):
        for n in genesis.namen(soort):
            for k, f in haal(n).BESTANDEN.items(): (eis if (R / f).is_file() else over)(f"{n}: {k}", True if (R / f).is_file() else "niet in Git: " + f)
    w = genesis.creature("mammoet"); f = R / w.BESTANDEN["model"]; UIT.mkdir(parents=True, exist_ok=True)
    if not f.is_file(): return over("keuring v014", "model ontbreekt")
    c, t = draai(H / "keuring.py", UIT / "keur-v014.json", "--wezen", "mammoet", bestand=f); eis("keuring v014 in houding", c == 0, t[-300:] if c else "")


def gang():
    """De loopkern op vier soorten grond. Gebruikt opgeslagen gegevens, dus geen Blender en geen model nodig."""
    import numpy as np; sys.path[:0] = [str(T / "rig"), str(T / "rig/profielen")]; import gang_sim as GS, gang_regie as GR, mammoet_gang as PG; geg = str(T.parent / "docs/fase8b/gang.json")
    class Grond:
        def __init__(s, k=0., bult=0.): s.k, s.b = k, bult
        def grond(s, x, y): return -s.k * x
        def hoogte(s, x, y): return s.grond(x, y) + (s.b if abs(x + 3.) < .12 else 0.)
        def normaal(s, x, y): n = np.array([s.k, 0, 1.]); return tuple(n / np.linalg.norm(n))
    def loop(w, duur, fps=60, **vast):
        g = GS.Gang(geg, w); k = GR.Koers(PG, 0., 0., 0.); VP, los = [], []
        for f in range(int(duur * fps)): k.stap(1 / fps, helling=w.k, **{q: (v(f / fps) if callable(v) else v) for q, v in vast.items()}); g.stap(1 / fps, k.x, k.y, w.grond(k.x, k.y), **k.invoer()); VP.append([tuple(q) for q in g.g["gVP"]]); los.append(list(g.g["gLos"]))
        VP, L = np.array(VP), np.array(los) > 0; st = ~L[1:] & ~L[:-1]; return VP, L, k, float((np.linalg.norm(np.diff(VP, axis=0), axis=2) * st).max()) * 1e3
    hoog = lambda w, VP, L: float(np.abs(np.where(L, 0, VP[..., 2] - np.vectorize(w.hoogte)(VP[..., 0], VP[..., 1])))[30:].max()) * 1e3; w = Grond()
    VP, L, k, s = loop(w, 4.); eis("gang: stil blijft stil", not L[30:].any() and s < .01, f"{s:.2f} mm")
    VP, L, k, s = loop(w, 14., v=1.3); td = np.flatnonzero(L[360:-1, 0] & ~L[361:, 0]); pas = np.diff(td).mean() / 60; duty = 1 - L[360:].mean(); eis("gang: normale stap past bij olifanten", 1.7 < pas < 2.3 and .64 < duty < .76, f"pas {pas:.2f} s, steun {duty:.2f}"); eis("gang: voeten schuiven niet", s < .01, f"{s:.3f} mm"); eis("gang: hooguit twee voeten los", L.sum(1).max() <= 2, int(L.sum(1).max())); eis("gang: nooit twee voorvoeten of achtervoeten tegelijk los", not (L[:, 0] & L[:, 2]).any() and not (L[:, 1] & L[:, 3]).any())
    VP, L, k, s = loop(w, 10., v=3.4); eis("gang: ook snel altijd een voet aan de grond", L.sum(1).max() <= 3 and s < .01, f"{int(L.sum(1).max())} los, {k.v:.1f} m/s")
    VP, L, k, s = loop(w, 10., v=1., draai=.2); eis("gang: bocht zonder schuiven", s < .01 and abs(k.koers) > 1., f"{np.degrees(k.koers):.0f} graden")
    VP, L, k, s = loop(w, 14., v=lambda t: 1.3 if t < 6 else 0.); eis("gang: komt tot rust", not L[-60:].any() and s < .01)
    h = Grond(k=.17); VP, L, k, s = loop(h, 9., v=1.2); e = hoog(h, VP, L); eis("gang: voeten op de helling", e < 12, f"{e:.1f} mm")
    b = Grond(bult=.18); VP, L, k, s = loop(b, 10., v=.8); i = [np.flatnonzero(np.abs(VP[:, q, 0] + 3.) < .10) for q in range(4)]; r = min(float(VP[a, q, 2].min()) for q, a in enumerate(i) if len(a)); eis("gang: stapt over een balk van 18 cm", r > .17, f"{r * 100:.0f} cm")
    A, B = loop(w, 8., 30, v=1.3)[2], loop(w, 8., 120, v=1.3)[2]; eis("gang: zelfde weg bij 30 en 120 beelden", abs(A.x - B.x) < .1, f"{abs(A.x - B.x) * 100:.1f} cm")


DELEN = dict(gegevens=gegevens, modules=modules, mammoet=mammoet, keten=keten, rig=rig, slurf=slurf, gang=gang, leven=leven, realtime=realtime, bestanden=bestanden); IN_BLENDER = ("modules", "mammoet", "rig")


def main():
    binnen = "--" in sys.argv; a = sys.argv[sys.argv.index("--") + 1:] if binnen else sys.argv[1:]
    if [q for q in a if q not in DELEN]: raise SystemExit(__doc__)
    if len(a) != 1:      # elk deel een eigen proces; keten is de enige met een render
        from concurrent.futures import ThreadPoolExecutor
        def een(d): t = time.time(); r = subprocess.run([sys.executable, __file__, d], capture_output=True, text=True, encoding="utf8", errors="replace"); return d, r, time.time() - t
        fout = weg = 0
        with ThreadPoolExecutor(3) as ex:
            for d, r, t in ex.map(een, a or DELEN): print(f"\n== {d}, {t:.0f} s\n{r.stdout.strip()}" + (f"\n{r.stderr.strip()[-600:]}" if r.returncode else ""), flush=True); fout += r.returncode != 0; weg += sum(l.startswith("OVER") for l in r.stdout.splitlines())
        print("\nGEEN FOUTEN" + (f", {weg} controles overgeslagen" if weg else "") if not fout else f"\n{fout} DEEL/DELEN MET FOUTEN"); raise SystemExit(bool(fout))
    if a[0] in IN_BLENDER and not binnen: c, t = draai(__file__, a[0]); print("\n".join(l for l in t.splitlines() if l.startswith(("GOED", "FOUT", "OVER", "UITSLAG", "Traceback", "  File")) or "Error" in l)); raise SystemExit(c)
    DELEN[a[0]](); n = [sum(g is w for _, g in UITSLAG) for w in (True, False, None)]; print(f"UITSLAG {a[0]}: {n[0]} goed, {n[1]} fout, {n[2]} overgeslagen", flush=True)
    if n[1] or not UITSLAG: raise SystemExit(1)


if __name__ == "__main__": main()
