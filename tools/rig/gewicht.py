"""Gewichten voor een vierpotig dier: warmteverspreiding (Blender) als basis, daarna regels die de bekende zwakke plekken oplossen. Rekent op een lichte laag en gaat exact mee naar de zwaardere.

1. warmte     romp, nek, kop, poten, staart en oren (Blender ARMATURE_AUTO)
2. ketens     een slurf krijgt vloeiende gewichten over zijn eigen lengte: elke bot reikt 1,5 botlengte ver, dus de bocht is rond en knikt niet
3. star       huid tegen een hard deel (slagtand) hoort helemaal bij de schedel, met een zachte overgang: de aansluiting kan dan niet openscheuren
4. scherp     de overgang bij een scharnier wordt korter dan de warmte geeft, anders buigt een poot als rubber
5. half       hulpbotten met de halve hoek nemen de middelste strook over; de gemiddelde draaiing blijft gelijk, het volumeverlies wordt circa vier keer zo klein
"""
import bpy, numpy as np
import skelet as SK


def zacht(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Net:
    def __init__(s, V, F): s.V, s.F, s.n = V, F, len(V); s.E = SK.ribben(F); s.graad = np.maximum(np.bincount(s.E.ravel(), minlength=s.n), 1)
    def glad(s, w, keer, kracht=None):
        """Strijkt waarden over het net; kracht 0-1 per punt."""
        a, b = s.E.T; w = w.copy(); vorm = (-1,) + (1,) * (w.ndim - 1); g = s.graad.reshape(vorm); k = .5 if kracht is None else .5 * kracht.reshape(vorm)
        for _ in range(keer): q = np.zeros_like(w); np.add.at(q, a, w[b]); np.add.at(q, b, w[a]); w = w + k * (q / g - w)
        return w
    def ver(s, bron, keer=60):
        """Afstand over het net tot de punten in bron (m)."""
        a, b = s.E.T; l = np.linalg.norm(s.V[a] - s.V[b], axis=1); d = np.where(bron, 0., 9.)
        for _ in range(keer): o = d.copy(); np.minimum.at(d, a, d[b] + l); np.minimum.at(d, b, d[a] + l)
        return d


def warmte(net, rig, botten):
    """Blenders warmtegewichten voor een keuze van botten."""
    d = bpy.data.meshes.new("w"); d.from_pydata(net.V.tolist(), [], net.F.tolist()); o = bpy.data.objects.new("w", d); bpy.context.scene.collection.objects.link(o); oud = {b.name: b.use_deform for b in rig.data.bones}
    for b in rig.data.bones: b.use_deform = b.name in botten
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.parent_set(type="ARMATURE_AUTO"); W = {b: np.zeros(net.n) for b in botten}; nm = [g.name for g in o.vertex_groups]
    for v in d.vertices:
        for e in v.groups: W[nm[e.group]][v.index] = e.weight
    for b in rig.data.bones: b.use_deform = oud[b.name]
    bpy.data.objects.remove(o); bpy.data.meshes.remove(d); W = {b: w for b, w in W.items() if w.any()}; som = sum(W.values()); leeg = som < 1e-4
    if leeg.any(): print("GEWICHT zonder warmte:", int(leeg.sum()))
    return {b: w / np.maximum(som, 1e-9) for b, w in W.items()}, leeg


def keten_kort(s, grenzen, half=.03):
    """Voor korte ketens zoals vingers: elk bot heeft zijn eigen stuk, met een vaste halve overgang in meters. De spline van `keten` is over drie botten zo breed dat de top maar half meebuigt."""
    n = len(grenzen) - 1; op = [np.ones_like(s)] + [zacht(s, g - half, g + half) for g in grenzen[1:-1]] + [np.zeros_like(s)]
    return [op[i] * (1 - op[i + 1]) + 1e-6 for i in range(n)]


def keten(s, grenzen):
    """Kwadratische B-spline over de botten: grenzen = lengte van elk botbegin plus het einde. s = plek van elk punt op die lengte."""
    n = len(grenzen) - 1; t = np.interp(s, grenzen, np.arange(n + 1)); W = []
    for i in range(n):
        x = np.abs(t - (i + .5)); w = np.where(x < .5, .75 - x * x, np.where(x < 1.5, .5 * (1.5 - x) ** 2, 0))
        W.append(w)
    W[0] = W[0] + np.where(t < .5, .5 * (.5 - t) ** 2, 0); W[-1] = W[-1] + np.where(t > n - .5, .5 * (t - n + .5) ** 2, 0); return W


def scherp(W, boven, onder, macht):
    """Maakt de overgang tussen twee groepen botten korter; macht 0 = niets, 1 = smoothstep."""
    a, b = sum(W[k] for k in boven), sum(W[k] for k in onder); som = a + b; t = b / np.maximum(som, 1e-9); u = t * (1 - macht) + macht * zacht(t, .12, .88)
    for k in onder: W[k] = W[k] * u / np.maximum(t, 1e-9)
    for k in boven: W[k] = W[k] * (1 - u) / np.maximum(1 - t, 1e-9)


def half(W, boven, onder, naam):
    a, b = W[boven], W[onder]; som = a + b; t = b / np.maximum(som, 1e-9); W[naam] = som * (1 - np.abs(1 - 2 * t)); W[boven] = som * np.maximum(1 - 2 * t, 0); W[onder] = som * np.maximum(2 * t - 1, 0)


def beperk(W, namen, k=8, klein=.004):
    """Hoogstens k botten per punt, som 1."""
    A = np.stack([W[n] for n in namen], 1); A[A < klein] = 0
    if A.shape[1] > k: np.put_along_axis(A, np.argsort(-A, 1, kind="stable")[:, k:], 0, 1)          # ook bij gelijke gewichten nooit meer dan k
    return A / np.maximum(A.sum(1, keepdims=True), 1e-9)


def mee(A, ouders): return A[ouders].mean(1)
