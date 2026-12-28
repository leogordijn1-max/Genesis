"""Deelt problemen in de huid in: echte fout, contact, verborgen of meetfout. Verandert het bestand niet.

blender -b RETOPO.blend --python-exit-code 1 -P tools/retopo/diagnose.py -- UIT.npz [--oud]
--oud telt ook de twee meetmethoden van fase 2 na: paren op laag 1 en omgeklapte vlakken volgens het projectiedoel.

De nieuwe maat heeft het projectiedoel niet nodig. Ga vanaf een vlak een haar naar buiten en tel hoe vaak je in het lijf zit.
Goed is 0 keer. Is het 1 of -1, dan ligt het vlak in ander vlees of is het omgeklapt.
"""
import argparse, json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from doel import M
from vervorm import co, faces

# midden (px, zij, py) en straal, in beeldpunten van 7,09 mm; het eerste gebied dat past telt
GEBIED = {"slurfpunt": ((284, 0, 398), 32), "oogleden": ((336, 50, 98), 17), "ooraanzet": ((400, 66, 88), 42), "slurf-kas": ((292, 32, 188), 34), "staartwortel": ((854, 8, 210), 46)}
SOORT = ["goed", "meetfout", "verborgen", "contact", "echte fout"]
bp = lambda W: np.stack([W[:, 0] / M.S + M.X0, W[:, 1] / M.S, 457 - W[:, 2] / M.S], -1)


def gebied(P):
    q = bp(P); q[:, 1] = np.abs(q[:, 1]); r = np.full(len(q), len(GEBIED))
    for i, (c, s) in reversed(list(enumerate(GEBIED.values()))): r[np.linalg.norm(q - c, axis=1) < s] = i
    return r


NAMEN = [*GEBIED, "elders"]


def laag(o, k):
    mr = o.modifiers["Multires"]; mr.show_viewport = True; mr.levels = k; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); r = co(me), faces(me); bpy.data.meshes.remove(me); return r


def normaal(V, F): n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]


def paren(V, F, b=None):
    b = b or BVHTree.FromPolygons(V.tolist(), F.tolist()); q = np.array([(i, j) for i, j in b.overlap(b) if i < j], int).reshape(-1, 2); return q[~(F[q[:, 0], :, None] == F[q[:, 1], None, :]).any((1, 2))]


def buurvlakken(F):
    n = len(F); e = np.sort(np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2), 1); k = np.lexsort(e.T); e = e[k]; g = (e[1:] == e[:-1]).all(1); f = np.repeat(np.arange(n), 4)[k]; return np.stack([f[:-1][g], f[1:][g]], -1)


def omwinding(b, N, P, richtingen):
    """Hoe vaak ligt een punt binnen het oppervlak? Middelste waarde over een paar richtingen."""
    uit = np.zeros((len(P), len(richtingen)), int)
    for j, d in enumerate(richtingen):
        for i, p in enumerate(P):
            q = Vector(p); w = 0
            for _ in range(60):
                h = b.ray_cast(q, d)
                if h[0] is None: break
                w += 1 if N[h[2]] @ np.array(d) > 0 else -1; q = h[0] + d * 2e-6
            uit[i, j] = w
    return np.median(uit, 1).astype(int)


def bol(n): i = np.arange(n) + .5; z = 1 - 2 * i / n; f = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - z * z); return np.stack([r * np.cos(f), r * np.sin(f), z], -1)


def zicht(boom, P, N, n=120):
    """Deel van de richtingen aan de buitenkant waarin je vrij naar buiten kijkt."""
    B = bol(n); V = [Vector(d) for d in B]; uit = np.zeros(len(P))
    for i, (p, q) in enumerate(zip(P, N)):
        k = np.flatnonzero(B @ q > .05); s = Vector(p + q * 3e-5); uit[i] = np.mean([boom.ray_cast(s, V[j], 6.0)[0] is None for j in k])
    return uit


def diagnose(V, F, extra=(), rust=None):
    """V, F fijnste laag. extra: (V, F) van slagtanden en ogen, die het zicht wegnemen. rust: ruststand, om gebieden in een houding te herkennen."""
    b = BVHTree.FromPolygons(V.tolist(), F.tolist()); N = normaal(V, F); mid = V[F].mean(1); par = paren(V, F, b); buur = buurvlakken(F)
    hoek = np.degrees(np.arccos(np.clip((N[buur[:, 0]] * N[buur[:, 1]]).sum(1), -1, 1))); scherp = np.zeros(len(F), bool); scherp[buur[hoek > 100].ravel()] = True
    snij = np.zeros(len(F), bool); snij[par.ravel()] = True; kan = snij | scherp
    for _ in range(4): r = kan[buur].any(1); kan[buur[r].ravel()] = True              # ook vlakken er omheen nalopen
    i = np.flatnonzero(kan); d = [Vector(q).normalized() for q in ((.31, .87, .38), (-.62, .21, .76), (.12, -.55, .83))]
    w = np.zeros(len(F), int); w[i] = omwinding(b, N, mid[i] + N[i] * 2e-5, d); fout = snij | scherp | (w != 0); j = np.flatnonzero(fout)
    alle, FF, n = [V], [F], len(V)
    for v, f in extra: alle.append(v); FF.append(f + n); n += len(v)
    boom = BVHTree.FromPolygons(np.vstack(alle).tolist(), sum([f.tolist() for f in FF], [])); z = np.zeros(len(F)); z[j] = zicht(boom, mid[j], N[j])
    # diepte: hoe ver steekt een vlak in ander vlees, langs zijn eigen normaal
    diep = np.zeros(len(F))
    for k in np.flatnonzero(w != 0): h = b.ray_cast(Vector(mid[k] + N[k] * 2e-5), Vector(N[k]), .2); diep[k] = 1000 * h[3] if h[0] else 0
    buurt = z > .01                                               # de snijlijn is zichtbaar als een buurvlak dat is
    for _ in range(2): r = buurt[buur].any(1); buurt[buur[r].ravel()] = True
    tegen = np.zeros(len(F), bool); q = par[(N[par[:, 0]] * N[par[:, 1]]).sum(1) < -.3]; tegen[q.ravel()] = True
    for _ in range(3): r = tegen[buur].any(1); tegen[buur[r].ravel()] = True
    s = np.zeros(len(F), int); s[fout] = 4; s[fout & tegen & ~scherp & (diep < 2.5)] = 3; s[fout & ~buurt] = 2
    return dict(paren=par, winding=w, scherp=scherp, snij=snij, zicht=z, diep=diep, soort=s, mid=mid, gebied=gebied(mid if rust is None else rust[F].mean(1)))


