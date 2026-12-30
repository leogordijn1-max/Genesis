"""Stuurlaag boven het vervormingsskelet. De vervormingsbotten kopiëren alleen; alles met een regel erin heet st_ (voor de animator) of hlp_ (verborgen hulp) en gaat niet mee naar Unreal.

romp      st_zwaartepunt > st_bekken en st_borst; de wervels ertussen volgen beide naar verhouding, zodat de rug nooit knikt
poot      st_voet (staat vast op de grond) met afrol om hiel, bal en teen; st_hand kantelt de voet om de pols; IK met st_pool; FK als tweede weg; eigenschap fk mengt
blad      draait mee met de voet (auto) en blijft zelf te sturen
slurf     drie niveaus: st_slurf (krul, zwaai, draai, rek over de hele lengte), st_slurf_fk_1..n per stuk, st_slurf_ik_1..n als kromme; eigenschap ik mengt
blik      st_blik draait beide ogen samen, st_blik_L/R apart; oogleden lopen mee; eigenschap knipper sluit ze
"""
import bpy, numpy as np
from mathutils import Vector, Matrix

KLEUR = {"romp": "THEME09", "links": "THEME04", "rechts": "THEME01", "slurf": "THEME03", "gezicht": "THEME06", "fk": "THEME10"}
CONST = dict(owner_space="LOCAL", target_space="LOCAL")


class Rig:
    def __init__(s, rig): s.o, s.a, s.uit = rig, rig.data, []
    # ---- botten (in bewerkstand)
    def modus(s, m): bpy.context.view_layer.objects.active = s.o; bpy.ops.object.mode_set(mode=m)
    def bot(s, naam, kop, staart, ouder=None, z=(0, 0, 1)): e = s.a.edit_bones.new(naam); e.head, e.tail = kop, staart; e.align_roll(Vector(z)); e.use_deform = False; e.parent = s.a.edit_bones[ouder] if ouder else None; return e
    def kopie(s, naam, van, ouder=None, lang=1.): v = s.a.edit_bones[van]; e = s.a.edit_bones.new(naam); e.head, e.tail, e.roll = v.head, v.head + (v.tail - v.head) * lang, v.roll; e.use_deform = False; e.parent = s.a.edit_bones[ouder] if ouder else None; return e
    # ---- regels (in poseerstand)
    def p(s, n): return s.o.pose.bones[n]
    def regel(s, bot, soort, doel=None, naam=None, **w):
        c = s.p(bot).constraints.new(soort); c.name = naam or c.name
        if doel: c.target = s.o; c.subtarget = doel
        for k, v in w.items(): setattr(c, k, v)
        return c
    def eig(s, bot, naam, v=0., lo=0., hi=1., uitleg=""): b = s.p(bot); b[naam] = float(v); b.id_properties_ui(naam).update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=uitleg)
    def drijf(s, doel, pad, formule, index=-1, **var):
        """var: naam=(bot, eigenschap) of naam=(bot, 'LOC_X') voor een plaats of draaiing ten opzichte van rust."""
        f = doel.driver_add(pad, index) if index >= 0 else doel.driver_add(pad); d = f.driver; d.type = "SCRIPTED"; d.expression = formule
        for n, (b, e) in var.items():
            v = d.variables.new(); v.name = n; t = v.targets[0]
            if e.startswith(("LOC_", "ROT_", "SCALE_")): v.type = "TRANSFORMS"; t.id = s.o; t.bone_target = b; t.transform_type = e; t.transform_space = "LOCAL_SPACE"; t.rotation_mode = "XYZ"
            else: t.id = s.o; t.data_path = f'pose.bones["{b}"]["{e}"]'
        return f
    def meng(s, bot, ik, fk, houder, eig, omgekeerd=False):
        s.regel(bot, "COPY_TRANSFORMS", ik, "ik"); c = s.regel(bot, "COPY_TRANSFORMS", fk, "fk"); s.drijf(c, "influence", f"1-{'v'}" if omgekeerd else "v", v=(houder, eig))


