"""Zet een wereld in elkaar uit losse onderdelen en een profiel, en rendert of bewaart hem.

blender -b --factory-startup --python-exit-code 1 -P tools/wereld/scene.py -- UIT.png|UIT.blend --profiel mammoetsteppe --camera C --licht gouden [--dier models/local/mammoet-bak-licht.blend | --dier geen] [--fijn .02] [--breed 960] [--samples 48] [--regio x0,x1,y0,y1] [--plek x,y,z,dx,dy,dz,mm,f]

Meerdere uitkomsten uit een opbouw: --reeks "UIT1.png:licht=ochtend;UIT2.png:licht=diffuus". Het dier wordt gekoppeld, dus het bronbestand verandert nooit.
"""
import argparse, importlib, json, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
W = Path(__file__).resolve().parent; T = W.parent; sys.path[:0] = [str(W), str(T), str(T / "dier")]
import apparaat, beeld, afdruk, terrein, bergen, gebergte, rotsen, begroeiing, licht, stoffen, detail, weer
import genesis; from genesis.meten import meet
from ruis import fbm, zacht
D = bpy.data


def in_groep(sc, naam, objs):
    c = D.collections.get(naam) or D.collections.new(naam)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    for o in objs: c.objects.link(o)
    return c


def dier(sc, pad, groep="DIER"):
    """Koppelt het gebakken dier in een eigen verzameling, zodat werkvenster en render een andere versie kunnen tonen."""
    with D.libraries.load(str(Path(pad).resolve()), link=True) as (a, b): b.collections = [a.collections[0]]
    c = b.collections[0]; g = in_groep(sc, groep, []); g.children.link(c); return g


def zolen(P, rand, zaad=3, zool=None, richting=(-1, 0)):
    """Punten op de grond -> voeten met midden, omtrek en diepte. zool komt uit STAND van het wezenprofiel; zonder zool worden losse contactplekken vanzelf gevonden."""
    z = zool or {}; q = P[P[:, 2] < z.get("hoogte", .045)]; q = q[q[:, 0] > z.get("vanaf_x", -1e9)]; uit = []; delen = []
    if "aantal" in z:
        for _ in range(z["aantal"]): m = q[q[:, 0].argmin()]; bij = (np.hypot(q[:, 0] - m[0] - z["naar_midden"], q[:, 1] - m[1]) < z["straal"]) & (np.sign(q[:, 1]) == np.sign(m[1])); delen.append(q[bij]); q = q[~bij]
    else: delen = [q[i] for i in afdruk.groepen(q)]
    for i, v in enumerate(delen): mid, s = afdruk.omtrek(v[:, :2]); uit.append(dict(midden=tuple(mid), straal=s, zool=float(P[:, 2].min()), oud=0., zaad=zaad + i, richting=richting, rand=rand)); print("ZOOL", np.round(mid, 2), "straal", s.min().round(3), s.max().round(3), len(v))
    return uit


def kijk(p, plek=""):
    if plek: x = [float(q) for q in plek.split(",")]; return Vector(x[:3]), Vector(x[3:6]), x[6], x[7]
    return Vector(p["plek"]), Vector(p["doel"]), p["mm"], p["f"]


def camera(sc, plek, doel, mm, f, clip=90000.):
    c = D.cameras.new("camera"); o = D.objects.new("camera", c); sc.collection.objects.link(o); sc.camera = o; c.lens = mm; c.clip_start = .05; c.clip_end = clip; o.location = plek; o.rotation_euler = (doel - plek).to_track_quat("-Z", "Y").to_euler(); c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = (doel - plek).length; return o


def verspreid(r, n, cam, k, fov, rmin, rmax, macht=1.6):
    """Willekeurige plekken in en vlak naast beeld, dichter bij de camera meer."""
    a = k + r.uniform(-fov / 2 - .18, fov / 2 + .18, n); d = rmin + (rmax - rmin) * r.random(n) ** macht; return cam[0] + d * np.cos(a), cam[1] + d * np.sin(a), d


