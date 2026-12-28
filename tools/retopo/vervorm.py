"""Vervormingstest op een KOPIE: eenvoudig testskelet, zes houdingen en metingen. Dit is geen definitieve rig.

blender -b RETOPO.blend --python-exit-code 1 -P tools/retopo/vervorm.py -- UIT.blend
Houdingen staan op frames: 1 rust, 10 slurf, 20 knipperen, 30 oor, 40 voorpoot, 50 achterpoot.
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from doel import Doel, M, Z, smooth, spline

HOUDING = {"rust": 1, "slurf": 10, "knipperen": 20, "oor": 30, "voorpoot": 40, "achterpoot": 50}
N_SLURF = 14
m = Doel(asym=1.0)
wereld = lambda V: np.stack([(V[:, 0] - M.X0) * M.S, V[:, 1] * M.S, V[:, 2] * M.S], -1)
punt = lambda p: Vector(wereld(m.scheef(np.array([p], float)))[0])


def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3).astype(float)
def faces(me): q = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", q); return q.reshape(-1, 4)


def groep(o, naam):
    g = o.vertex_groups[naam].index; w = np.zeros(len(o.data.vertices))
    for v in o.data.vertices:
        for e in v.groups:
            if e.group == g: w[v.index] = e.weight
    return w


def poot(welke):
    """Gewrichten en meetpunten van een poot, met de schuine stand van v005."""
    J = M.GEWRICHTEN; n = ("schouder", "elleboog", "pols", "voorvoet") if welke == "voor" else ("heup", "knie", "enkel", "achtervoet")
    t = np.array(M.VOORPOOT if welke == "voor" else M.ACHTERPOOT, float); uit = []
    for k in n:
        x, py, l = J[k]
        if k not in ("schouder", "heup"):                          # midden van de poot op die hoogte
            v, a, bu, bi = [np.interp(py, t[:, 0], t[:, c]) for c in (1, 2, 3, 4)]; x, l = (v + a) / 2 + float(m._schuif(np.float64(Z(py)), 1, welke)), (bu + bi) / 2
        uit.append((x, l, Z(py)))
    return uit


def skelet(col):
    a = bpy.data.armatures.new("testrig"); rig = bpy.data.objects.new("testrig", a); col.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT"); E = a.edit_bones
    def bot(naam, p, q, ouder=None, vast=False):
        b = E.new(naam); b.head, b.tail = p, q; b.parent = E[ouder] if ouder else None; b.use_connect = vast; return b
    bot("romp", punt((640, 0, Z(170))), punt((470, 0, Z(110)))); bot("kop", punt((420, 0, Z(75))), punt((330, 0, Z(75))), "romp")
    A = spline([(x, 0, Z(y), r) for x, y, r, q in M.SLURF], 24); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A[:, :3], axis=0), axis=1))]
    s = np.linspace(L[np.argmin(np.abs(A[:, 2] - Z(165)) + 1e3 * (L > L[-1] / 2))], L[-1], N_SLURF + 1)
    P = [punt([np.interp(t, L, A[:, c]) for c in range(3)]) for t in s]
    for i in range(N_SLURF): bot("slurf.%02d" % (i + 1), P[i], P[i + 1], "slurf.%02d" % i if i else "kop", i > 0)
    ox, oy, ol, r = M.OOG
    for kant, z in ((".R", 1), (".L", -1)):
        c = punt((ox, ol * z, Z(oy)))
        for n in ("lid_boven", "lid_onder"): bot(n + kant, c, c + Vector((0, z * .05, 0)), "kop")
        bot("oorschelp" + kant, punt((394, 61 * z, Z(118))), punt((400, 63 * z, Z(60))), "kop")
        for w, namen in (("voor", ("bovenarm", "onderarm", "voorvoet")), ("achter", ("dij", "scheen", "achtervoet"))):
            G = [punt((x, l * z, h)) for x, l, h in poot(w)]
            for i, nm in enumerate(namen): bot(nm + kant, G[i], G[i + 1], (namen[i - 1] + kant) if i else "romp", i > 0)
    for b in E: b.roll = 0
    bpy.ops.object.mode_set(mode="OBJECT"); a.display_type = "STICK"; rig.show_in_front = True; return rig, A, L, s


def gewichten(o, A, L, s):
    """Gewichten uit de vorm zelf: afstand langs slurf of poot, daarna kort gladgestreken over het net."""
    me = o.data; V = co(me); P = np.stack([V[:, 0] / M.S + M.X0, V[:, 1] / M.S, V[:, 2] / M.S], -1); n = len(P); W = {}
    deel = {k: groep(o, "deel_" + k) for k in ("slurf", "poot_voor", "poot_achter", "oor", "ooglid", "kas", "mond", "staart")}
    E = np.array([e.vertices[:] for e in me.edges]); graad = np.bincount(E.ravel(), minlength=n)
    def glad(w, k, vast=None):
        for _ in range(k):
            q = np.zeros(n); np.add.at(q, E[:, 0], w[E[:, 1]]); np.add.at(q, E[:, 1], w[E[:, 0]]); r = .5 * w + .5 * q / graad; w = r if vast is None else np.where(vast, w, r)
        return w
    # slurf: plaats langs de as. Voetpunt per punt zoeken, op volgorde van de ring zodat de krul niet verspringt
    Q = np.array([punt(a[:3]) for a in A]); Q = np.stack([Q[:, 0] / M.S + M.X0, Q[:, 1] / M.S, Q[:, 2] / M.S], -1); kop_ = P[:, 0] < 330
    d = np.linalg.norm(P[:, None] - Q[None], axis=2) / np.maximum(A[None, :, 3], 6); plek = L[d.argmin(1)]; dicht = d.min(1)
    sl = np.where(deel["slurf"] > 0, 1.0, 0.0); vrij = (deel["kas"] + deel["ooglid"] + deel["mond"] + deel["oor"] == 0) & (P[:, 0] < 312) & (P[:, 2] < Z(120)); sl[vrij & (dicht < 1.5)] = 1
    sl = glad(sl, 6); h = np.diff(s).mean(); t = (plek - s[0]) / h
    for i in range(N_SLURF): c = np.clip(1.5 - np.abs(t - (i + .5)), 0, 1); W["slurf.%02d" % (i + 1)] = np.where((i == N_SLURF - 1) & (t > N_SLURF - .5), 1, c) * sl * (t > -1)
    # poten: overgang rond elk gewricht, loodrecht op de poot
    for w, namen, br in (("voor", ("bovenarm", "onderarm", "voorvoet"), (46, 22, 13)), ("achter", ("dij", "scheen", "achtervoet"), (52, 36, 14))):
        G = poot(w); lid = (deel["poot_" + w] > 0).astype(float); x, y, z = P.T
        if w == "achter":                                          # de dij loopt door in de flank: neem daar de vorm van de poottabel
            T_ = np.array(M.ACHTERPOOT, float); v, a = np.interp(Z(0) - z, T_[:, 0], T_[:, 1]), np.interp(Z(0) - z, T_[:, 0], T_[:, 2])
            lid = np.maximum(lid, (1 - smooth((x - (v + a) / 2) / ((a - v) / 2), 1.05, 1.5)) * (deel["staart"] == 0) * smooth((x - (v + a) / 2) / ((a - v) / 2), -2.1, -.8) * smooth(np.abs(y), 18, 50) * (z < Z(130)))
        lid = glad(lid, 10 if w == "voor" else 14); lid = lid * (deel["staart"] == 0) * (1 - (1 - smooth(np.abs(y), 22, 58)) * smooth(x, 800, 842)); ob = 1 - smooth(z, Z(300 if w == "voor" else 262), Z(205 if w == "voor" else 140)); lid = lid * ob
        T = [1 - smooth(z, G[i][2] - br[i], G[i][2] + br[i]) for i in (1, 2)]
        for kant, k in ((".R", y > 0), (".L", y < 0)):
            W[namen[0] + kant] = lid * (1 - T[0]) * k; W[namen[1] + kant] = lid * T[0] * (1 - T[1]) * k; W[namen[2] + kant] = lid * T[1] * k
    W["kop"] = 1 - smooth(P[:, 0], 385, 470)
    oud = {k: groep(o, k) for k in [a + b for a in ("lid_boven", "lid_onder", "oorschelp") for b in (".L", ".R")]}
    rest = np.ones(n)
    for k in oud: rest -= oud[k]; W[k] = oud[k]
    ledematen = [k for k in W if k != "kop" and k not in oud]; som = sum(W[k] for k in ledematen); f = np.where(som > 1, 1 / np.maximum(som, 1e-9), 1)
    for k in ledematen: W[k] = W[k] * f * rest
    over = 1 - sum(W[k] for k in W if k != "kop"); kop = W["kop"] * over; W["romp"] = over - kop; W["kop"] = kop
    for k, w in W.items():
        g = o.vertex_groups.get(k) or o.vertex_groups.new(name=k); g.remove(range(n))
        for i in np.flatnonzero(w > .002): g.add([int(i)], float(w[i]), "REPLACE")
    return W


def houding(rig, naam):
    for b in rig.pose.bones: b.rotation_mode = "QUATERNION"; b.rotation_quaternion = Quaternion()
    def draai(bot, as_, graden):
        """Draai een bot om een as in wereldruimte, los van de botrol."""
        b = rig.pose.bones[bot]; R = b.bone.matrix_local.to_3x3(); b.rotation_quaternion = Quaternion(R.inverted() @ Vector(as_), np.radians(graden))
    if naam == "slurf":                                           # naar voren en omhoog krullen, met een lichte zijwaartse bocht
        for i in range(N_SLURF): draai("slurf.%02d" % (i + 1), (0, 1, 0), 9.5 if i < 10 else 2);
        for i in (3, 4, 5, 6): b = rig.pose.bones["slurf.%02d" % (i + 1)]; b.rotation_quaternion = b.rotation_quaternion @ Quaternion(b.bone.matrix_local.to_3x3().inverted() @ Vector((1, 0, 0)), np.radians(5))
    if naam == "knipperen":
        for k, z in ((".R", 1), (".L", -1)): draai("lid_boven" + k, (1, 0, 0), -LID[0] * z); draai("lid_onder" + k, (1, 0, 0), LID[1] * z)
    if naam == "oor":
        for k, z in ((".R", 1), (".L", -1)): draai("oorschelp" + k, (rig.data.bones["oorschelp" + k].tail_local - rig.data.bones["oorschelp" + k].head_local).normalized(), 35 * z)
    if naam == "voorpoot": draai("bovenarm.L", (0, 1, 0), 22); draai("onderarm.L", (0, 1, 0), -62); draai("voorvoet.L", (0, 1, 0), -38)
    if naam == "achterpoot": draai("dij.L", (0, 1, 0), 24); draai("scheen.L", (0, 1, 0), -44); draai("achtervoet.L", (0, 1, 0), 26)
    bpy.context.view_layer.update()


LID = (42, 20)


def volume(V, F): a, b, c, d = (V[F[:, i]] for i in range(4)); return (np.einsum("ij,ij->i", a, np.cross(b, c)) + np.einsum("ij,ij->i", a, np.cross(c, d))).sum() / 6


def doorsnijding(V, F):
    """Paren vlakken die door elkaar gaan en geen punt delen."""
    b = BVHTree.FromPolygons(V.tolist(), F.tolist()); S = [set(f) for f in F.tolist()]; return {(i, j) for i, j in b.overlap(b) if i < j and not S[i] & S[j]}


def main():
    uit = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    if uit.exists(): raise SystemExit("Bestaat al: %s" % uit)
    col = bpy.data.collections["MAMMOET_RETOPO"]; o = bpy.data.objects["mammoet_huid"]; ref = bpy.data.collections.get("REFERENTIE_V005")
    if ref:                                                       # de zware referentie hoort niet in de testkopie
        for q in list(ref.objects): bpy.data.objects.remove(q)
        bpy.data.collections.remove(ref); bpy.data.orphans_purge(do_recursive=True)
    for q in bpy.context.view_layer.objects: q.select_set(False)
    rig, A, L, s = skelet(col); W = gewichten(o, A, L, s)
    arm = o.modifiers.new("Armature", "ARMATURE"); arm.object = rig; arm.use_deform_preserve_volume = True
    cs = o.modifiers.new("Naglad", "CORRECTIVE_SMOOTH"); cs.factor, cs.iterations, cs.use_only_smooth, cs.rest_source = .5, 4, False, "ORCO"
    g = o.vertex_groups.new(name="naglad"); w = np.ones(len(o.data.vertices))
    for k in ("ooglid", "oor", "kas", "mond"): w[groep(o, "deel_" + k) > 0] = 0
    for i in np.flatnonzero(w > 0): g.add([int(i)], 1.0, "REPLACE")
    cs.vertex_group = "naglad"
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_move_to_index(modifier="Armature", index=0); bpy.ops.object.modifier_move_to_index(modifier="Naglad", index=1)
    for q in [q for q in col.objects if q.type == "MESH" and q != o]:
        naam = q.name; bot = "kop"
        if naam.startswith("nagels"): bot = ("voorvoet" if "voor" in naam else "achtervoet") + naam[-2:]
        k = q.vertex_groups.new(name=bot); k.add(range(len(q.data.vertices)), 1.0, "REPLACE"); a = q.modifiers.new("Armature", "ARMATURE"); a.object = rig; a.use_deform_preserve_volume = True
    mr = o.modifiers["Multires"]; mr.levels = 1; F0 = faces(o.data); meting = {}
    def stand(niveau):
        mr.levels = niveau; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); r = co(me), faces(me); bpy.data.meshes.remove(me); return r
    houding(rig, "rust"); R0, _ = stand(0); R1, F1 = stand(1); snij0 = doorsnijding(R1, F1); V0 = volume(R1, F1)
    deelvol = {}
    for naam, w in (("slurf", sum(W["slurf.%02d" % (i + 1)] for i in range(N_SLURF))), ("voorpoot", W["bovenarm.L"] + W["onderarm.L"] + W["voorvoet.L"]), ("achterpoot", W["dij.L"] + W["scheen.L"] + W["achtervoet.L"]), ("oor", W["oorschelp.L"] + W["oorschelp.R"])):
        k = (w[F0] > .5).all(1); f = F0[k]; r = {}
        for e in np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]).tolist(): r[tuple(sorted(e))] = r.get(tuple(sorted(e)), 0) + 1
        rand = R0[np.unique([e for e, c in r.items() if c == 1])].mean(0) if naam != "oor" else 0; deelvol[naam] = abs(volume(R0 - rand, f)) if naam != "oor" else None
    E = np.unique(np.sort(np.concatenate([F0[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); lengte = lambda V: np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); l0 = lengte(R0)
    def normaal(V, F): n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    paar = {}
    for f, v in enumerate(F1.tolist()):
        for i in range(4): paar.setdefault(tuple(sorted((v[i], v[(i + 1) % 4]))), []).append(f)
    paar = np.array([p for p in paar.values() if len(p) == 2]); knik = lambda V: (lambda n: np.degrees(np.arccos(np.clip((n[paar[:, 0]] * n[paar[:, 1]]).sum(1), -1, 1))))(normaal(V, F1)); k0 = knik(R1)
    for naam, frame in HOUDING.items():
        houding(rig, naam)
        for b in rig.pose.bones: b.keyframe_insert("rotation_quaternion", frame=frame)
        if naam == "rust": continue
        P0, _ = stand(0); P1, _ = stand(1); r = lengte(P0) / l0; bewogen = (np.abs(r - 1) > .01); dv = volume(P1, F1) - V0; snij = doorsnijding(P1, F1) - snij0; kn = knik(P1); erbij = (kn > 120) & (k0 < 90)
        mid = P1[F1].mean(1); plek = [np.round([mid[i][0] / M.S + 600, mid[i][1] / M.S, 457 - mid[i][2] / M.S]).astype(int).tolist() for i, j in sorted(snij)[:: max(1, len(snij) // 6)]][:6]
        meting[naam] = dict(volume_heel_pct=round(100 * dv / V0, 3), volume_deel_pct=round(100 * dv / deelvol[naam], 2) if deelvol.get(naam) else None, rek_p01=round(float(np.quantile(r[bewogen], .01)), 2), rek_p99=round(float(np.quantile(r[bewogen], .99)), 2), rek_max=round(float(r.max()), 2), rek_min=round(float(r.min()), 2),
                            nieuwe_doorsnijdingen=len(snij), nieuwe_scherpe_vouwen=int(erbij.sum()), waar=plek)
        print("VERVORM", naam, json.dumps(meting[naam]))
    for c in getattr(rig.animation_data.action, "fcurves", []) or [c for l in rig.animation_data.action.layers for s_ in l.strips for b in s_.channelbags for c in b.fcurves]:
        for k in c.keyframe_points: k.interpolation = "BEZIER"
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 50; sc.frame_set(1); mr.levels = 1; mr.render_levels = mr.total_levels
    for naam, f in HOUDING.items(): sc.timeline_markers.new(naam, frame=f)
    Path(str(uit.with_suffix(".json"))).write_text(json.dumps(dict(meetlaag=1, doorsnijdingen_in_rust=len(snij0), houdingen=meting), indent=1), encoding="utf8"); mid = R1[F1].mean(1); from keur import groepen
    waar = groepen(np.array([[mid[i][0] / M.S + 600, abs(mid[i][1] / M.S), 457 - mid[i][2] / M.S] for i, j in snij0]).reshape(-1, 3), 12); print("RUSTPLEKKEN (aantal, [px, zij, py])", waar[:16])
    print("RUST doorsnijdingen", len(snij0), "volume %.2f m3" % V0)
    bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True)


if __name__ == "__main__": main()