def tabel(D):
    r = {}
    for g, naam in enumerate(NAMEN):
        k = D["gebied"] == g; p = D["gebied"][D["paren"][:, 0]] == g; r[naam] = dict(doorsnijdende_paren=int(p.sum()), vlakken_in_lijf_of_omgeklapt=int((D["winding"][k] != 0).sum()), scherpe_vouwen=int(D["scherp"][k].sum()), echte_fout=int((D["soort"][k] == 4).sum()), contact=int((D["soort"][k] == 3).sum()), verborgen=int((D["soort"][k] == 2).sum()), diepste_mm=round(float(D["diep"][k & (D["zicht"] > .01)].max(initial=0)), 1))
    return r


def los():
    """Slagtanden en ogen zoals ze nu staan, ook in een houding."""
    g = bpy.context.evaluated_depsgraph_get(); uit = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(("slagtand", "oog.")): e = o.evaluated_get(g); me = e.data; uit.append((np.array([e.matrix_world @ v.co for v in me.vertices]), np.array([p.vertices[:] for p in me.polygons if len(p.vertices) == 4])))
    return uit


def oude_maat(o, V3, F3, D):
    """Telt de cijfers van fase 2 na en zegt welke daarvan op de fijne laag geen probleem zijn."""
    from mathutils.kdtree import KDTree
    from doel import Rekenaar
    V1, F1 = laag(o, 1); p = paren(V1, F1); m1 = V1[F1].mean(1); kd = lambda P: (lambda t: ([t.insert(q, i) for i, q in enumerate(P)], t.balance(), t)[2])(KDTree(len(P)))
    f = np.unique(D["paren"]); t = kd(D["mid"][f]) if len(f) else None; maat = np.linalg.norm(V1[F1[:, 0]] - V1[F1[:, 2]], axis=1); echt = np.array([t is not None and all(t.find(m1[i])[2] < maat[i] for i in q) for q in p], bool); g = gebied(m1)[p[:, 0]] if len(p) else np.zeros(0, int)
    r = {n: dict(paren_laag1=int((g == i).sum()), waarvan_ook_op_laag3=int((echt & (g == i)).sum())) for i, n in enumerate(NAMEN)}
    # omgeklapt volgens het projectiedoel; alleen huid, geen binnenkant van holten
    k = np.flatnonzero(gebied(D["mid"]) < len(GEBIED)); q = bp(D["mid"][k]); q[:, 2] = 457 - q[:, 2]; G_, d = Rekenaar().helling(q, links=True); G_ /= np.maximum(np.linalg.norm(G_, axis=1), 1e-6)[:, None]; hk = (normaal(V3, F3)[k] * G_).sum(1); om = k[(hk < -.1) & (D["mid"][k, 1] > 0) & (glad_deel(o)[F3[k]].min(1) > .9)]      # net als in fase 2: een helft, zonder holten en randen
    for i, n in enumerate(NAMEN): z = om[D["gebied"][om] == i]; r[n].update(omgeklapt_oud=len(z), waarvan_echt_mis=int((D["soort"][z] > 0).sum()))
    D["oud"] = om; return r


def glad_deel(o):
    """Kenmerk 'vlak' op de fijnste laag: 1 waar de huid op het projectiedoel hoort te liggen."""
    mr = o.modifiers["Multires"]; mr.levels = mr.total_levels; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); a = np.empty(len(me.vertices), np.float32); me.attributes["vlak"].data.foreach_get("value", a); bpy.data.meshes.remove(me); return a


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--oud", action="store_true"); p.add_argument("--frame", type=int); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); o = bpy.data.objects["mammoet_huid"]
    n = o.modifiers["Multires"].total_levels; R0 = None
    if o.find_armature(): bpy.context.scene.frame_set(1)
    V, F = laag(o, n)
    if a.frame: R0 = V; bpy.context.scene.frame_set(a.frame); V, F = laag(o, n)
    D = diagnose(V, F, los(), R0); r = dict(nieuw=tabel(D))
    if a.oud: r["oud"] = oude_maat(o, V, F, D)
    for d, t in r.items():
        for n, q in t.items(): print("DIAG", d, n, json.dumps(q))
    np.savez_compressed(a.uit, V=V.astype(np.float32), F=F.astype(np.int32), **{k: v for k, v in D.items() if k != "mid"}); Path(a.uit).with_suffix(".json").write_text(json.dumps(r, indent=1), encoding="utf8")
