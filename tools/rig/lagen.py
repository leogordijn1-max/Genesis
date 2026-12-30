"""Lichte netlagen uit een zwaar net dat met onderverdeling (Multires) is gemaakt. Elke lichtere laag is een exacte deelverzameling van de punten.

blender -b BASIS.blend --python-exit-code 1 -P tools/rig/lagen.py -- UIT.npz BASISOBJECT ZWAAR.blend ZWAAROBJECT

Zo houdt een animatienet dezelfde UV's, dezelfde vormsleutels en dezelfde punten als het goedgekeurde model. Er is geen projectie of afstandszoektocht nodig.
Uitvoer: f0..fN vlakken per laag; i0..iN plaats van elk punt in het zware net; p1..pN de vier ouders in de laag eronder (punt = 4x zichzelf, rib = 2x twee, vlak = vier), dus
waarden[laag k] = waarden[laag k-1][pk].mean(1). c/h geven per hoek van een licht vlak het zware vlak en de hoek daarvan, voor UV's. g_* zijn de vertexgroepen van de basis.
"""
import sys
import bpy, numpy as np
from mathutils.kdtree import KDTree


def F(m): L = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", L); return L.reshape(-1, 4)
def C(m): a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", a); return a.reshape(-1, 3)


def boom(X):
    t = KDTree(len(X))
    for i, p in enumerate(X.tolist()): t.insert(p, i)
    t.balance(); return t


def main():
    uit, naam, zwaar, znaam = sys.argv[sys.argv.index("--") + 1:]; o = bpy.data.objects[naam]; c = o.data.copy(); q = bpy.data.objects.new("lagen", c); bpy.context.scene.collection.objects.link(q)
    if c.shape_keys: q.shape_key_clear()
    with bpy.data.libraries.load(zwaar, link=False) as (b, n): n.objects = [znaam]
    Z = n.objects[0].data; laag, X, V, R = 0, [C(c)], [F(c)], {}
    while len(X[-1]) < len(Z.vertices):
        laag += 1; q.modifiers.clear(); s = q.modifiers.new("s", "SUBSURF"); s.subdivision_type = "SIMPLE"; s.levels = laag; bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); X.append(C(m)); V.append(F(m))
    if not np.array_equal(V[-1], F(Z)): raise SystemExit("Het zware net is geen onderverdeling van deze basis")
    T = [boom(x) for x in X]
    for k in range(laag + 1):
        w = [T[-1].find(p) for p in X[k].tolist()]; i = np.array([a[1] for a in w], np.int32); fout = max(a[2] for a in w); assert fout < 1e-5 and len(np.unique(i)) == len(i), (k, fout); R[f"i{k}"], R[f"f{k}"] = i, V[k]
        if k:
            f = V[k - 1]; e = np.unique(np.sort(np.concatenate([f[:, [a, (a + 1) % 4]] for a in range(4)]), 1), axis=0); oud = np.arange(len(X[k - 1])); ou = np.concatenate([np.repeat(oud[:, None], 4, 1), e[:, [0, 1, 0, 1]], f]); w = [T[k].find(p) for p in X[k - 1][ou].astype(float).mean(1).tolist()]; j = np.array([a[1] for a in w]); assert len(np.unique(j)) == len(X[k]) and max(a[2] for a in w) < 1e-5, "ouders kloppen niet"; p = np.empty((len(X[k]), 4), np.int32); p[j] = ou; R[f"p{k}"] = p
        print("LAGEN", k, len(X[k]), "punten", len(V[k]), "vierkanten")
    mid = boom(X[-1][V[-1]].astype(float).mean(1)); Z4 = V[-1]
    for k in range(laag):          # per hoek van een licht vlak: welk zwaar vlak ligt daar binnenin, en welke hoek daarvan
        f, s = X[k][V[k]].astype(float), .5 ** (laag - k + 1); c = np.empty((len(f), 4), np.int32); h = np.empty_like(c)
        for j in range(4):
            q = (1 - s) ** 2 * f[:, j] + s * (1 - s) * (f[:, (j + 1) % 4] + f[:, (j + 3) % 4]) + s * s * f[:, (j + 2) % 4]; w = [mid.find(p) for p in q.tolist()]; assert max(a[2] for a in w) < 2e-5; c[:, j] = [a[1] for a in w]; g = Z4[c[:, j]] == R[f"i{k}"][V[k][:, j]][:, None]; assert g.any(1).all(); h[:, j] = g.argmax(1)
        R[f"c{k}"], R[f"h{k}"] = c, h
    nm = [g.name for g in o.vertex_groups]; G = {n: np.zeros(len(X[0]), np.float32) for n in nm}
    for v in o.data.vertices:
        for e in v.groups: G[nm[e.group]][v.index] = e.weight
    np.savez_compressed(uit, **R, **{"g_" + k: v for k, v in G.items()}); print("LAGEN klaar", uit)


if __name__ == "__main__": main()
