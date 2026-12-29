"""Van afstandsveld naar huid van vierhoeken. Algemene versie van tools/mammoet/bouw.py en veld.py; weet niets van een dier.

Een vorm is een klasse in een los bestand zonder bpy, want losse processen laden hem opnieuw:
    class Vorm:
        def __call__(self, p): ...       p = (x, y, z) arrays -> afstand, negatief is binnen (bouwstenen: tools/mammoet/sdf.py)
        def plooien(self, P): ...        optioneel: verplaatsing langs de normaal per punt (zie tools/mammoet/plooi.py)
        def scheef(self, V): ...         optioneel: kleine asymmetrie als laatste stap

    V, F, recht = vormbouw.huid(dict(paden=[map], klasse="bestand:Vorm", args=()), maas=1.3, laag=(..), hoog=(..))

Alles staat in de eenheid van de vorm. 'eenheid' zegt hoe groot een typisch huidpunt is: 1 bij beeldpunten van 7 mm, .007 bij meters.
"""
import multiprocessing as mp, sys, time
from pathlib import Path
import numpy as np
from genesis import _werker as W
B = 8


def werkers(vorm, n=6):
    """Losse processen in plaats van threads: veel kleine numpy-stappen wachten anders op elkaar (gemeten: 111 naar 31 s)."""
    exe = next((p for p in (Path(sys.prefix) / "bin/python.exe", Path(sys.prefix) / "bin/python3", Path(sys.prefix) / "bin/python") if p.is_file()), None); ctx = mp.get_context("spawn")
    if exe: ctx.set_executable(str(exe))
    hoofd = sys.modules["__main__"]; oud = hoofd.__dict__.pop("__file__", None)
    try: return ctx.Pool(n, W.start, ([str(p) for p in vorm.get("paden", ())], vorm["klasse"], tuple(vorm.get("args", ()))))
    finally:
        if oud: hoofd.__file__ = oud


def rasteras(lo, hi, h, dicht=None):
    """Rasterlijnen; dicht(plek) maakt ze plaatselijk fijner (<1) of grover (>1)."""
    p = [lo]
    while p[-1] < hi or len(p) % B: p.append(p[-1] + h * (dicht(p[-1]) if dicht else 1.))
    return np.array(p)


