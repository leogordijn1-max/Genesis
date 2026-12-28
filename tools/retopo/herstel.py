"""Lokale correcties op een bestaande Multires-huid. Topologie en alles buiten de vlekken blijft gelijk.

blender -b mammoth-v006-retopo.blend --python-exit-code 1 -P tools/retopo/herstel.py -- UIT.blend [--diagnose DIAG.npz]

Drie stappen per vlek, op de fijnste laag:
1. Spannen: de foute plek vergeten en als een strakke huid terugleggen tussen de goede randen (biharmonisch).
2. Uit elkaar: huid die te dicht bij andere huid ligt, wijkt aan beide kanten evenveel.
3. Terugschrijven in Multires, en het basisnet op dezelfde plek meenemen.
"""
import argparse, json, subprocess, sys, tempfile, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from doel import M
from vervorm import co, faces
import diagnose as dg

# ruw: knik in graden die als schade telt; ringen: marge rond de schade; kloof: gewenste ruimte in mm; richting: vaste as waarlangs een plooi opengaat
VLEK = {"slurfpunt": dict(ruw=40, ringen=10, kloof=4.0, richting=(.97, 0, .24)), "oogleden": dict(ruw=70, ringen=4, kloof=0), "ooraanzet": dict(ruw=28, ringen=5, kloof=2.0), "slurf-kas": dict(ruw=28, ringen=10, kloof=0), "staartwortel": dict(ruw=35, ringen=5, kloof=4.0)}

# ronde 2 ruimt resten op: alleen spannen, telkens iets ruimer, tot de vlek schoon is
RONDE2 = {"slurfpunt": dict(ruw=75, ringen=5), "oogleden": dict(ruw=32, ringen=3), "ooraanzet": dict(ruw=40, ringen=5), "slurf-kas": dict(ruw=22, ringen=8), "staartwortel": dict(ruw=60, ringen=5)}


class Net:
    def __init__(self, F, n):
        self.F, self.n = F, n; e = np.sort(np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2), 1); self.E = np.unique(e, axis=0); self.graad = np.bincount(self.E.ravel(), minlength=n)

    def groei(self, k, r):
        k = k.copy()
        for _ in range(r): q = k[self.E].any(1); k[self.E[q].ravel()] = True
        return k


def spannen(net, V, vrij, stijf=0.0, V0=None, stappen=600):
    """Legt de vrije punten zo dat de huid zo min mogelijk buigt. stijf houdt ze losjes bij V0."""
    zone = net.groei(vrij, 3); idx = np.flatnonzero(zone); nr = np.full(net.n, -1); nr[idx] = np.arange(len(idx)); e = nr[net.E]; e = e[(e >= 0).all(1)]; g = np.bincount(e.ravel(), minlength=len(idx)).astype(float); heel = g == net.graad[idx]; f = vrij[idx]; X0 = V[idx]
    def som(X): return np.stack([np.bincount(e[:, 0], X[e[:, 1], c], len(idx)) + np.bincount(e[:, 1], X[e[:, 0], c], len(idx)) for c in range(3)], -1)
    L = lambda X: (X - som(X) / g[:, None].clip(1)) * heel[:, None]
    def Lt(Y): Y = Y * heel[:, None]; return Y - som(Y / g[:, None].clip(1))
    A = lambda D: (Lt(L(D * f[:, None])) + stijf * D) * f[:, None]
    doel = (V0 if V0 is not None else V)[idx]; r = -(Lt(L(X0)) + stijf * (X0 - doel)) * f[:, None]; D = np.zeros_like(X0); p = r.copy(); rr = (r * r).sum(0); n0 = rr.max()
    for _ in range(stappen):
        q = A(p); a = rr / (p * q).sum(0).clip(1e-30); D += a * p; r = r - a * q; n = (r * r).sum(0)
        if n.max() < 1e-7 * n0: break
        p = r + n / rr.clip(1e-30) * p; rr = n
    W = V.copy(); W[idx] = X0 + D; return W


def puntnormaal(V, F): N = dg.normaal(V, F); U = np.zeros_like(V); [np.add.at(U, F[:, i], N) for i in range(4)]; return U / np.linalg.norm(U, axis=1).clip(1e-12)[:, None]


def uiteen(net, V, zone, kloof, rondes=16):
    """Duwt huid die elkaar raakt of doorsteekt uit elkaar, met een vloeiend verlopende verplaatsing."""
    ruim = net.groei(zone, 10); Fz = net.F[ruim[net.F].any(1)]; ids, G = np.unique(Fz, return_inverse=True); G = G.reshape(-1, 4); W = V.copy(); k = np.flatnonzero(net.groei(zone, 4)[ids]); e = net.E[ruim[net.E].all(1)]; nr = np.full(net.n, -1); nr[ids] = np.arange(len(ids)); e = nr[e]; gr = np.bincount(e.ravel(), minlength=len(ids)).clip(1); rand = ~net.groei(zone, 9)[ids]
    for ronde in range(rondes):
        X = W[ids]; b = BVHTree.FromPolygons(X.tolist(), G.tolist()); N = puntnormaal(X, G); NF = dg.normaal(X, G); w = np.zeros(len(ids)); fout = 0
        for i in k:
            h = b.ray_cast(Vector(X[i] + N[i] * 5e-5), Vector(N[i]), .03)
            if h[0] is None: continue
            t = h[3]
            if NF[h[2]] @ N[i] > .2: w[i] = min((t + kloof) / 2, .004); fout += 1      # zit in ander vlees
            elif t < kloof: w[i] = (kloof - t) / 2; fout += t < kloof * .5
        if not w.any(): break
        top = w.copy()
        for _ in range(6): s = np.bincount(e[:, 0], w[e[:, 1]], len(ids)) + np.bincount(e[:, 1], w[e[:, 0]], len(ids)); w = np.maximum(.5 * w + .5 * s / gr, top * .8)
        w[rand] = 0; W[ids] = X - N * w[:, None] * .7
    return W, ronde, fout


