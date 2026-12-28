"""Bouwt de vervormbare mammoet: ringennet, Multires-lagen op v005, losse nagels, slagtanden en ogen.

blender -b --factory-startup --python-exit-code 1 -P tools/retopo/retopo.py -- models/local/mammoth-v005.blend UIT.blend [--lagen 3]
"""
import argparse, json, sys, time
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import net
from doel import Doel, Rekenaar, M, Z, naar_vlak, smooth, spline

wereld = lambda V: np.stack([(V[:, 0] - M.X0) * M.S, V[:, 1] * M.S, V[:, 2] * M.S], -1)
beeldpunt = lambda W: np.stack([W[:, 0] / M.S + M.X0, W[:, 1] / M.S, W[:, 2] / M.S], -1)


def co(me):
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3).astype(float)


def zet(me, V): me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); me.update()


def object_(naam, V, F, col, mat):
    me = bpy.data.meshes.new(naam); me.from_pydata(V.tolist(), [], np.asarray(F).tolist()); me.validate(); me.shade_smooth(); me.materials.append(mat)
    o = bpy.data.objects.new(naam, me); col.objects.link(o); return o


def kenmerk(me, naam, w): me.attributes.new(naam, "FLOAT", "POINT").data.foreach_set("value", np.asarray(w, np.float32))


def lees(me, naam):
    a = np.empty(len(me.vertices), np.float32); me.attributes[naam].data.foreach_get("value", a); return a.astype(float)