def spoorbestand(pr, a):
    """Laatste zolen per wezen, voor --spoor zonder dier. De mammoet houdt de naam uit fase 6."""
    naam = getattr(a, "wezen", "") or getattr(pr, "WEZEN", "") or "auto"; return W.parents[1] / "cache/wereld" / ("zolen.npy" if naam == "mammoet" else f"zolen_{naam}.npy")


def stand(pr, a):
    """Alles wat de wereld over het dier moet weten: zolen, looprichting, vrije plekken. Staat in het wezenprofiel, niet hier."""
    naam = getattr(a, "wezen", "") or getattr(pr, "WEZEN", ""); return getattr(genesis.creature(naam), "STAND", {}) if naam and naam != "auto" else {}


def bouw(sc, pr, cam, doel, mm, a, lg):
    t0 = time.time(); r = np.random.default_rng(pr.TERREIN["zaad"]); voeten = []; pr.TERREIN["wind"] = pr.WIND; st = stand(pr, a); pr.TERREIN.update({k: st[k] for k in ("kern", "vlakte") if k in st}); wh = float(np.arctan2(pr.WIND[1], pr.WIND[0]))
    if a.dier != "geen" or a.voeten:
        bron = a.voeten or a.dier; dep = bpy.context.evaluated_depsgraph_get(); huid = next((o for o in D.objects if o.name == "huid"), None)
        if huid: v = np.empty(len(huid.data.vertices) * 3, np.float32); huid.data.vertices.foreach_get("co", v); M = np.array(huid.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; voeten = zolen(v, pr.STAP["rand"], zool=st.get("zool"), richting=st.get("richting", (-1, 0))); (W.parents[1] / "cache/wereld").mkdir(parents=True, exist_ok=True); np.save(spoorbestand(pr, a), np.array(voeten, dtype=object), allow_pickle=True)
    elif a.spoor: voeten = list(np.load(spoorbestand(pr, a), allow_pickle=True))
    alle = afdruk.spoor(voeten, pr.STAP["pas"], pr.STAP["eerder"]) + voeten
    k = doel - cam; hoek = float(np.arctan2(k.y, k.x)); fov = 2 * np.arctan(18 / mm); stenen = [dict(x=x, y=y, straal=s, zaad=z) for x, y, s, z in pr.ROTSEN] + [dict(x=x, y=y, straal=s, zaad=z) for x, y, s, z in getattr(pr, "VOORGROND", {}).get(a.camera, ())]; TT = terrein.Terrein(pr.TERREIN, alle, stenen); af = float(np.hypot(k.x, k.y))
    o, G, *_ = terrein.net(TT, (cam.x, cam.y), (k.x, k.y), fov, (max(.6, af - 6.5), af + 6.5), fijn=a.fijn, hoekpunten=int(min(3600, (fov + .24) * af / a.fijn))); o.data.materials.append(stoffen.sneeuw({**pr.SNEEUW, "windhoek": wh}, lg)); in_groep(sc, "TERREIN", [o]); print("TERREIN", len(o.data.vertices), "punten", f"{time.time() - t0:.0f}s", flush=True)
    # ijsvlak
    if pr.TERREIN.get("rivier"): x = np.linspace(-500, 500, 501); y = np.linspace(-60, 170, 160); X, Y = np.meshgrid(x, y); q, b = TT.rivier(X, Y); me = D.meshes.new("ijs"); i = np.arange(159 * 501).reshape(159, 501)[:, :-1]; ok = (q - b < 6)[:-1, :-1]; F = np.stack([i, i + 1, i + 502, i + 501], -1)[ok]; me.from_pydata(np.stack([X, Y, 0 * X + TT.ijs()], -1).reshape(-1, 3).tolist(), [], F.tolist()); me.attributes.new("oever", "FLOAT", "POINT").data.foreach_set("value", np.clip(1 + (q - b) / 6, 0, 1).astype(np.float32).ravel()); me.materials.append(stoffen.ijs({**pr.IJS, "windhoek": wh}, lg)); in_groep(sc, "RIVIER", [D.objects.new("ijs", me)])
    # stenen
    rs = stoffen.rots(pr.STEEN, lg); L = []
    for s in stenen: g = rotsen.rots("rots", s["zaad"], 7 if np.hypot(s["x"] - cam.x, s["y"] - cam.y) < 12 and a.fijn < .015 else 6, stof=rs); g.scale = (s["straal"],) * 3; g.rotation_euler[2] = s["zaad"] * 1.7; g.location = (s["x"], s["y"], float(TT.bodem(np.array([s["x"]]), np.array([s["y"]]))[0]) + s["straal"] * .10); L.append(g)
    in_groep(sc, "ROTSEN", L)
    # uitstrooien
    vrij = lambda x, y, m: np.all([np.hypot(x - v["midden"][0], y - v["midden"][1]) > v["straal"].max() + m for v in alle], 0) if alle else np.ones(len(x), bool)
    los = lambda x, y, m: np.all([np.hypot(x - s["x"], y - s["y"]) > s["straal"] * m for s in stenen], 0)
    ovaal = lambda x, y, o: np.hypot((x - o[0]) / o[1], y / o[2]) if o else np.full(len(x), 9.)
    geraakt = lambda x, y: np.any([np.hypot(x - X, y - Y) < S for X, Y, S in st.get("raakt", ())] or [np.zeros(len(x), bool)], 0)
    droog = lambda x, y, m: (lambda q, b: q - b > m)(*TT.rivier(x, y)); d = pr.DICHT; onder, boven = (.30, .20, .10), (.62, .46, .255); gs = stoffen.plant("dor_gras", onder, boven, lg); ts = stoffen.plant("twijg", (.050, .032, .024), (.115, .060, .040), lg, .6, 0.); G_ = begroeiing
    pol = [G_.pol(f"pol_{i}", 50 + i, gs, sprieten=n, hoog=h, straal=s, pluim=q) for i, (n, h, s, q) in enumerate(((130, .27, .06, .03), (90, .21, .045, .0), (170, .31, .08, .04), (60, .16, .035, .0), (110, .24, .07, .06)))]
    def zichtlijn(x, y):      # strook tussen camera en poten: daar zou gras vlak voor de lens de voeten verbergen
        d = np.hypot(x - cam.x, y - cam.y); h = (np.arctan2(y - cam.y, x - cam.x) - hoek + np.pi) % (2 * np.pi) - np.pi; return (d < af - 1.) & (np.abs(h) < np.arctan(st.get("zicht", 2.9) / af))
    def hoogte(x, y): q = TT.alles(x, y); return q["bodem"], q["z"]
    for naam, n, rb, macht in (("gras_dichtbij", d["gras"], (2.6, 45.), 1.2), ("gras_ver", d["gras"], (45., d["ver"]), 1.2)):
        x, y, af_ = verspreid(r, n, cam, hoek, fov, *rb, macht); kl = fbm(x, y, 5.5, 3, 71) + .55 * fbm(x, y, 1.1, 2, 72); kans = zacht(kl, .06, .48); g, z = hoogte(x, y); m = (r.random(n) < kans) & vrij(x, y, .10) & los(x, y, .85) & droog(x, y, .8) & (z - g < .24); m &= ~geraakt(x, y); u = zacht(ovaal(x, y, st.get("graas")), .5, 1.5); m &= r.random(n) < .35 + .65 * u; m &= (r.random(n) < .05) | ~zichtlijn(x, y)      # onder het dier is een deel al afgegraasd of plat
        x, y, g, z, kl = x[m], y[m], g[m], z[m], kl[m]
        for X, Y, S, k2 in getattr(pr, "VOORGRAS", {}).get(a.camera, ()) if naam == "gras_dichtbij" and not a.plek else ():
            e, f_ = r.normal(X, S * .5, k2), r.normal(Y, S * .5, k2); g2, z2 = hoogte(e, f_); q2 = los(e, f_, .9); x, y, g, z, kl = (np.append(o_, n_[q2]) for o_, n_ in ((x, e), (y, f_), (g, g2), (z, z2), (kl, 0 * e + .4)))
        k_ = len(x); s = r.normal(1.02, .24, k_).clip(.5, 1.7) * (.72 + .5 * zacht(kl, 0, .5)); in_groep(sc, "BEGROEIING", [G_.strooi(naam, np.stack([x, y, g * .65 + z * .35 - .015], 1), wh + r.normal(0, .55, k_), s, r.integers(0, 5, k_), pol if naam == "gras_dichtbij" else [G_.pol(f"pol_ver_{i}", 80 + i, gs, sprieten=34, hoog=.33, straal=.09, breed=.0042, delen=5, pluim=0) for i in range(3)], r.normal(0, .10, (k_, 2)))]); print("STROOI", naam, k_, flush=True)
    n = d["strooisel"]; x, y, _ = verspreid(r, n, cam, hoek, fov, .9, 26., 1.3); m = (fbm(x, y, 5.5, 3, 71) + .55 * fbm(x, y, 1.1, 2, 72) > .16) & vrij(x, y, -.05) & los(x, y, 1.) & droog(x, y, 1.); x, y = x[m], y[m]; in_groep(sc, "BEGROEIING", [G_.strooi("strooisel", np.stack([x, y, hoogte(x, y)[1]], 1), r.uniform(0, 6.28, len(x)), r.uniform(.6, 1.2, len(x)), r.integers(0, 3, len(x)), [G_.strooisel(f"sprieten_{i}", 90 + i, gs) for i in range(3)])])
    n = d["struik"] * 6; x, y, _ = verspreid(r, n, cam, hoek, fov, 3., 130., 1.15); kl = fbm(x, y, 13., 2, 77); q, b = TT.rivier(x, y); m = (r.random(n) < zacht(kl + .35 * np.exp(-((q - b - 5) / 6) ** 2), .10, .5) * .6) & vrij(x, y, .30) & los(x, y, 1.1) & (q - b > 1.2) & (ovaal(x, y, st.get("struikvrij")) > 1); x, y = x[m], y[m]; g, z = hoogte(x, y); in_groep(sc, "BEGROEIING", [G_.strooi("struiken", np.stack([x, y, g - .02], 1), wh + r.normal(0, .8, len(x)), r.normal(1., .25, len(x)).clip(.5, 1.7), r.integers(0, 4, len(x)), [G_.struik(f"struik_{i}", 60 + i, ts) for i in range(4)])]); print("STROOI struiken", len(x))
    n = d["kei"]; x, y, _ = verspreid(r, n, cam, hoek, fov, 1.2, 90., 1.3); kl = fbm(x, y, 9., 3, 78); bij = np.max([np.exp(-((np.hypot(x - s["x"], y - s["y"]) / s["straal"] - 1.5) / .9) ** 2) for s in stenen], 0) if stenen else 0.; m = (r.random(n) < zacht(kl, .12, .5) * .55 + .8 * bij) & vrij(x, y, .12) & los(x, y, 1.05) & droog(x, y, -1.); x, y = x[m], y[m]; s = np.exp(r.normal(-2.9, .55, len(x))).clip(.015, .28); g, z = hoogte(x, y); in_groep(sc, "ROTSEN", [G_.strooi("keien", np.stack([x, y, g + s * .15], 1), r.uniform(0, 6.28, len(x)), s, r.integers(0, 5, len(x)), [rotsen.rots(f"kei_{i}", 100 + i, 4, 11, .62, .05, rs) for i in range(5)])]); print("STROOI keien", len(x))
    if hasattr(pr, "GEBERGTE") and a.bergen != "oud":
        in_groep(sc, "BERGEN", [gebergte.keten(b, f"bergketen_{i}", stoffen.bergwand({**pr.BERGSTEEN, "grens": b["grens"], "maat": b["maat"]}, D.node_groups.get(f"GEN_Lucht_keten{i}", lg), f"bergwand_{i}")) for i, b in enumerate(pr.GEBERGTE)]); print("WERELD", f"{time.time() - t0:.0f}s", beeld.geheugen(), "MB", flush=True); return TT
    bs = stoffen.rots(getattr(pr, "BERGSTEEN_OUD", pr.BERGSTEEN), lg, True); in_groep(sc, "BERGEN", [bergen.keten(b, f"bergketen_{i}", bs) for i, b in enumerate(pr.BERGEN)]); print("WERELD", f"{time.time() - t0:.0f}s", beeld.geheugen(), "MB", flush=True); return TT


def extra(sc, pr, cam, doel, mm, a, lg, TT):
    """Fase 6B: voorgronddetail en weer. Een profiel zonder deze onderdelen blijft zoals het was."""
    k = doel - cam; hoek = float(np.arctan2(k.y, k.x)); fov = 2 * np.arctan(18 / mm); wh = float(np.arctan2(pr.WIND[1], pr.WIND[0])); zonder = set(a.zonder.split(","))
    if hasattr(pr, "DETAIL") and a.detail != "oud":
        sn = D.materials["sneeuw_en_bodem"].copy(); sn.name = "sneeuwbrok"; [setattr(n.inputs[0], "default_value", 1.) or [sn.node_tree.links.remove(l) for l in list(n.inputs[0].links)] for n in sn.node_tree.nodes if n.type == "MIX_SHADER" and any(l.from_node.type == "BSDF_PRINCIPLED" for l in n.inputs[1].links) and any(l.from_node.type == "MIX_SHADER" for l in n.inputs[2].links)]
        g, b = detail.strooi(TT, {**pr.DETAIL, "onderwerp": float(np.hypot(k.x, k.y))}, cam, hoek, fov, wh, stoffen.rots({**pr.STEEN, "steen": pr.DETAIL["steen"]}, lg), sn, stoffen.plant("dor_kruid", (.13, .080, .045), (.34, .225, .13), lg, .45, .12)); in_groep(sc, "GRUIS", g); in_groep(sc, "KRUIDEN", b)
    for naam, maak in (("ADEM", lambda p: weer.adem(p, pr.WIND)), ("STUIFSNEEUW", lambda p: weer.stuif(p, pr.WIND, TT)), ("KRISTALLEN", lambda p: weer.kristallen(p, cam, doel, fov, TT, pr.WIND))):
        if naam in getattr(pr, "WEER", {}) and naam not in zonder: in_groep(sc, naam, maak(pr.WEER[naam]))
    for q in zonder & {c.name for c in D.collections}: D.collections[q].hide_render = True


def verlicht(sc, pr, naam):
    """Zon, hemel en de kleur van de nevel horen bij elkaar; wisselen kan zonder de wereld opnieuw te bouwen."""
    for o in [o for o in D.objects if o.type == "LIGHT"]: D.objects.remove(o)
    p = dict(pr.LICHT[naam]); p["nevel"] = {**pr.NEVEL, **{k: p[k] for k in ("koel", "warm", "warmte", "gloed", "sterk")}}; licht.hemel(sc, p); return {**p["nevel"], "zon": licht.richting(p["hoek"], p["hoogte"]), "ooghoogte": sc.camera.location.z}


def stuiter(sc, pr, naam):
    """Hoe vaak licht mag weerkaatsen. Zonder eigen waarde gelden die van fase 6A."""
    q = pr.LICHT[naam].get("stuiter", dict(max=8, diffuus=3, klem=2.5)); C = sc.cycles; C.max_bounces = q["max"]; C.diffuse_bounces = q["diffuus"]; C.glossy_bounces = max(3, q["diffuus"]); C.transmission_bounces = max(6, q["max"]); C.sample_clamp_indirect = q["klem"]; C.volume_bounces = q.get("volume", 0)


def luchten(pr, lp):
    """De algemene lucht, plus een eigen zicht per bergketen. Zo houdt elke keten zijn eigen contrast."""
    uit = [stoffen.lucht({**lp, "sterk": lp["sterk"] * pr.NEVEL.get("helder", 1.)})]
    for i, b in enumerate(getattr(pr, "GEBERGTE", ())): g = stoffen.lucht({**lp, "zicht": b["zicht"], "sterk": lp["sterk"] * b.get("waas", 1.), **b.get("dalnevel", {})}); g.name = f"GEN_Lucht_keten{i}"; uit.append(g)
    return uit


def main():
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--profiel", default="mammoetsteppe"); p.add_argument("--camera", default="C"); p.add_argument("--licht", default="gouden"); p.add_argument("--dier", default="models/local/mammoet-bak-licht.blend"); p.add_argument("--bergen", default="", help="oud = bergen van fase 6A"); p.add_argument("--kijkdier", default="", help="lichte versie voor het werkvenster; --dier is dan alleen voor de render"); p.add_argument("--voeten", default=""); p.add_argument("--wezen", default="", help="wezenprofiel uit tools/genesis/profielen/creatures; standaard dat van het wereldprofiel; auto = zolen vanzelf zoeken"); p.add_argument("--spoor", action="store_true"); p.add_argument("--fijn", type=float, default=.02); p.add_argument("--breed", type=int, default=960); p.add_argument("--hv", type=float, default=.5625); p.add_argument("--samples", type=int, default=48); p.add_argument("--grens", type=float, default=.03); p.add_argument("--ruw", type=float, default=0.); p.add_argument("--regio", default=""); p.add_argument("--plek", default=""); p.add_argument("--reeks", default=""); p.add_argument("--zonder", default="", help="verzamelingen die niet meedoen, bijvoorbeeld ADEM,STUIFSNEEUW"); p.add_argument("--detail", default="", help="oud = voorgrond van fase 6A")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve(); uit.parent.mkdir(parents=True, exist_ok=True); pr = importlib.import_module("profielen." + a.profiel); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = sc.render; R.engine = "CYCLES"; app = apparaat.kies(sc); cam, doel, mm, f = kijk(pr.CAMERA[a.camera], a.plek); c = camera(sc, cam, doel, mm, f)
    if a.dier != "geen": g = dier(sc, a.dier)
    if a.kijkdier: dier(sc, a.kijkdier, "DIER_WERKVENSTER").hide_render = True; g.hide_viewport = True
    bpy.context.view_layer.update(); pr.TERREIN = {k: v for k, v in pr.TERREIN.items() if a.detail != "oud" or k not in ("kaal", "korst")}; lp = verlicht(sc, pr, a.licht); lgs = luchten(pr, lp); lg = lgs[0]; TT = bouw(sc, pr, cam, doel, mm, a, lg); extra(sc, pr, cam, doel, mm, a, lg, TT); h = float(TT.alles(np.array([cam.x]), np.array([cam.y]))["z"][0]); print("CAMERA boven sneeuw", round(cam.z - h, 2)); beeld.eindinstelling(sc, a.samples, a.grens, a.ruw, 3.); C = sc.cycles; C.sample_clamp_indirect = 2.5; C.transparent_max_bounces = 12; C.use_light_tree = True; C.debug_use_spatial_splits = False; R.resolution_x = a.breed; R.resolution_y = int(a.breed * a.hv) // 2 * 2; R.use_persistent_data = False
    if a.regio: R.use_border = True; R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = map(float, a.regio.split(","))
    stuiter(sc, pr, a.licht)
    if uit.suffix == ".blend": R.filepath = getattr(pr, "UITVOER", "//../../renders/fase6a/") + uit.stem + "_"; R.image_settings.file_format = "PNG"; R.use_lock_interface = True; bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True, relative_remap=True); print("BEWAARD", uit.name); return
    werk = [(uit, a.licht)] + [(Path(q.split(":licht=")[0]).resolve(), q.split(":licht=")[1]) for q in filter(None, a.reeks.split(";"))]; js = uit.parent / "meting.json"
    for doelpad, l in werk:
        if l != a.licht: nieuw = luchten(pr, verlicht(sc, pr, l)); [o_.user_remap(n_) for o_, n_ in zip(lgs, nieuw)]; lgs = nieuw; a.licht = l; stuiter(sc, pr, l)
        R.filepath = str(doelpad); M = meet(lambda: bpy.ops.render.render(write_still=True)); J = json.loads(js.read_text()) if js.exists() else {}; J[doelpad.stem] = {**M, "breed": a.breed, "samples": a.samples, "dier": Path(a.dier).stem, "licht": l, "camera": a.plek or a.camera, "net_m": a.fijn, "apparaat": app["apparaat"]}; js.write_text(json.dumps(J, indent=1)); print("BEELD", doelpad.name, M, flush=True)


if __name__ == "__main__": main()