def openen(net, V, zone, kloof, u, rondes=12):
    """Opent een plooi langs een vaste richting. De ene wand kijkt langs u, de andere ertegenin; naar de bodem loopt de ruimte uit tot nul."""
    u = np.array(u, float); u /= np.linalg.norm(u); ruim = net.groei(zone, 8); k = np.flatnonzero(ruim); W = V.copy(); e = net.E[ruim[net.E].all(1)]; Fz = net.F[ruim[net.F].all(1)]; rand = ~net.groei(zone, 5)
    kant = np.zeros(net.n); kant[k] = (puntnormaal(W, net.F)[k] @ u); 
    for _ in range(30): q = np.zeros(net.n); np.add.at(q, e[:, 0], kant[e[:, 1]]); np.add.at(q, e[:, 1], kant[e[:, 0]]); kant = np.where(ruim, .5 * kant + .5 * q / net.graad, 0)
    A, B = kant > 0, (kant < 0) & ruim; bodem = np.zeros(net.n, bool); x = A[e[:, 0]] != A[e[:, 1]]; bodem[e[x].ravel()] = True; ver = np.full(net.n, 9); g = bodem
    for i in range(9): ver[g & (ver == 9)] = i; g = net.groei(g, 1)
    fout = 0
    for ronde in range(rondes):
        d = np.zeros(net.n); fout = 0
        for ik, ander, t in ((A, B, 1), (B, A, -1)):
            f = Fz[ander[Fz].all(1)]; ids, G = np.unique(f, return_inverse=True); b = BVHTree.FromPolygons(W[ids].tolist(), G.reshape(-1, 4).tolist())
            for i in np.flatnonzero(ik & ruim & ~rand):
                h = [b.ray_cast(Vector(W[i]), Vector(z * u), .03) for z in (1, -1)]; h = [(q[3] * z * t) for q, z in zip(h, (1, -1)) if q[0]]
                if not h: continue
                gat = min(h, key=abs); wil = kloof * min(1, ver[i] / 5)
                if gat < wil: d[i] = -t * (wil - gat) / 2; fout += gat < 0
        if not d.any(): break
        for _ in range(8): q = np.zeros(net.n); np.add.at(q, e[:, 0], d[e[:, 1]]); np.add.at(q, e[:, 1], d[e[:, 0]]); d = np.where(rand | ~ruim, 0, .4 * d + .6 * q / net.graad)
        W += d[:, None] * u
    return W, (ronde, fout)


def schade(net, V, D, maten=None):
    """Punten die opnieuw gelegd moeten worden: vlakken uit de diagnose en plekken met een harde knik."""
    F = net.F; N = dg.normaal(V, F); b = dg.buurvlakken(F); h = np.degrees(np.arccos(np.clip((N[b[:, 0]] * N[b[:, 1]]).sum(1), -1, 1))); uit = {}
    for g, (naam, s) in enumerate((maten or VLEK).items()):
        m = D["gebied"] == g; f = m & (D["soort"] > 0) if naam != "oogleden" else m & D["scherp"]; q = b[h > s["ruw"]]; f[q.ravel()] = True; f &= m; k = np.zeros(net.n, bool); k[F[f].ravel()] = True; uit[naam] = k
    return uit


def terug(o, W):
    """Schrijft de fijnste laag terug in Multires."""
    mr = o.modifiers["Multires"]; mr.levels = mr.sculpt_levels = mr.render_levels = mr.total_levels; bpy.context.view_layer.update(); d = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); d.vertices.foreach_set("co", W.astype(np.float32).ravel()); d.update(); h = bpy.data.objects.new("hulp", d); bpy.context.scene.collection.objects.link(h)
    bpy.ops.object.select_all(action="DESELECT"); h.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; r = bpy.ops.object.multires_reshape(modifier="Multires"); bpy.data.objects.remove(h); bpy.data.meshes.remove(d)
    if r != {"FINISHED"}: raise SystemExit("reshape mislukt")


