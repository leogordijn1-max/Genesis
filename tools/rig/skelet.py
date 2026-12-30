"""Exporteerbaar vervormingsskelet uit een profiel. Algemeen: het profiel levert de punten, dit bestand de regels.

- botnamen zonder punten en met _L/_R, zodat Blender en Unreal dezelfde namen hebben
- per bot is de lengterichting y; x wijst bij romp, poten, slurf en staart naar rechts (+y in de wereld), dus buigen is links en rechts dezelfde draaiing om x
- slurf en staart volgen de gemeten hartlijn van het net (harmonisch veld van wortel naar punt), dus ook een scheef hangende slurf
"""
import bpy, numpy as np
from mathutils import Vector


def ribben(F): return np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]), 1), axis=0)


def veld(n, E, vast, waarde, kies):
    """Gelijkmatig oplopend veld op een deel van het net: vaste waarden aan de uiteinden, ertussen het gemiddelde van de buren."""
    nr = np.full(n, -1); vrij = np.flatnonzero(kies & ~vast); nr[vrij] = np.arange(len(vrij)); A = np.zeros((len(vrij),) * 2); b = np.zeros(len(vrij)); e = np.concatenate([E, E[:, ::-1]]); e = e[(nr[e[:, 0]] >= 0) & (kies | vast)[e[:, 1]]]; np.add.at(A, (nr[e[:, 0]],) * 2, 1.)
    i = nr[e[:, 1]] >= 0; np.add.at(A, (nr[e[i, 0]], nr[e[i, 1]]), -1.); np.add.at(b, nr[e[~i, 0]], waarde[e[~i, 1]]); u = waarde.copy(); u[vrij] = np.linalg.solve(A + 1e-9 * np.eye(len(A)), b); return u


def hartlijn(V, u, kies, n=60):
    """Midden van elke band gelijke waarde, daarna op lengte. Geeft punten, lengte per punt en de bijbehorende veldwaarde."""
    q = np.quantile(u[kies], np.linspace(0, 1, n)); mid, val = [], []
    for a, b in zip(q[:-1], q[2:]):
        m = kies & (u >= a) & (u <= b)
        if m.sum() > 5: X = V[m]; mid.append((X.min(0) + X.max(0)) / 4 + X.mean(0) / 2); val.append(u[m].mean())
    P, val = np.array(mid), np.array(val)
    for _ in range(4): P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:])
    return P, np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))], val


def spiegel(p): return (p[0], -p[1], p[2])


def bouw(naam, P, extra):
    """extra: {bot: (ouder, kop, staart, as)} voor ketens die uit het net komen. Geeft het armatuurobject."""
    a = bpy.data.armatures.new(naam); rig = bpy.data.objects.new(naam, a); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT"); alles = {}
    for b, (o, k, s, z) in {**P.BOTTEN, **extra}.items():
        alles[b] = (o, k, s, z)
        if b.endswith("_R") and b not in extra: alles[b[:-1] + "L"] = (o[:-1] + "L" if o.endswith("_R") else o, spiegel(k), spiegel(s), spiegel(z))
    for b, (o, k, s, z) in alles.items():
        e = a.edit_bones.new(b); e.head, e.tail = k, s; e.align_roll(Vector(z)); e.use_deform = b != "wortel"
    for b, (o, *_) in alles.items():
        if o: a.edit_bones[b].parent = a.edit_bones[o]
    for h, (boven, onder) in P.HALF.items():
        for k in "LR":
            on = a.edit_bones[f"{onder}_{k}"]; e = a.edit_bones.new(f"{h}_{k}"); e.head = on.head; e.tail = on.head + (on.tail - on.head).normalized() * .16; e.roll = on.roll; e.parent = a.edit_bones[boven if boven in a.edit_bones else f"{boven}_{k}"]
    bpy.ops.object.mode_set(mode="OBJECT"); return rig


def keten(naam, ouder, X, z): return {f"{naam}_{i + 1:02d}": (ouder if i == 0 else f"{naam}_{i:02d}", tuple(X[i]), tuple(X[i + 1]), z[i] if isinstance(z, list) else z) for i in range(len(X) - 1)}
def keten_los(naam, X, z=(1, 0, 0)): return {f"{naam}_{i + 1}": (f"{naam}_{i}" if i else None, tuple(X[i]), tuple(X[i + 1]), z) for i in range(len(X) - 1)}