def vormen():
    """Besturingsvormen, met de maat in meters."""
    c = bpy.data.collections.get("vormen") or bpy.data.collections.new("vormen"); V = {}
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    def maak(n, P, E): d = bpy.data.meshes.new("vorm_" + n); d.from_pydata(P, E, []); o = bpy.data.objects.new("vorm_" + n, d); c.objects.link(o); V[n] = o
    h = np.linspace(0, 2 * np.pi, 33)[:-1]; ring = lambda f: ([f(a) for a in h], [(i, (i + 1) % 32) for i in range(32)])
    maak("ring", *ring(lambda a: (np.cos(a), 0, np.sin(a)))); maak("plat", *ring(lambda a: (np.cos(a), np.sin(a), 0)))
    P = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; maak("blok", P, [(i, j) for i in range(8) for j in range(i) if sum(a != b for a, b in zip(P[i], P[j])) == 1])
    b, l = zip(*[ring(f) for f in (lambda a: (np.cos(a), np.sin(a), 0), lambda a: (np.cos(a), 0, np.sin(a)), lambda a: (0, np.cos(a), np.sin(a)))]); maak("bol", sum((list(q) for q in b), []), [(x + 32 * i, y + 32 * i) for i, q in enumerate(l) for x, y in q])
    maak("zool", [(-.55, -.8, 0), (.55, -.8, 0), (.7, .3, 0), (.45, 1, 0), (-.45, 1, 0), (-.7, .3, 0)], [(i, (i + 1) % 6) for i in range(6)]); maak("ruit", [(1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, 1, 0), (0, -1, 0)], [(0, 1), (1, 2), (2, 3), (3, 0), (4, 0), (4, 1), (4, 2), (4, 3), (5, 0), (5, 1), (5, 2), (5, 3)]); c.hide_render = True
    bpy.context.view_layer.layer_collection.children[c.name].hide_viewport = True; return V


def keten_fk(r, segs, stuks, st, ouder, dik):
    """Botten: verborgen keten per segment, met om de zoveel segmenten een stuurbot dat zijn draaiing over zijn stuk verdeelt."""
    n = len(segs); per = n / stuks; H = [f"hlp_fk_{b}" for b in segs]; S = []
    for i, b in enumerate(segs):
        o = H[i - 1] if i else ouder; j = int(i / per)
        if j == len(S): S.append(f"{st}_fk_{j + 1}"); r.kopie(S[-1], b, o)
        r.kopie(H[i], b, o)
    return H, S, [int(i / per) for i in range(n)]


def keten_fk_regels(r, H, S, bij, hoofd, dik, lim=None):
    n = len(H); tel = np.bincount(bij)
    for i, h in enumerate(H):
        b = r.p(h); b.rotation_mode = "XYZ"; q = f"/{n}"
        r.drijf(b, "rotation_euler", f"radians(k*{1.6 - 1.2 * i / max(n - 1, 1):.3f}+kp*{2. * i / max(n - 1, 1) * (i / max(n - 1, 1)):.3f}){q}", 0, k=(hoofd, "krul"), kp=(hoofd, "krul_punt")); r.drijf(b, "rotation_euler", f"radians(z){q}", 2, z=(hoofd, "zwaai")); r.drijf(b, "rotation_euler", f"radians(z){q}", 1, z=(hoofd, "draai"))
        r.drijf(b, "scale", "1+r", 1, r=(hoofd, "rek"))
        for as_ in (0, 2): r.drijf(b, "scale", "(1+r)**-.5", as_, r=(hoofd, "rek"))
        r.regel(h, "COPY_ROTATION", S[bij[i]], mix_mode="BEFORE", influence=1 / tel[bij[i]], **CONST)
    for n_, lo, hi, u in (("krul", -400, 400, "graden over de hele lengte, sterkst bij de wortel; min = naar de mond, plus = naar voren en omhoog"), ("krul_punt", -400, 400, "graden, vooral aan de punt"), ("zwaai", -200, 200, "graden zijwaarts"), ("draai", -60, 60, "graden om de lengteas"), ("rek", -.12, .18, "deel van de lengte; het volume blijft gelijk")): r.eig(hoofd, n_, 0, lo, hi, u)