def nalopen(naam, V, F, D):
    """Ronde 2. Zoekt na elke keer spannen opnieuw naar scherpe vouwen en doorsnijdingen in de vlek."""
    t = time.time(); net = Net(F, len(V)); s = RONDE2[naam]; k = schade(net, V, D, RONDE2)[naam]; W = V.copy(); n0 = int(k.sum()); rest = 0
    if n0:
        for keer in range(5):
            W = spannen(net, W, net.groei(k, s["ringen"] + keer)); f = np.flatnonzero(net.groei(k, s["ringen"] + 12)[F].any(1)); ids, G = np.unique(F[f], return_inverse=True); G = G.reshape(-1, 4); X = W[ids]; p = dg.paren(X, G); N = dg.normaal(X, G); b = dg.buurvlakken(G); q = b[(N[b[:, 0]] * N[b[:, 1]]).sum(1) < np.cos(np.radians(75))]
            fout = np.unique(np.r_[p.ravel(), q.ravel()]); rest = len(fout)
            if not rest: break
            k = np.zeros(net.n, bool); k[F[f[fout]].ravel()] = True
    print("VLEK %s ronde 2: schade %d, rest %d vlakken, grootste verplaatsing %.1f mm, %.0f s" % (naam, n0, rest, np.linalg.norm(W - V, axis=1).max() * 1000, time.time() - t)); return W


def een_vlek(naam, V, F, D):
    """Herstelt een vlek; de vlekken raken elkaar niet, dus dit kan voor elke vlek in een eigen proces."""
    t = time.time(); net = Net(F, len(V)); s = VLEK[naam]; k = schade(net, V, D)[naam]; vrij = net.groei(k, s["ringen"]); r = (0, 0); W = spannen(net, V, vrij)
    if "richting" in s:
        for keer in range(3): W, r = openen(net, W, vrij, s["kloof"] / 1000, s["richting"]); W = spannen(net, W, vrij, .004 * 8 ** keer, W)
        W, r = openen(net, W, vrij, s["kloof"] / 1000, s["richting"], 6)
    elif s["kloof"]:
        for keer in range(2): W, *r = uiteen(net, W, vrij, s["kloof"] / 1000); W = spannen(net, W, net.groei(vrij, 2), .02 * 4 ** keer, W)
        W, *r = uiteen(net, W, vrij, s["kloof"] / 1500)
    print("VLEK %s: schade %d, vrij %d punten, nog te dicht %d, grootste verplaatsing %.1f mm, %.0f s" % (naam, k.sum(), vrij.sum(), r[1], np.linalg.norm(W - V, axis=1).max() * 1000, time.time() - t)); return W


def herstel(V, F, D, ronde):
    with tempfile.TemporaryDirectory() as t:
        np.savez(t + "/in.npz", V=V, F=F, **{k: D[k] for k in ("soort", "gebied", "scherp")}); P = [subprocess.Popen([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "-P", __file__, "--", "%s/%s.npy" % (t, n), "--vlek", n, "--diagnose", t + "/in.npz", "--ronde", str(ronde)], stdout=subprocess.PIPE, text=True) for n in VLEK]; W = V.copy()
        for n, q in zip(VLEK, P):
            uit = q.communicate()[0]
            if q.returncode: raise SystemExit("vlek %s mislukt: %s" % (n, uit[-800:]))
            print("\n".join(l for l in uit.splitlines() if l.startswith("VLEK"))); W += np.load("%s/%s.npy" % (t, n)) - V
    return W, np.linalg.norm(W - V, axis=1) > 1e-5


def main():
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--diagnose"); p.add_argument("--vlek"); p.add_argument("--ronde", type=int, default=1); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve()
    if a.vlek: q = np.load(a.diagnose); np.save(uit, (nalopen if a.ronde == 2 else een_vlek)(a.vlek, q["V"], q["F"], {k: q[k] for k in ("soort", "gebied", "scherp")})); return
    if uit.exists(): raise SystemExit("Bestaat al: %s" % uit)
    o = bpy.data.objects["mammoet_huid"]; n = o.modifiers["Multires"].total_levels; V, F = dg.laag(o, n); V0 = co(o.data); print("VOLGORDE basispunten vooraan: grootste afstand %.1f mm" % (1000 * np.linalg.norm(V[:len(V0)] - V0, axis=1).max()))
    D = dict(np.load(a.diagnose)) if a.diagnose else dg.diagnose(V, F, dg.los()); W, geraakt = herstel(V, F, D, a.ronde)
    b = geraakt[:len(V0)]; B = V0.copy(); B[b] = W[:len(V0)][b]; o.data.vertices.foreach_set("co", B.astype(np.float32).ravel()); o.data.update(); terug(o, W); X, _ = dg.laag(o, n); print("TERUG fout %.4f mm, basispunten verplaatst %d, fijne punten geraakt %d van %d" % (1000 * np.abs(X - W).max(), b.sum(), geraakt.sum(), len(V)))
    E = dg.diagnose(X, F, dg.los()); t0, t1 = dg.tabel(D), dg.tabel(E)
    for k in t0: print("HERSTEL", k, json.dumps(t0[k]), "->", json.dumps(t1[k]))
    np.savez_compressed(uit.with_suffix(".npz"), V=X.astype(np.float32), F=F.astype(np.int32), **{k: v for k, v in E.items() if k != "mid"}); o.modifiers["Multires"].levels = 1; bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True)


if __name__ == "__main__": main()