def veld(pool, as_, eenheid=1.):
    """Rekent alleen blokken rond het oppervlak uit. De rest krijgt een teken."""
    u = eenheid; n = np.array([len(a) for a in as_]); nb = n // B; D = np.empty(n, np.float32); idx = np.stack(np.meshgrid(*map(np.arange, nb), indexing="ij"), -1).reshape(-1, 3)
    blok = [a.reshape(-1, B) for a in as_]; m_, r_ = [b.mean(1) for b in blok], [np.ptp(b, axis=1) / 2 + .8 * u for b in blok]; mid = np.stack([m_[i][idx[:, i]] for i in range(3)], -1); half = np.sqrt(sum(r_[i][idx[:, i]] ** 2 for i in range(3)))
    orde = np.lexsort(((idx % 4) @ [16, 4, 1], idx[:, 1] // 4, idx[:, 2] // 4, idx[:, 0] // 4)); idx, mid, half = idx[orde], mid[orde], half[orde]
    c = np.concatenate(pool.map(W.afstand, [mid[i:i + 2048] for i in range(0, len(mid), 2048)], 1)); actief = np.abs(c) < half * 1.15 + 1.5 * u; lok = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
    for (i, j, k), v in zip(idx[~actief], np.where(c < 0, -5. * u, 5. * u)[~actief]): D[i*B:i*B+B, j*B:j*B+B, k*B:k*B+B] = v
    A = idx[actief]; delen = [A[i:i + 48] for i in range(0, len(A), 48)]
    def punten(blk): I = (blk[:, None] * B + lok[None]).reshape(-1, 3); return np.stack([as_[i][I[:, i]] for i in range(3)], -1)
    for blk, w in zip(delen, pool.imap(W.afstand, map(punten, delen))):
        for (i, j, k), q in zip(blk, np.clip(w, -5 * u, 5 * u).reshape(len(blk), B, B, B)): D[i*B:i*B+B, j*B:j*B+B, k*B:k*B+B] = q
    return D


def normalen(pool, P, eenheid=1.):
    u = 24 * eenheid; orde = np.argsort(P[:, 0] // u * 1e6 + P[:, 2] // u * 1e3 + P[:, 1] // u); r = pool.map(W.helling, [(P[orde[i:i + 6000]], .35 * eenheid) for i in range(0, len(P), 6000)], 1); G, d = np.empty_like(P), np.empty(len(P)); G[orde], d[orde] = np.concatenate([a for a, _ in r]), np.concatenate([b for _, b in r]); return G, d


def leg_op(pool, V, eenheid=1., keer=1):
    """Newton: punten terug op het oppervlak, hoogstens een eenheid per stap. Ook bruikbaar om een ringennet op de vorm te leggen."""
    for _ in range(keer): G, d = normalen(pool, V, eenheid); V = V - (np.clip(d, -eenheid, eenheid) / np.maximum((G ** 2).sum(1), .25))[:, None] * G
    return V, G


def grootste_deel(V, F):
    lab = np.arange(len(V))
    while True:
        m = lab[F].min(1); nieuw = lab.copy()
        for c in range(4): np.minimum.at(nieuw, F[:, c], m)
        nieuw = nieuw[nieuw]
        if (nieuw == lab).all(): break
        lab = nieuw
    houd = lab == np.bincount(lab).argmax(); kaart = np.cumsum(houd) - 1; return V[houd], kaart[F[houd[F].all(1)]]


def huid(vorm, maas, laag, hoog, dicht=(None, None, None), eenheid=1., grond=None, plooien=True, n=6, melding=print):
    """Geeft (V, F, recht): punten, vierhoeken, en de punten voor de asymmetrie (handig om maskers op te bepalen)."""
    import openvdb as vdb
    u = float(eenheid); t0 = time.time(); as_ = [rasteras(laag[i], hoog[i], maas, dicht[i]) for i in range(3)]
    with werkers(vorm, n) as pool:
        D = veld(pool, as_, u); t1 = time.time(); g = vdb.FloatGrid(5.0 * u); g.copyFromArray(D); V, F = g.convertToQuads(0.0); V, F = np.stack([np.interp(V[:, i], np.arange(len(as_[i])), as_[i]) for i in range(3)], -1), F.astype(np.int64)
        if not len(F): raise ValueError("geen oppervlak gevonden: controleer laag, hoog en het teken van het afstandsveld")
        V, F = grootste_deel(V, F); E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); gr = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)[:, None]
        def gem(w): s = np.zeros_like(w); np.add.at(s, E[:, 0], w[E[:, 1]]); np.add.at(s, E[:, 1], w[E[:, 0]]); return s / gr
        for _ in range(4): V, G = leg_op(pool, V + .5 * (gem(V) - V), u)
        V, G = leg_op(pool, V, u)
    sys.path[:0] = [str(p) for p in vorm.get("paden", ())]
    try: import importlib; mod, kl = vorm["klasse"].split(":"); m = getattr(importlib.import_module(mod), kl)(*vorm.get("args", ()))
    finally: del sys.path[:len(vorm.get("paden", ()))]
    if plooien and hasattr(m, "plooien"): V = V + G / np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None] * m.plooien(V)[:, None]
    V = V + .22 * (gem(V) - V)
    if grond is not None: V[:, 2] = np.maximum(V[:, 2], grond)
    melding("HUID %d punten, veld %.0f s, totaal %.0f s" % (len(V), t1 - t0, time.time() - t0)); return (m.scheef(V) if hasattr(m, "scheef") else V.copy()), F, V


def veeg(pad, n=40, groei=None):
    """Ringen langs een pad (x, y, z, straal, straal) zonder verdraaiing: tand, hoorn, staart, stengel. groei(t, hoeken) geeft oneffenheid."""
    P, R = pad[:, :3], pad[:, 3:5]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], [0, 1, 0])
    if np.linalg.norm(u) < 1e-6: u = np.cross(T[0], [1, 0, 0])
    u /= np.linalg.norm(u); V, F = [], []; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for i in range(len(P)):
        u = u - (u @ T[i]) * T[i]; u /= np.linalg.norm(u); w = np.cross(T[i], u); r = np.ones(n) if groei is None else groei(i / (len(P) - 1), a); V.append(P[i] + (np.cos(a) * r)[:, None] * u * R[i, 0] + (np.sin(a) * r)[:, None] * w * R[i, 1])
        if i: F += [[(i-1)*n+j, (i-1)*n+(j+1)%n, i*n+(j+1)%n, i*n+j] for j in range(n)]
    return np.concatenate(V), F + [list(range(n))[::-1], [(len(P) - 1) * n + j for j in range(n)]]
