"""Zoekt fouten in het net: vlakken die omgeklapt zijn ten opzichte van het doel, scheve vlakken en punten naast het oppervlak.

python -B tools/retopo/keur.py NET.npz        (npz met V, F in beeldpunten, symmetrisch)
"""
import sys
import numpy as np
from doel import M, Z, Rekenaar


def normalen(V, F):
    a, b, c, d = (V[F[:, i]] for i in range(4)); N = np.cross(c - a, d - b); return N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]


def omgeklapt(rk, V, F, los):
    """Vlakken met minstens een hoek die de verkeerde kant op wijst ten opzichte van het doeloppervlak."""
    mid = V[F].mean(1); i = los[F].all(1); G, _ = rk.helling(mid[i]); G /= np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]; Q = V[F[i]]
    h = np.stack([(np.cross(np.roll(Q, -1, 1)[:, k] - Q[:, k], np.roll(Q, 1, 1)[:, k] - Q[:, k]) * G).sum(1) for k in range(4)], 1)
    s = np.sign(np.median(h)); uit = np.zeros(len(F), bool); uit[i] = (h * s < 0).sum(1) >= 2; return uit


def groepen(P, r=9):
    """Klontert plekken samen zodat de lijst leesbaar blijft."""
    uit = []; P = P.copy()
    while len(P):
        k = np.linalg.norm(P - P[0], axis=1) < r; uit.append((int(k.sum()), np.round(P[k].mean(0)).astype(int).tolist())); P = P[~k]
    return sorted(uit, reverse=True)


def keur(rk, V, F, vlak=None, naam=""):
    N = normalen(V, F); mid = V[F].mean(1); rechts = mid[:, 1] > 0; G, d = rk.helling(mid); G /= np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]
    huid = np.ones(len(F), bool) if vlak is None else vlak[F].min(1) > .9
    # naar buiten gericht? tel de meerderheid
    s = np.sign(np.median((N * G).sum(1)[huid])); hoek = (N * G).sum(1) * s
    om = rechts & huid & (hoek < -.1); naast = rechts & huid & (np.abs(d) > 1.5)
    print("KEUR %s omgeklapt %d %s" % (naam, om.sum(), groepen(mid[om])[:12])); print("KEUR %s midden >1 cm naast het doel %d %s" % (naam, naast.sum(), groepen(mid[naast], 14)[:12])); return om


if __name__ == "__main__":
    q = np.load(sys.argv[1]); keur(Rekenaar(), q["V"], q["F"], q["vlakV"] if "vlakV" in q else None, "net")
