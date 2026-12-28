"""Vergelijkt de edge flow van twee netten: hoeveel punten van slurf en poten liggen op een ring die netjes rond het lichaamsdeel sluit?

blender -b BESTAND.blend -P tools/retopo/lussen.py -- OBJECT
"""
import json, sys
import bpy, numpy as np
X = lambda p: (p[0] / S + 600, abs(p[1]) / S, 457 - p[2] / S); S = 3.2 / 451.5


def lus(v0, v1, buur):
    """Volg een edge loop: bij elk punt met vier ribben rechtdoor. Geeft de punten als hij sluit, anders None."""
    pad = [v0, v1]
    while len(pad) < 160:
        a, b = pad[-2:]; r = buur[b]
        if r is None: return None
        c = r[(r.index(a) + 2) % 4]
        if b == v0 and c == v1: return pad[:-1]
        pad.append(c)
    return None


def main():
    o = bpy.data.objects[sys.argv[sys.argv.index("--") + 1]]; me = o.data; V = [tuple(v.co) for v in me.vertices]; rond = [{} for _ in V]
    for f in me.polygons:
        q = list(f.vertices)
        for i, v in enumerate(q): rond[v][q[i - 1]] = q[(i + 1) % len(q)]        # volgorde van buren rond een punt
    buur = []
    for r in rond:
        if len(r) != 4: buur.append(None); continue
        k = next(iter(r)); l = [k]
        while len(l) < 4 and l[-1] in r: l.append(r[l[-1]])
        buur.append(l if len(set(l)) == 4 else None)
    polen = [i for i, b in enumerate(buur) if b is None]; uit = dict(punten=len(V), polen=len(polen))
    delen = dict(slurf=lambda x, y, p: x < 300 and 215 < p < 400 and y < 40, onderbeen_voor=lambda x, y, p: 300 < p < 440 and 430 < x < 570, onderbeen_achter=lambda x, y, p: 330 < p < 440 and 700 < x < 850)
    for naam, in_ in delen.items():
        k = [i for i, p in enumerate(V) if in_(*X(p))]; goed = 0
        for v in k:
            if buur[v] is None: continue
            for r in buur[v][:2]:
                l = lus(v, r, buur)
                if l is None or len(set(l)) != len(l): continue
                P = np.array([V[i] for i in l]); h = np.ptp(P[:, 2]); b = max(np.ptp(P[:, 0]), np.ptp(P[:, 1]))
                if b > .12 and h < .6 * b and b < .9: goed += 1; break
        uit[naam] = dict(punten=len(k), polen=sum(buur[i] is None for i in k), op_sluitende_ring_pct=round(100 * goed / max(len(k), 1), 1))
    print("LUSSEN", o.name, json.dumps(uit))


main()