def basis(n, k, order=4):
    """Clamped uniforme B-spline: waarden op n plekken voor k stuurpunten."""
    g = order - 1; K = np.r_[[0.] * g, np.linspace(0, 1, k - g + 1), [1.] * g]; t = np.linspace(0, 1, n); B = np.stack([(t >= K[i]) & ((t < K[i + 1]) | ((t == 1) & (K[i + 1] == 1) & (K[i] < 1))) for i in range(len(K) - 1)], 1).astype(float)
    for d in range(1, order): B = np.stack([(np.where(K[i + d] > K[i], (t - K[i]) / max(K[i + d] - K[i], 1e-9), 0) * B[:, i] + np.where(K[i + d + 1] > K[i + 1], (K[i + d + 1] - t) / max(K[i + d + 1] - K[i + 1], 1e-9), 0) * B[:, i + 1]) for i in range(B.shape[1] - 1)], 1)
    return B


def slurf_ik(r, segs, st, ouder, stuks=6):
    """Kromme met stuurpunten en Spline IK. De verborgen keten wordt in rust precies op de kromme gelegd; de vervormingsbotten hangen er met hun eigen ruststand aan. Rust is dus exact rust."""
    a = r.a; r.modus("OBJECT"); X = np.array([a.bones[b].head_local for b in segs] + [a.bones[segs[-1]].tail_local]); B = basis(len(X), stuks + 1); C = np.linalg.lstsq(B, X, rcond=None)[0]; C[0], C[-1] = X[0], X[-1]
    cu = bpy.data.curves.new("slurfkromme", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("NURBS"); sp.points.add(stuks); sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 12
    for p, c in zip(sp.points, C): p.co = (*c, 1)
    o = bpy.data.objects.new("slurfkromme", cu); bpy.context.scene.collection.objects.link(o); o.hide_render = True; r.modus("EDIT"); I = [f"hlp_ik_{b}" for b in segs]; U = [f"hlp_ikr_{b}" for b in segs]; S = [f"{st}_ik_{i}" for i in range(1, stuks + 1)]
    for i, b in enumerate(segs): r.kopie(I[i], b, I[i - 1] if i else ouder); r.kopie(U[i], b, I[i])
    for i, n in enumerate(S): c = Vector(C[i + 1]); r.bot(n, c, c + Vector((-.12, 0, 0)), ouder)
    r.modus("OBJECT")
    for i, n in enumerate([None] + S):
        h = o.modifiers.new(f"haak{i}", "HOOK"); h.object = r.o; h.subtarget = n or ouder; h.vertex_indices_set([i]); h.matrix_inverse = (r.o.matrix_world @ a.bones[h.subtarget].matrix_local).inverted()
    c = r.regel(I[-1], "SPLINE_IK"); c.target = o; c.chain_count = len(I); c.use_curve_radius = False; c.y_scale_mode = "FIT_CURVE"; c.xz_scale_mode = "VOLUME_PRESERVE"
    for _ in range(2):          # rust gelijkmaken aan de oplossing
        bpy.context.view_layer.update(); M = [r.p(b).matrix.copy() for b in I]; T = [r.p(b).tail.copy() for b in I]; r.modus("EDIT")
        for b, m, t in zip(I, M, T): e = a.edit_bones[b]; e.head, e.tail = m.translation, t; e.align_roll(m.to_3x3().col[2])
        r.modus("OBJECT")
    bpy.context.view_layer.update()
    for b in U: r.p(b).rotation_mode = "QUATERNION"; r.p(b).matrix = a.bones[b].matrix_local          # vaste rest van de benadering eruit
    bpy.context.view_layer.update(); fout = max((r.p(b).matrix.translation - r.p(b).bone.matrix_local.translation).length for b in U); print("SLURF-IK rustfout mm", round(fout * 1e3, 3)); return U, S


def bouw(rig, P, slurf, staart):
    r = Rig(rig); a = rig.data; poten = [(w, k, q) for w, q in P.POTEN.items() for k in "LR"]; zij = lambda k: 1 if k == "R" else -1; r.modus("EDIT"); E = a.edit_bones
    # ---------------------------------------------------------------- botten
    r.bot("st_wortel", (0, 0, 0), (-.6, 0, 0)); z = Vector(P.ZWAARTEPUNT); r.bot("st_zwaartepunt", z, z + Vector((-.4, 0, 0)), "st_wortel"); r.bot("st_bekken", E["bekken"].head - Vector((.12, 0, 0)), E["bekken"].tail, "st_zwaartepunt"); r.bot("st_borst", E["borst_1"].tail, E["borst_3"].tail, "st_zwaartepunt")
    wervels = {"bekken": 0., "lende_1": .12, "lende_2": .34, "borst_1": .60, "borst_2": .86, "borst_3": 1.}
    for b in wervels: r.kopie("hlp_" + b, b)
    r.kopie("st_nek", "nek_1", "hlp_borst_3"); r.kopie("hlp_nek_1", "nek_1", "hlp_borst_3"); r.kopie("hlp_nek_2", "nek_2", "hlp_nek_1"); r.kopie("st_kop", "kop", "hlp_nek_2"); r.kopie("st_kaak", "kaak", "st_kop"); r.kopie("st_buik", "buik", "hlp_lende_2")
    for w, k, q in poten:
        s = f"{w}_{k}"; b, o, v, t = (f"{q[n]}_{k}" for n in ("boven", "onder", "voet", "tenen")); y = q["y"] * zij(k); pols = E[v].head.copy(); basis_ = "hlp_bekken"
        if q["blad"]: r.kopie(f"hlp_blad_{k}", f"{q['blad']}_{k}", "hlp_borst_3"); r.kopie(f"st_blad_{k}", f"{q['blad']}_{k}", f"hlp_blad_{k}"); basis_ = f"st_blad_{k}"
        r.bot(f"st_voet_{s}", (pols.x, y, 0), (q["teen_x"], y, 0), "st_wortel"); r.bot(f"hlp_hiel_{s}", (q["hiel_x"], y, 0), (q["hiel_x"] - .1, y, 0), f"st_voet_{s}"); r.bot(f"hlp_teen_{s}", (q["teen_x"], y, 0), (q["teen_x"] - .1, y, 0), f"hlp_hiel_{s}"); h = E[t].head.copy(); r.bot(f"hlp_bal_{s}", h, h + Vector((-.1, 0, 0)), f"hlp_teen_{s}"); r.kopie(f"st_hand_{s}", v, f"hlp_bal_{s}"); r.kopie(f"hlp_tenen_{s}", t, f"st_hand_{s}"); r.kopie(f"st_tenen_{s}", t, f"hlp_tenen_{s}")
        r.kopie(f"hlp_ik_{b}", b, basis_); r.kopie(f"hlp_ik_{o}", o, f"hlp_ik_{b}"); pl = Vector(q["pool"]); pl.y *= zij(k); pl = Vector((E[o].head.x + (pl.x), E[o].head.y, E[o].head.z)); r.bot(f"st_pool_{s}", pl, pl + Vector((0, 0, .15)), "st_wortel")
        vorig = basis_
        for n in (b, o, v, t): r.kopie(f"st_fk_{n}", n, vorig); vorig = f"st_fk_{n}"
    for k in "LR":
        r.kopie(f"st_oor_{k}", f"oor_1_{k}", "st_kop", 2.); [r.kopie(f"st_oor_{n}_{k}", f"oor_{n}_{k}", f"st_oor_{k}") for n in ("boven", "onder")]
    m = (E["oog_L"].head + E["oog_R"].head) / 2; r.bot("st_blik", m, m + Vector((-.5, 0, 0)), "st_kop")
    for k in "LR": e = E[f"oog_{k}"]; d = (e.tail - e.head).normalized(); r.bot(f"st_blik_{k}", e.head + d * 1.2, e.head + d * 1.35, "st_blik")
    p = E[slurf[0]].head; r.bot("st_slurf", p + Vector((-.35, 0, .1)), p + Vector((-.6, 0, .1)), "st_kop"); HS, SS, bs = keten_fk(r, slurf, P.SLURF["sturen"], "st_slurf", "st_kop", .3); r.kopie("st_vinger", "vinger_1", None); r.kopie("st_vinger_2", "vinger_2", "st_vinger"); r.kopie("st_duim", "duim_1", None); r.kopie("hlp_punt", slurf[-1])
    for n in ("st_vinger", "st_duim"): E[n].parent = E["hlp_punt"]
    p = E[staart[0]].head; r.bot("st_staart", p + Vector((.35, 0, .1)), p + Vector((.6, 0, .1)), "hlp_bekken"); HT, ST, bt = keten_fk(r, staart, 3, "st_staart", "hlp_bekken", .15); US, IS = slurf_ik(r, slurf, "st_slurf", "st_kop", P.SLURF["sturen"])
    # ---------------------------------------------------------------- regels
    bpy.context.view_layer.update(); r.modus("POSE"); bw = lambda n: tuple(np.radians(g) for g in P.BEREIK[n])
    def grens(bot, n):
        (x0, x1), (y0, y1), (z0, z1) = (tuple(np.radians(q)) for q in P.BEREIK[n]); r.regel(bot, "LIMIT_ROTATION", naam="bereik", use_limit_x=True, min_x=x0, max_x=x1, use_limit_y=True, min_y=y0, max_y=y1, use_limit_z=True, min_z=z0 if bot[-1] != "L" else -z1, max_z=z1 if bot[-1] != "L" else -z0, owner_space="LOCAL", use_transform_limit=True)
    for b in rig.pose.bones:
        if not b.name.startswith("hlp_ikr_"): b.rotation_mode = "XYZ" if b.name.startswith(("st_", "hlp_")) else "QUATERNION"
    r.regel("wortel", "COPY_TRANSFORMS", "st_wortel")
    for b, w in wervels.items():
        c = r.regel("hlp_" + b, "ARMATURE"); c.use_deform_preserve_volume = True
        for d, g in (("st_bekken", 1 - w), ("st_borst", w)): t = c.targets.new(); t.target, t.subtarget, t.weight = rig, d, g
        r.regel(b, "COPY_TRANSFORMS", "hlp_" + b)
    for i, (b, f) in enumerate((("nek_1", .5), ("nek_2", .5))): r.regel("hlp_" + b, "COPY_ROTATION", "st_nek", influence=f, **CONST); r.regel(b, "COPY_TRANSFORMS", "hlp_" + b)
    grens("st_nek", "nek"); grens("st_kop", "kop"); grens("st_kaak", "kaak")
    for b in ("kop", "kaak", "buik"): r.regel(b, "COPY_TRANSFORMS", "st_" + b)
    for w, k, q in poten:
        s = f"{w}_{k}"; b, o, v, t = (f"{q[n]}_{k}" for n in ("boven", "onder", "voet", "tenen")); vt = f"st_voet_{s}"
        for n, d, lo, hi, u in (("fk", 0, 0, 1, "0 = voet staat vast (IK), 1 = draaien per gewricht (FK)"), ("rol", 0, -30, 80, "graden: min = op de hiel, plus = hiel los en over de tenen"), ("ontlast", 0, 0, 1, "1 = voet hangt vrij: het voetkussen bolt en wordt smaller")): r.eig(vt, n, d, lo, hi, u)
        # voet wijst naar -x, dus lokaal x = +y in de wereld; plus tilt de neus omhoog
        r.drijf(r.p(f"hlp_hiel_{s}"), "rotation_euler", "radians(max(-r,0))", 0, r=(vt, "rol")); r.drijf(r.p(f"hlp_bal_{s}"), "rotation_euler", "-radians(min(max(r,0),25))", 0, r=(vt, "rol")); r.drijf(r.p(f"hlp_teen_{s}"), "rotation_euler", "-radians(max(r-25,0))", 0, r=(vt, "rol")); r.drijf(r.p(f"hlp_tenen_{s}"), "rotation_euler", "radians(min(max(r,0),25))", 0, r=(vt, "rol"))
        c = r.regel(f"hlp_ik_{o}", "IK", f"st_hand_{s}"); c.chain_count = 2; c.use_stretch = False; c.iterations = 200; c.pole_target = rig; c.pole_subtarget = f"st_pool_{s}"; beste = (9, 0)
        def fout(h): c.pole_angle = h; bpy.context.view_layer.update(); return sum((r.p(f"hlp_ik_{n}").matrix.to_quaternion().rotation_difference(a.bones[n].matrix_local.to_quaternion()).angle) for n in (b, o))
        H = np.radians(np.arange(-180, 180, 30)); f = [fout(h) for h in H]; h, stap = H[int(np.argmin(f))], np.radians(15)
        while stap > 1e-6:
            h = min((h - stap, h, h + stap), key=fout); stap *= .5
        print("IK", s, "poolhoek", round(float(np.degrees(h)), 2), "rustfout graden", round(float(np.degrees(fout(h))), 4)); (x0, x1), *_ = P.BEREIK[q["onder"]]; i = r.p(f"hlp_ik_{o}"); i.lock_ik_y = i.lock_ik_z = True; i.use_ik_limit_x = True; i.ik_min_x, i.ik_max_x = np.radians((x0, x1)); fout(h)
        r.meng(b, f"hlp_ik_{b}", f"st_fk_{b}", vt, "fk"); r.meng(o, f"hlp_ik_{o}", f"st_fk_{o}", vt, "fk"); r.meng(v, f"st_hand_{s}", f"st_fk_{v}", vt, "fk"); r.meng(t, f"st_tenen_{s}", f"st_fk_{t}", vt, "fk")
        for n, m_ in ((b, q["boven"]), (o, q["onder"]), (v, q["voet"]), (t, q["tenen"])): grens(f"st_fk_{n}", m_)
        ku = r.p(f"{q['kussen']}_{k}"); r.drijf(ku, "scale", "1+.10*o", 1, o=(vt, "ontlast")); [r.drijf(ku, "scale", "1-.035*o", i_, o=(vt, "ontlast")) for i_ in (0, 2)]
        if q["blad"]:
            st = f"st_blad_{k}"; r.eig(st, "auto", 1., 0, 2, "hoeveel het schouderblad vanzelf met de voet meedraait"); r.drijf(r.p(f"hlp_blad_{k}"), "rotation_euler", "a*max(min(y*.22+max(z,0)*.10,.20),-.22)", 0, a=(st, "auto"), y=(vt, "LOC_Y"), z=(vt, "LOC_Z")); grens(st, q["blad"]); r.regel(f"{q['blad']}_{k}", "COPY_TRANSFORMS", st)
    for h, (bo, on) in P.HALF.items():
        for k in "LR": r.regel(f"{h}_{k}", "COPY_ROTATION", f"{on}_{k}", influence=.5, **CONST)
    for k in "LR":
        r.regel(f"oor_1_{k}", "COPY_TRANSFORMS", f"st_oor_{k}"); [r.regel(f"oor_{n}_{k}", "COPY_TRANSFORMS", f"st_oor_{n}_{k}") for n in ("boven", "onder")]
        r.regel(f"oog_{k}", "DAMPED_TRACK", f"st_blik_{k}", track_axis="TRACK_Y"); r.eig(f"st_blik_{k}", "knipper", 0, 0, 1, "0 = open, 1 = dicht")
        for n, f in (("boven", .40), ("onder", .25)): r.regel(f"lid_{n}_{k}", "COPY_ROTATION", f"oog_{k}", influence=f, use_z=False, **CONST)
    r.eig("st_blik", "knipper", 0, 0, 1, "beide ogen tegelijk")
    keten_fk_regels(r, HS, SS, bs, "st_slurf", .3); keten_fk_regels(r, HT, ST, bt, "st_staart", .15); r.eig("st_slurf", "ik", 0, 0, 1, "0 = krul en draaien per stuk, 1 = kromme met stuurpunten")
    for b, i, f in zip(slurf, US, HS): r.meng(b, i, f, "st_slurf", "ik", omgekeerd=True)
    for b, f in zip(staart, HT): r.regel(b, "COPY_TRANSFORMS", f)
    r.regel("hlp_punt", "COPY_TRANSFORMS", slurf[-1])
    for b, st in (("vinger_1", "st_vinger"), ("vinger_2", "st_vinger_2"), ("duim_1", "st_duim")): r.regel(b, "COPY_TRANSFORMS", st)
    opmaak(r); r.modus("OBJECT"); return r


def opmaak(r):
    V = vormen(); a = r.a
    for c in list(a.collections): a.collections.remove(c)
    C = {n: a.collections.new(n) for n in ("Romp", "Poten IK", "Poten FK", "Slurf", "Slurf per stuk", "Slurf kromme", "Gezicht en oren", "Staart", "Vervorming", "Hulp")}
    def zet(b, col, vorm, maat, kleur, omlaag=0.):
        C[col].assign(b.bone); b.custom_shape = V[vorm]; b.use_custom_shape_bone_size = False; b.custom_shape_scale_xyz = maat if hasattr(maat, "__len__") else (maat,) * 3; b.color.palette = b.bone.color.palette = KLEUR[kleur]; b.custom_shape_translation.y = omlaag
    for b in r.o.pose.bones:
        n = b.name; kant = "links" if n.endswith("_L") else "rechts"
        if n.startswith("hlp_"): C["Hulp"].assign(b.bone); continue
        if not n.startswith("st_"): C["Vervorming"].assign(b.bone); continue
        if n == "st_wortel": zet(b, "Romp", "plat", 2.1, "romp")
        elif n == "st_zwaartepunt": zet(b, "Romp", "blok", (1.0, .5, .12), "romp")
        elif n in ("st_bekken", "st_borst"): zet(b, "Romp", "ring", 1.02, "romp")
        elif n == "st_buik": zet(b, "Romp", "bol", .16, "romp", .7)
        elif n in ("st_nek", "st_kop"): zet(b, "Romp", "ring", .62 if n == "st_nek" else .58, "romp")
        elif "_fk_" in n and not n.startswith(("st_slurf", "st_staart")): zet(b, "Poten FK", "ring", .30 if "arm" in n or "been" in n else .33, "fk", b.bone.length * .4)
        elif n.startswith("st_voet"): zet(b, "Poten IK", "zool", (.36, .42, .4), kant)
        elif n.startswith("st_hand"): zet(b, "Poten IK", "ring", .34, kant)
        elif n.startswith("st_tenen"): zet(b, "Poten IK", "blok", (.30, .05, .05), kant, .28)
        elif n.startswith("st_pool"): zet(b, "Poten IK", "ruit", .07, kant)
        elif n.startswith("st_blad"): zet(b, "Poten IK", "blok", (.10, .40, .16), kant, .42)
        elif n.startswith("st_slurf_fk"): zet(b, "Slurf per stuk", "ring", .30 - .025 * int(n[-1]), "slurf")
        elif n.startswith("st_slurf_ik"): zet(b, "Slurf kromme", "blok", .06, "slurf")
        elif n in ("st_slurf", "st_vinger", "st_vinger_2", "st_duim"): zet(b, "Slurf", "bol" if n == "st_slurf" else "ring", .11 if n == "st_slurf" else .05, "slurf")
        elif n.startswith("st_staart"): zet(b, "Staart", "bol" if n == "st_staart" else "ring", .10 if n == "st_staart" else .17, "romp")
        else: zet(b, "Gezicht en oren", "bol" if "blik" in n else "ring", .09 if "blik" in n else .12, "gezicht")
    for n in ("Vervorming", "Hulp", "Poten FK", "Slurf kromme"): C[n].is_visible = False
    a.display_type = "STICK"; r.o.show_in_front = True