def actief(*obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[-1]


def tandafstand(P):
    """Afstand tot de as van de slagtand en de straal daar."""
    A = spline([(x, l, Z(y), r) for x, y, l, r in M.SLAGTAND], 6); best = np.full(len(P), 1e9); st = np.ones(len(P)); voet = P.copy()
    Q = P * [1, 1, 1]; Q[:, 1] = np.abs(Q[:, 1])
    for a, b in zip(A[:-1], A[1:]):
        ab = b[:3] - a[:3]; t = np.clip((Q - a[:3]) @ ab / (ab @ ab), 0, 1); v = a[:3] + t[:, None] * ab; d = np.linalg.norm(Q - v, axis=1); k = d < best
        best[k], st[k], voet[k] = d[k], (a[3] + t * (b[3] - a[3]))[k], v[k]
    return best, st, voet


def leg_neer(rk, m, V, vlak, plooi, plooien=True, oor=None):
    """Onderverdeelde punten (symmetrisch, beeldpunten) op het doel leggen, met huidplooien langs de normaal."""
    V = V.copy(); z = V.copy(); z[:, 1] = np.abs(z[:, 1]); i = vlak > .02; Q, N, d = naar_vlak(rk, z[i], 4)
    for _ in range(3):                                            # wie diep binnenin begon (kin, vingertop) heeft meer stappen nodig
        k = np.abs(d) > .15
        if not k.any(): break
        Q[k], N[k], d[k] = naar_vlak(rk, Q[k], 5, 2.0)
    w = np.clip(vlak[i], 0, 1)[:, None]; mid = np.abs(V[i, 1]) < 1e-4; Q[mid, 1] = 0
    nieuw = z[i] * (1 - w) + Q * w; teken = np.where(V[i, 1] < 0, -1.0, 1.0); nieuw[:, 1] *= teken; N[:, 1] *= teken
    if oor is not None:                                           # linkeroor in zijn eigen stand, daarna terug op het oppervlak
        k = (oor[i] > .01) & (nieuw[:, 1] < 0); nieuw[k] = net.linkeroor(nieuw[k], oor[i][k]); nieuw[k], N[k], _ = naar_vlak(rk, nieuw[k], 3, 1.0, links=True)
    if plooien:
        u = m.plooien(nieuw, N) * np.clip(plooi[i], 0, 1)
        o = np.where(nieuw[:, 2] < 34, m._nagelvlak(nieuw[:, 0], np.abs(nieuw[:, 1]), nieuw[:, 2], nieuw[:, 1]), 9)
        u -= 1.0 * (1 - smooth(o, -1.8, -.6)) * smooth(N[:, 2], -.75, -.25)      # nagelbed: de losse nagel ligt erin
        nieuw += N * u[:, None]
    V[i] = nieuw
    # nooit door het ivoor of de oogbol
    j = np.flatnonzero((vlak < .98) & (V[:, 2] > Z(215))); d, r, voet = tandafstand(V[j]); k = (d < r + .12) & (d > r * .6); j, d, r, voet = j[k], d[k], r[k], voet[k]; k = j
    v = voet + (np.c_[V[k, 0], np.abs(V[k, 1]), V[k, 2]] - voet) / d[:, None] * (r[:, None] + .12); v[:, 1] *= np.sign(V[k, 1]); V[k] = v
    ox, oy, ol, r = M.OOG; c = np.array([ox, ol, Z(oy)]); q = np.c_[V[:, 0], np.abs(V[:, 1]), V[:, 2]] - c; d = np.linalg.norm(q, axis=1); k = (vlak < .98) & (d < r + .12)
    v = c + q[k] / d[k, None] * (r + .12); v[:, 1] *= np.sign(V[k, 1]); V[k] = v
    V[:, 2] = np.maximum(V[:, 2], 0); return V


def nagels(rk, m, col, mat):
    """Losse nagelplaten van 8 bij 6 vlakken met dikte. Vertexgroep per poot, zodat ze star met de voet meebewegen."""
    for w, (cx, cy, a, b, lijst) in M.NAGELS.items():
        c = cx + float(m._schuif(np.float64(Z(448)), 1, w)); PV, PF = [], []
        for hoek, breed, hoog in lijst:
            t = np.radians(hoek); T = np.array([a * np.sin(t), b * np.cos(t)]); T /= np.linalg.norm(T); N = np.array([-T[1], T[0]])
            u = np.sin(np.linspace(-1, 1, 9) * np.pi / 2) * .97; q = []
            for h in np.linspace(0, 1, 7):
                for x in u:
                    top = 2.5 + (hoog - 2.5) * (1 - abs(x) ** 2.6) ** (1 / 2.4) - .5
                    p = np.array([c - a * np.cos(t), cy + b * np.sin(t)]) + T * x * breed; q.append((*(p + N * 14), .5 + h * (top - .5)))
            q = np.array(q); n3 = np.array([*N, 0.])
            for _ in range(40):
                _, d = rk.helling(q); q -= n3 * np.clip(d, -2, 2)[:, None] * .8
            bol = np.repeat(np.linspace(0, 1, 7), 9); x = np.tile(u, 7)
            voor = q + n3 * (.75 + .45 * (1 - x ** 2) * np.sin(np.pi * np.clip(bol * .8 + .1, 0, 1)))[:, None]; achter = q - n3 * 2.4
            k = len(PV) and sum(len(e) for e in PV); g = np.arange(63).reshape(7, 9) + k; r = np.r_[g[0], g[1:, 8], g[6, 7::-1], g[5:0:-1, 0]]
            PV += [voor, achter]
            for G, om in ((g, 1), (g + 63, -1)):
                for i in range(6):
                    for j in range(8): PF.append([G[i, j], G[i, j+1], G[i+1, j+1], G[i+1, j]][::om])
            for i in range(len(r)): e, f = r[i], r[(i + 1) % len(r)]; PF.append([f, e, e + 63, f + 63])
        V = np.vstack(PV); F = np.array(PF)
        for zij, s in (("R", 1), ("L", -1)):
            o = object_("nagels_%s.%s" % (w, zij), wereld(m_as.scheef(V * [1, s, 1])), F[:, ::s], col, mat)
            uv = o.data.uv_layers.new(name="UVMap").data; me = o.data; nn = len(lijst)
            for l in me.loops:
                k = l.vertex_index; nr, r_ = divmod(k, 126); ach = r_ >= 63; i, j = divmod(r_ % 63, 9); uv[l.index].uv = ((nr + .08 + .84 * j / 8) / nn, (.05 + .4 * i / 6) + (.5 if ach else 0))


def afstanden(naar, van):
    """Afstand van elk punt van 'van' tot het oppervlak van 'naar', in mm."""
    from mathutils.bvhtree import BVHTree
    V, F = naar; b = BVHTree.FromPolygons(V.tolist(), F.tolist()); return np.array([b.find_nearest(p)[3] for p in van.tolist()]) * 1000


def main():
    global m_as
    p = argparse.ArgumentParser(); p.add_argument("bron"); p.add_argument("uit"); p.add_argument("--lagen", type=int, default=3); p.add_argument("--net", help="tussenstand van net.py, voor proeven")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve()
    if uit.exists(): raise SystemExit("Bestaat al, kies een nieuwe versie: %s" % uit)
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = "METRIC"
    col = lambda n: (lambda c: (sc.collection.children.link(c), c)[1])(bpy.data.collections.new(n))
    lijf, hulp = col("MAMMOET_RETOPO"), col("REFERENTIE_V005")
    with bpy.data.libraries.load(str(Path(a.bron).resolve())) as (van, naar_): naar_.objects = [o for o in van.objects if o == "huid" or o.startswith(("slagtand.", "oog."))]
    for o in naar_.objects:
        (hulp if o.name == "huid" else lijf).objects.link(o)
        if o.name == "huid": o.name = "v005_huid"; bron = o
    mat = lambda n, k, r: (lambda x: (setattr(x, "diffuse_color", (*k, 1)), setattr(next(q for q in x.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"], "default_value", (*k, 1)), setattr(next(q for q in x.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Roughness"], "default_value", r), x)[3])((lambda y: (y.node_tree or setattr(y, "use_nodes", True), y)[1])(bpy.data.materials.new(n)))
    huidmat, nagelmat = mat("huid_voorbereid", (.36, .335, .31), .75), mat("nagel_voorbereid", (.42, .37, .30), .55)
    m, m_as = Doel(), Doel(asym=1.0); rk = Rekenaar(); n = net.maak(rk, a.net); print("T net %.0f" % (time.time() - t0))
    V, F, sp = net.spiegel(n.P, n.F, n.midden); dub = lambda w: np.r_[w, w[~n.midden]]
    sym = object_("huid_sym", wereld(V), F, lijf, huidmat); kenmerk(sym.data, "vlak", dub(n.vlak)); kenmerk(sym.data, "plooi", dub(n.plooi)); oorw = dub(net.oormaat(n)); kenmerk(sym.data, "oor", oorw)
    actief(sym); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    # ---- basis met dezelfde punten, licht asymmetrisch zoals v005
    o = sym.copy(); o.data = sym.data.copy(); o.name = o.data.name = "mammoet_huid"; lijf.objects.link(o); zet(o.data, wereld(m_as.scheef(net.linkeroor(V, oorw))))
    for naam, ids in n.groep.items():
        i = np.r_[ids, sp[ids]]; o.vertex_groups.new(name="deel_" + naam).add(np.unique(i).tolist(), 1.0, "REPLACE")
    h = dub(n.vlak); o.vertex_groups.new(name="holte").add(np.flatnonzero(h < .01).tolist(), 1.0, "REPLACE")
    zij = np.r_[np.ones(len(n.P), bool), np.zeros((~n.midden).sum(), bool)]
    for naam, w in zip(("lid_boven", "lid_onder", "oorschelp"), (*net.lidmaat(n), net.oormaat(n))):
        for kant, k in ((".R", zij), (".L", ~zij)):
            g = o.vertex_groups.new(name=naam + kant); w2 = dub(w) * k
            for i in np.flatnonzero(w2 > .001): g.add([int(i)], float(w2[i]), "REPLACE")
    N_ = net.naden(n); nd = {tuple(sorted(e)) for e in np.r_[N_, sp[N_]].tolist()}; ee = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get("vertices", ee)
    o.data.edges.foreach_set("use_seam", [tuple(sorted(e)) in nd for e in ee.reshape(-1, 2).tolist()])
    # ---- lagen: Multires maakt zelf elke laag, want Subdivision Surface nummert de punten anders
    vorig = sym; Vv, Fv = co(bron.data), None
    laagste = {}
    def faces(me): q = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", q); return q.reshape(-1, 4)
    r_ = np.random.default_rng(1); proefpunten = Vv[r_.choice(len(Vv), 60000, replace=False)]; q = beeldpunt(proefpunten); streek = streken(q)
    def meet(naam, W, Fq):
        d = afstanden((W, Fq), proefpunten); goed = streek != "hersteld"
        laagste[naam] = dict(vlakken=len(Fq), mediaan_mm=round(float(np.median(d[goed])), 2), p95_mm=round(float(np.quantile(d[goed], .95)), 2), p99_mm=round(float(np.quantile(d[goed], .99)), 2), grootst_mm=round(float(d[goed].max()), 1),
                             per_streek_p95_mm={k: round(float(np.quantile(d[streek == k], .95)), 2) for k in sorted(set(streek))}); print("VERLIES", naam, json.dumps(laagste[naam])); return d
    meet("laag0", co(o.data), faces(o.data))
    def multires(ob, k):
        actief(ob); r = ob.modifiers.get("Multires") or ob.modifiers.new("Multires", "MULTIRES")
        for _ in range(k): bpy.ops.object.multires_subdivide(modifier="Multires", mode="CATMULL_CLARK")
        r.levels = r.sculpt_levels = r.render_levels = r.total_levels; bpy.context.view_layer.update(); return r

    def uitgewerkt(ob): return bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))

    def hervorm(ob, d, W):
        """Schrijft punten terug in Multires. De puntvolgorde moet die van Multires zelf zijn."""
        zet(d, W); h = bpy.data.objects.new("hulp", d); lijf.objects.link(h); actief(h, ob); r = bpy.ops.object.multires_reshape(modifier="Multires"); bpy.data.objects.remove(h)
        if r != {"FINISHED"}: raise SystemExit("reshape mislukt")

    for laag in range(1, a.lagen + 1):                            # Multires maakt elke laag zelf, dan klopt de volgorde
        multires(sym, 1); d = uitgewerkt(sym); vl, pl = lees(d, "vlak"), lees(d, "plooi")
        W = leg_neer(rk, m, beeldpunt(co(d)), vl, pl, False); P2 = leg_neer(rk, m_as, W, vl, pl, True, lees(d, "oor"))
        from keur import keur; keur(rk, W, faces(d), vl, "laag %d" % laag)
        hervorm(sym, d, wereld(W)); eind = wereld(m_as.scheef(P2)); print("T laag %d %.0f" % (laag, time.time() - t0))
        if laag < a.lagen: meet("laag%d" % laag, eind, faces(d))
    mr = multires(o, a.lagen); hervorm(o, uitgewerkt(o), eind); bpy.context.view_layer.update()
    d = uitgewerkt(o); fout = np.abs(co(d) - eind).max() * 1000; print("MULTIRES fout %.3f mm" % fout)
    dist = meet("laag%d" % a.lagen, co(d), faces(d)); mr.show_viewport = mr.show_render = True
    q4 = co(d)[faces(d)]; ribbe = np.linalg.norm(q4 - np.roll(q4, 1, 1), axis=2); print("RIBBE langste %.1f mm, scheefste vlak %.1f" % (ribbe.max() * 1000, (ribbe.max(1) / ribbe.min(1).clip(1e-9)).max()))
    mr.levels = 1; bpy.data.objects.remove(sym)
    nagels(rk, m, lijf, nagelmat)
    # verlieskaart als kleur op v005
    from mathutils.kdtree import KDTree
    k = KDTree(len(proefpunten)); [k.insert(p, i) for i, p in enumerate(proefpunten)]; k.balance()
    kenmerk(bron.data, "verlies_mm", [dist[k.find(p)[1]] for p in Vv.tolist()])
    bron.hide_render = True; bron.hide_set(True); bron.hide_select = True
    np.savez(str(uit.with_suffix(".npz")), V=V, F=F, W=co(o.data))
    Path(str(uit.with_suffix(".json"))).write_text(json.dumps(dict(lagen=laagste, multires_fout_mm=round(float(fout), 4)), indent=1), encoding="utf8")
    uit.parent.mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); print("T klaar %.0f" % (time.time() - t0))


def streken(q):
    """Lichaamsdeel per punt van v005. 'hersteld' is waar het doel met opzet afwijkt: kaakbodem, mondholte en zool."""
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]; s = np.full(len(q), "romp", dtype="U12")
    s[(z < Z(300)) & (x > 420)] = "poten"; s[(z < 34) & (x > 420)] = "voeten"; s[x < 420] = "kop"; s[(x < 312) & (z < Z(205))] = "slurf"
    s[(np.hypot(x - M.OOG[0], z - Z(M.OOG[1])) < 14) & (y > 35)] = "oog"; s[(x > 385) & (x < 425) & (y > 60) & (np.abs(z - Z(90)) < 40)] = "oor"
    s[(x > 283) & (x < 318) & (y > 27) & (np.abs(z - Z(185)) < 24)] = "slagtandrand"; s[x > 850] = "staart"
    s[((x > 305) & (x < 425) & (y < 46) & (z < Z(130)) & (z > Z(250)) & (x + .0 * z > 318 - .35 * (Z(215) - z).clip(0))) | ((z < 1.2) & (x > 400))] = "hersteld"; return s


if __name__ == "__main__": main()
