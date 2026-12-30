"""Gegevens voor slurf_kern.py uit een kale rij punten met stralen: staart, tentakel, nek, slang. Geen Blender nodig.

from slurf_keten import maak; J = maak(X, R)          X = knopen in de wereld (n+1, 3), R = straal per knoop, wortel eerst. Resultaat naar json schrijven en inlezen met slurf_sim.Slurf.
Een slurf met huid, slagtanden en vingers gebruikt slurf_gegevens.py, dat stralen en botsingen uit het model zelf meet. De velden zijn gelijk.
spier: dezelfde knoppen als SLURFSPIER in het wezenprofiel; (begin, eind) loopt van wortel naar punt.
  reactie s voordat een stuk volgt · stijf 0-1 vasthouden van de gevraagde vorm · demping 0-1 · los 0-1 hoeveel zwaartekracht en vaart meedoen · aandeel in het reiken · buig_max booglengte per straal · rek (min, max)
"""
import math
import numpy as np
SPIER = dict(reactie=(.22, .07), stijf=(.92, .58), demping=(.9, .975), los=(0., 1.), aandeel=(.12, 1.), buig_max=.72, rek=(-.15, .2))


def kwat(M):
    w = math.sqrt(max(0., 1 + M[0, 0] + M[1, 1] + M[2, 2])) / 2
    if w > 1e-4: return np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1], 4 * w * w]) / (4 * w)
    i = int(np.argmax(np.diag(M))); q = np.zeros(4); q[i] = 1.; j, k = (i + 1) % 3, (i + 2) % 3; q[j], q[k] = M[j, i] / 2, M[k, i] / 2; return q / np.linalg.norm(q)


def maak(X, R, onder=(0, 0, -1), kop="kop", naam="stuk", caps=(), **spier):
    """onder: welke kant de binnenkant van de krul is, ongeveer dwars op de keten. caps: dicts met bot, a, b, r, vanaf in de ruimte van dat bot. Het bot `kop` staat in rust op de oorsprong zonder draaiing."""
    S = {**SPIER, **spier}; X, R = np.asarray(X, float), np.asarray(R, float); N = len(X) - 1; D = np.diff(X, axis=0); L = np.linalg.norm(D, axis=1); Y = D / L[:, None]; z = -np.asarray(onder, float); Q, vorig = [], np.eye(3)
    for y in Y: z = z - y * (z @ y); z /= np.linalg.norm(z); M = np.stack([np.cross(y, z), y, z], 1); Q.append(kwat(vorig.T @ M)); vorig = M
    u, un = (np.arange(N) + .5) / N, np.arange(N + 1) / N; lp = lambda k, t: S[k][0] + (S[k][1] - S[k][0]) * t; rs = (R[1:] + R[:-1]) / 2; gk = 1.6 - 1.2 * u; gp = u ** 3; rx = np.array([0.] + [2 * math.atan2(q[0], q[3]) for q in Q[1:]]); rx = (rx + np.pi) % (2 * np.pi) - np.pi; rb, ho = np.zeros(N), 0.
    for i in range(N - 1, -1, -1): rb[i] = min(L[i] / (1.35 * rs[i] + ho / math.pi * rs[i]), S["buig_max"] * L[i] / rs[i]); ho += rb[i]
    l = lambda a: np.asarray(a).round(6).tolist(); leeg = {k: [] for k in ("vingerbotten", "FM", "FR0", "FL", "FD", "FG", "FZ", "FS", "FA")}
    return dict(N=N, kop=kop, P0=l(X[0]), L0=l(L), QR=l(Q), R=l(R), rx=l(rs), rz=l(rs), GK=l(gk / gk.sum()), GP=l(gp / gp.sum()), TAU=l(lp("reactie", u)), STIJF=l(lp("stijf", u)), DEMP=l(lp("demping", un)), LOS=l(lp("los", un)), DW=l(lp("aandeel", u)), MAXB=l(np.maximum(S["buig_max"] * L / rs, np.abs(rx) + .03)), RB=l(rb + rx), RX=l(rx), rek=list(S["rek"]), caps=list(caps), botten=[f"{naam}_{i + 1:02d}" for i in range(N)], vingers={}, rustknopen=l(X), **leeg)
