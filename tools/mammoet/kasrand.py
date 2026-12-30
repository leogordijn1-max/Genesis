"""Huidrand rond de slagtanden laten aansluiten, op de punten zelf. De slagtand en de randlijn (links en rechts verschillend) blijven gelijk.

blender -b BRON.blend --python-exit-code 1 -P tools/mammoet/kasrand.py -- UIT.blend VERSCHIL.npz [leg]

Zonder "leg": BRON is het ontwerp met vormsleutels. Rekent in 'rust' en zet het verschil in elke sleutel, meegedraaid met de kop. Schrijft ook VERSCHIL.npz (stand 'stap').
Met "leg": BRON is het bakbestand met uitgewerkte haren. Zet het verschil op de huid en laat de haarwortels meegaan.

Wat er gebeurt, per plek rond de tand:
  1. spleet = afstand van de randtip tot het ivoor; de rand schuift die afstand naar de tand, uitlopend over 6 cm
  2. de losse, dikke lip wordt een dunne rand die net in het ivoor eindigt
  3. zachte, onderbroken ringplooien met per zijde een ander toeval, daarna gladgestreken over het net
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DIEP, LOOP, DIK = .0015, .060, .40      # randtip in het ivoor (m), uitloop van de verschuiving (m), overgebleven dikte van de lip aan de tip


def zacht(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def co(k, n): a = np.empty(n * 3, np.float32); k.foreach_get("co", a); return a.reshape(-1, 3).astype(float)


def vlakken(d):
    d.calc_loop_triangles(); w = np.empty(len(d.loop_triangles) * 3, np.int32); d.loop_triangles.foreach_get("vertices", w); return w.reshape(-1, 3)


def normalen(V, W):
    n = np.cross(V[W[:, 1]] - V[W[:, 0]], V[W[:, 2]] - V[W[:, 0]]); r = np.zeros_like(V)
    for i in range(3): np.add.at(r, W[:, i], n)
    return r / np.maximum(np.linalg.norm(r, axis=1), 1e-12)[:, None]


def draaiing(A, B):
    """Starre draaiing van A naar B."""
    a, b = A - A.mean(0), B - B.mean(0); U, _, V = np.linalg.svd(a.T @ b); D = np.diag([1, 1, np.sign(np.linalg.det((U @ V).T))]); return (U @ D @ V).T


def afstand(boom, P, ver=.12):
    """Afstand tot het ivoor (min = erin) en de richting ervandaan."""
    d, n = np.full(len(P), ver), np.zeros((len(P), 3))
    for i, p in enumerate(P):
        c, no, _, a = boom.find_nearest(Vector(p), ver)
        if c is not None: s = 1. if (Vector(p) - c).dot(no) > 0 else -1.; d[i], n[i] = a * s, no
    return d, n


def as_van(T):
    """Hartlijn van het bovenste deel van de tand, van binnen (kas) naar buiten."""
    z = np.linspace(2.27, 1.55, 25); boven = T[T[:, 0] < T[:, 0].max() - 0]; k = [boven[(np.abs(boven[:, 2] - q) < .02) & (boven[:, 0] > -2.6)].mean(0) for q in z]; return np.array(k)


def plaats(P, A):
    """Lengte langs de hartlijn en hoek eromheen."""
    r = np.gradient(A, axis=0); r /= np.linalg.norm(r, axis=1)[:, None]; lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; i = np.concatenate([np.linalg.norm(q[:, None] - A[None], axis=2).argmin(1) for q in np.array_split(P, max(1, len(P) // 20000))]); v = P - A[i]; s = lg[i] + (v * r[i]).sum(1)
    e = np.cross(r[i], [0, 1., 0]); e /= np.linalg.norm(e, axis=1)[:, None]; f = np.cross(r[i], e); return s, np.arctan2((v * f).sum(1), (v * e).sum(1))


def rondom(phi, w, wat, bak=48, glad=3):
    """Waarde per hoek uit een verzameling punten, rondom gladgemaakt; geeft een functie van de hoek."""
    b = ((phi + np.pi) / (2 * np.pi) * bak).astype(int) % bak; q = np.array([wat(w[b == i]) if (b == i).any() else np.nan for i in range(bak)]); g = np.isfinite(q); x = np.arange(bak); q = np.interp(x, np.r_[x[g] - bak, x[g], x[g] + bak], np.tile(q[g], 3))
    for _ in range(glad): q = .5 * q + .25 * (np.roll(q, 1) + np.roll(q, -1))
    return lambda p: np.interp((p + np.pi) / (2 * np.pi) * bak - .5, np.arange(-1, bak + 1), np.r_[q[-1], q, q[0]])


def ruis(phi, s, zaad, k=5):
    r = np.random.default_rng(zaad); return sum(r.uniform(.4, 1) * np.sin(j * phi + r.uniform(0, 6.3) + s * r.uniform(-60, 60)) / j ** .5 for j in range(1, k + 1)) / 2.2


def zijde(R, N, E, T, TW, zij, zaad):
    boom = BVHTree.FromPolygons(T.tolist(), TW.tolist()); A = as_van(T); k = np.flatnonzero((R[:, 0] < -1.75) & (R[:, 2] > 1.68) & (R[:, 2] < 2.45) & (np.linalg.norm(R[:, None] - A[None, ::4], axis=2).min(1) < .24)) if len(R) < 1e5 else None
    if k is None: m = np.flatnonzero((R[:, 0] < -1.75) & (R[:, 2] > 1.68) & (R[:, 2] < 2.45) & (R[:, 1] * zij > .02)); k = m[np.linalg.norm(R[m][:, None] - A[None, ::3], axis=2).min(1) < .22]
    P = R[k]; d, n = afstand(boom, P); s, phi = plaats(P, A); kas = d < .016; rand = rondom(phi[kas], s[kas], lambda q: np.quantile(q, .995)); terug = rand(phi) - s; tip = kas & (terug < .010) & (d > -.02); spleet = rondom(phi[tip], np.maximum(d[tip], -DIEP), lambda q: np.quantile(q, .10))
    f = (1 - zacht(terug, .006, LOOP)) * (1 - zacht(d, .030, .085)) * zacht(terug, -.05, -.02); u = -(np.maximum(spleet(phi), -DIEP) + DIEP) * f                                    # 1. dicht
    d1 = d + u; dun = 1 - (1 - DIK) * (1 - zacht(terug, .0, .038)) * (terug > -.05); u += np.where(d1 > 0, d1 * (dun - 1), 0) * (1 - zacht(d1, .02, .045))                       # 2. dunner naar de tip
    buiten = zacht((N[k] * n).sum(1), .05, .5) * (1 - zacht(d, .05, .09)); q = terug + .013 * ruis(phi, terug, zaad, 4); plooi = np.zeros(len(k))                                      # 3. plooien
    for plek, breed, hoog, z in ((.013, .0055, .0008, 1), (.031, .0085, .0015, 2), (.054, .0120, .0015, 3)): h = zacht(ruis(phi, terug * 0, zaad + z), -.25, .75); plooi += h * hoog * (np.exp(-((q - plek) / breed) ** 2) - .8 * np.exp(-((q - plek - 1.5 * breed) / (.55 * breed)) ** 2))
    plooi += .0005 * ruis(phi * 5, terug, zaad + 9) * np.exp(-((terug - .020) / .018) ** 2); D = n * u[:, None] + N[k] * (plooi * buiten * zacht(terug, .001, .010))[:, None]
    nr = np.full(len(R), -1); nr[k] = np.arange(len(k)); e = nr[E]; e = e[(e >= 0).all(1)]; g = np.maximum(np.bincount(e.ravel(), minlength=len(k)), 1)[:, None]; vast = zacht(terug, .0, .012)[:, None]          # gladstrijken over het net; de tip zelf houdt zijn plek
    for _ in range(10): S = np.zeros_like(D); np.add.at(S, e[:, 0], D[e[:, 1]]); np.add.at(S, e[:, 1], D[e[:, 0]]); D = D + vast * .5 * (S / g - D)
    d2, _ = afstand(boom, P + D); na = rondom(phi[tip], d2[tip], lambda q: np.quantile(q, .10)); h = np.linspace(-np.pi, np.pi, 25); mm = lambda f: [round(float(v) * 1e3, 1) for v in (f(h).min(), np.median(f(h)), f(h).max())]
    feit = dict(punten=len(k), spleet_mm_voor=mm(spleet), spleet_mm_na=mm(na), randlijn_mm=mm(lambda x: rand(x) - rand(h).mean()), grootste_verplaatsing_mm=round(float(np.linalg.norm(D, axis=1).max() * 1e3), 1)); return k, D, terug, feit


def kleur():
    """Kleur langs de rand, in de huidstof zelf: donkerder en iets roder in de laatste centimeters, onregelmatig, zoals huid die steeds langs een tand schuurt."""
    m = bpy.data.materials["mammoet_huid"]; g = next((n for n in m.node_tree.nodes if n.type == "GROUP" and "Shader" in n.outputs), None); t = g.node_tree if g else m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); i = b.inputs["Base Color"]; bron = i.links[0].from_socket; N, L = t.nodes, t.links
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "kasrand"; r = N.new("ShaderNodeAttribute"); r.attribute_name = "rust"; k = N.new("ShaderNodeTexNoise"); k.inputs["Scale"].default_value = 38; k.inputs["Detail"].default_value = 5; L.new(r.outputs["Vector"], k.inputs["Vector"])
    w = N.new("ShaderNodeMath"); w.operation = "POWER"; w.inputs[1].default_value = 1.6; L.new(a.outputs["Fac"], w.inputs[0]); q = N.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value, q.inputs["From Max"].default_value, q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = .32, .68, .12, .72; L.new(k.outputs["Fac"], q.inputs["Value"]); f = N.new("ShaderNodeMath"); f.operation = "MULTIPLY"; L.new(w.outputs[0], f.inputs[0]); L.new(q.outputs[0], f.inputs[1])
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; s = {q.identifier: q for q in x.inputs}; s["B_Color"].default_value = (.62, .43, .37, 1); L.new(f.outputs[0], s["Factor_Float"]); L.new(bron, s["A_Color"]); L.new(next(q for q in x.outputs if q.identifier == "Result_Color"), i)


def ontwerp(uit, npz):
    o = bpy.data.objects["huid"]; S = o.data.shape_keys.key_blocks; n = len(o.data.vertices); R = co(S["rust"].data, n); W = vlakken(o.data); N = normalen(R, W); E = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); D = np.zeros_like(R); terug = np.full(n, 9.); feit = {}
    for s, z, zaad in (("L", -1, 11), ("R", 1, 47)):
        t = bpy.data.objects["slagtand." + s]; k, d, tr, feit[s] = zijde(R, N, E, co(t.data.shape_keys.key_blocks["rust"].data, len(t.data.vertices)), vlakken(t.data), z, zaad); D[k] += d; terug[k] = np.minimum(terug[k], tr); feit[s]["k"] = k
    uitd = {}
    for q in S:
        V = co(q.data, n); X = np.zeros_like(D)
        for s in "LR": k = feit[s]["k"]; X[k] += D[k] @ draaiing(R[k], V[k]).T
        q.data.foreach_set("co", (V + X).astype(np.float32).ravel()); uitd[q.name] = X
    a = o.data.attributes.get("kasrand") or o.data.attributes.new("kasrand", "FLOAT", "POINT"); a.data.foreach_set("value", (1 - zacht(terug, .004, .055)).astype(np.float32)); o.data.update(); np.savez_compressed(npz, stap=uitd["stap"].astype(np.float32), rust=uitd["rust"].astype(np.float32), terug=terug.astype(np.float32))
    for s in "LR": feit[s].pop("k"); print("KASRAND", s, json.dumps(feit[s]))
    Path(npz).with_suffix(".json").write_text(json.dumps(feit, indent=1), encoding="utf8")


def leg(npz):
    from mathutils.kdtree import KDTree
    G = np.load(npz); D = G["stap"].astype(float); o = bpy.data.objects["huid"]; n = len(o.data.vertices); assert n == len(D), "ander net"; k = np.flatnonzero(np.linalg.norm(D, axis=1) > 5e-5)
    V = co(o.data.vertices, n); lo, hi = V[k].min(0) - .02, V[k].max(0) + .02; t = KDTree(len(k)); [t.insert(V[i], j) for j, i in enumerate(k)]; t.balance(); o.data.vertices.foreach_set("co", (V + D).astype(np.float32).ravel())
    a = o.data.attributes.get("kasrand") or o.data.attributes.new("kasrand", "FLOAT", "POINT"); a.data.foreach_set("value", (1 - zacht(G["terug"], .004, .055)).astype(np.float32)); o.data.update()
    for c in [q for q in bpy.data.objects if q.type == "CURVES"]:
        d = c.data; m = len(d.points); X = np.empty(m * 3, np.float32); d.points.foreach_get("position", X); X = X.reshape(-1, 3); b = np.empty(len(d.curves), np.int32); d.curves.foreach_get("first_point_index", b); M = np.array(c.matrix_world); w = X[b] @ M[:3, :3].T + M[:3, 3]; i = np.flatnonzero(((w > lo) & (w < hi)).all(1)); tel = 0; e = np.r_[b, m]
        for j in i:
            _, q, a_ = t.find(w[j])
            if a_ < .012: X[e[j]:e[j + 1]] += (np.linalg.inv(M[:3, :3]) @ D[k[q]]).astype(np.float32); tel += 1
        d.points.foreach_set("position", X.ravel()); print("KASRAND haren", c.name, "meegeschoven", tel)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]; uit = Path(a[0]).resolve()
    if uit.exists() and "werk" not in uit.stem: raise SystemExit(f"{uit.name} bestaat al")
    leg(a[1]) if "leg" in a[2:] else ontwerp(uit, a[1]); kleur(); bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); print("KASRAND klaar", uit.name)


if __name__ == "__main__": main()
