"""Het ringennet van de mammoet: een rechterhelft van alleen vierkanten, daarna gespiegeld.

Grondvorm is een buis van bil tot slurfpunt: ring i loopt rond het lijf, kolom j van ruglijn (0) naar buiklijn (N).
Een poot, oor, oog of slagtandkas is een aftakking: haal een rechthoek uit de buis en laat ringen beginnen op de rand.
Zo ontstaan polen alleen op de vier hoeken van zo'n rechthoek, dus waar jij ze kiest: buiten het gewricht.
Eenheid is het beeldpunt van blad 01, net als in tools/mammoet.
"""
import sys, time
import numpy as np
from doel import buis, Doel, Rekenaar, M, Z, naar_vlak, smooth, spline

N = 24
# ring: ruglijn (px, py), buiklijn (px, py), eindring. Tussenliggende ringen worden verdeeld.
RUG = [(0, 826, 124, 812, 262), (1, 811, 109, 806, 272), (8, 700, 67, 700, 322), (15, 574, 18, 572, 291), (22, 444, 24.5, 448, 263),
       (23, 427, 25.3, 426, 250), (24, 411, 26, 411, 230), (25, 398, 24, 399, 209), (26, 387, 15, 386, 200), (27, 376, 8.5, 373, 197),
       (28, 366, 6.2, 361, 199), (29, 356, 6.5, 350, 204), (30, 346, 9, 340, 210), (31, 337, 13.5, 338, 211.5), (32, 329, 20.5, 328, 218),
       (33, 322, 32, 318.5, 219), (34, 316, 42, 312.6, 207.5), (35, 309, 54, 314, 176), (36, 299, 64, 316, 144.5), (37, 288, 76, 309, 165),
       (38, 278, 92, 306, 178), (39, 268, 111, 303, 190), (40, 259, 133, 300.5, 201), (41, 251, 157, 298.5, 211), (42, 244.5, 181, 296, 222)]
VOOR = (15, 22, 16, 23); ACHTER = (1, 8, 16, 23); OOR = (25, 27, 6, 12); OOG = (30, 34, 7, 11); KAS = (33, 38, 13, 18); MOND = (34, 36, 19, 24)
VOORRINGEN = [300, 317, 333, 347, 359, 369, 379, 389, 399, 409, 419, 428, 436, 443, 449, 454]
ACHTERRINGEN = [322, 335, 347, 359, 370, 380, 389, 398, 407, 416, 425, 433, 441, 448, 454]


class Net:
    def __init__(s): s.P, s.F, s.vast, s.vlak, s.plooi, s.groep = [], [], [], [], [], {}

    def punt(s, p, vast=False, vlak=1.0, plooi=1.0):
        """vlak: volgt het de sculpt (1) of blijft het liggen (0). plooi: krijgt het huidplooien."""
        s.P.append(np.array(p, float)); s.vast.append(vast); s.vlak.append(vlak); s.plooi.append(plooi); return len(s.P) - 1

    def rij(s, Q, **k): return [s.punt(q, **k) for q in Q]

    def band(s, A, B, dicht):
        n = len(A)
        for i in range(n if dicht else n - 1): s.F.append([A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]])

    def noem(s, naam, ids): s.groep.setdefault(naam, []).extend(ids)

    def rooster(s, G):
        for i in range(len(G) - 1):
            for j in range(len(G[0]) - 1): s.F.append([G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]])


def rand(G, i0, i1, j0, j1):
    """Rand van een uitsparing: achter-boven, naar voren, omlaag, terug. Raakt hij de middenlijn, dan is het een open keten."""
    if j1 == N: return [G[i0][j] for j in range(j1, j0 - 1, -1)] + [G[i][j0] for i in range(i0 + 1, i1 + 1)] + [G[i1][j] for j in range(j0 + 1, j1 + 1)]
    return [G[i][j0] for i in range(i0, i1)] + [G[i1][j] for j in range(j0, j1)] + [G[i][j1] for i in range(i1, i0, -1)] + [G[i0][j] for j in range(j1, j0, -1)]


def deksel(net, ring, a, b, Q=None, open_=False, duw=None, **k):
    """Sluit een ring van 2(a+b) punten met een rooster van a bij b. Q(u, v) geeft de plaats, anders een gladde vulling."""
    G = [[None] * (b + 1) for _ in range(a + 1)]; R = [net.P[i] for i in ring]
    if open_: paden = [(0, j) for j in range(b, -1, -1)] + [(i, 0) for i in range(1, a + 1)] + [(a, j) for j in range(1, b + 1)]
    else: paden = [(i, 0) for i in range(a)] + [(a, j) for j in range(b)] + [(i, b) for i in range(a, 0, -1)] + [(0, j) for j in range(b, 0, -1)]
    for (i, j), v in zip(paden, ring): G[i][j] = v
    p = lambda i, j: net.P[G[i][j]]
    nieuw = []
    for i in range(1, a):
        for j in range(b + 1):
            if G[i][j] is not None: continue
            u, v = i / a, j / b
            if Q is not None: q = Q(u, v)
            elif open_: q = (1 - u) * p(0, j) + u * p(a, j)
            else: q = ((1 - u) * p(0, j) + u * p(a, j) + (1 - v) * p(i, 0) + v * p(i, b)) - ((1-u)*(1-v)*p(0, 0) + u*(1-v)*p(a, 0) + (1-u)*v*p(0, b) + u*v*p(a, b))
            if duw is not None: q = q + np.asarray(duw)
            G[i][j] = net.punt(q, **k); nieuw.append(G[i][j])
    net.rooster(G); return G, nieuw


def uitlijnen(net, basis, Q):
    """Draai een nieuwe gesloten ring zo dat hij het minst verdraait ten opzichte van de vorige."""
    A = np.array([net.P[i] for i in basis]); A = A - A.mean(0); B = Q - Q.mean(0)
    k = min(((np.sum((A - np.roll(B[::r], s, 0)) ** 2), r, s) for r in (1, -1) for s in range(len(Q))))
    return k[1], k[2]


def bouw(m, melding=print):
    n = Net(); K = np.array(RUG, float); tel = np.arange(43)
    T, B = [np.stack([np.interp(tel, K[:, 0], K[:, c]) for c in cc], -1) for cc in ((1, 2), (3, 4))]
    # ---- slurfringen loodrecht op de as, dichter opeen naar de punt
    as_ = spline([(x, Z(y), r, q) for x, y, r, q in M.SLURF], 24); L = np.r_[0, np.cumsum(np.hypot(*np.diff(as_[:, :2], axis=0).T))]
    s0 = L[np.argmin(np.abs(as_[:, 1] - Z(226)))]; s1 = L[-1] - 5; st = [s0]
    while st[-1] < s1: st.append(st[-1] + np.interp(st[-1], [s0, s0 + 55, s1], [13, 7, 4.2]))
    st = s0 + (np.array(st) - s0) * (s1 - s0) / (st[-1] - s0)
    lin = lambda s: np.array([np.interp(s, L, as_[:, c]) for c in range(4)])
    G = []
    hoek = np.linspace(0, np.pi, N + 1)
    for t, b in zip(T, B):
        half = np.interp((t[0] + b[0]) / 2, [240, 300, 330, 400, 440, 520, 650, 780, 812, 830], [36, 42, 50, 62, 90, 116, 130, 98, 84, 66]) * 1.03
        c = (t + b) / 2; r = (t - b) / 2
        Q = [(c[0] + np.cos(h) * r[0], half * np.sin(h) ** .85, Z(c[1] + np.cos(h) * r[1])) for h in hoek]
        G.append(n.rij(Q))
    for s in st:
        c, e = lin(s), lin(min(s + 2, L[-1])) - lin(max(s - 2, 0)); e = e[:2] / np.hypot(*e[:2]); v = np.array([e[1], -e[0]])      # v wijst naar de voorkant
        if s == st[0]: v = v * (1 if v[0] < 0 else -1); vorig = v
        v = v * (1 if v @ vorig > 0 else -1); vorig = v
        G.append(n.rij([(c[0] + v[0] * c[2] * np.cos(h), c[3] * np.sin(h), c[1] + v[1] * c[2] * np.cos(h)) for h in hoek], vast=s < st[-4]))   # laatste ringen vrij: die maken plaats voor vinger en duim
    I = len(G) - 1
    gat = np.zeros((I, N), bool)
    for a, b, c, d in (VOOR, ACHTER, OOR, OOG, KAS, MOND): gat[a:b, c:d] = True
    for i in range(I):
        for j in range(N):
            if not gat[i, j]: n.F.append([G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]])
    n.G = G; n.noem("slurf", [v for r in G[43:] for v in r])
    los = {id_ for a, b, c, d in (VOOR, ACHTER, OOR, OOG, KAS, MOND) for i in range(a + 1, b) for j in range(c + 1, d + (d == N)) for id_ in [G[i][j]]}
    zet = lambda ids, Q, vast=True: [n.P.__setitem__(i, np.array(q, float)) or n.vast.__setitem__(i, vast) for i, q in zip(ids, Q)]

    # ---- poten
    for naam, vak, niveaus, tabel in (("voor", VOOR, VOORRINGEN, M.VOORPOOT), ("achter", ACHTER, ACHTERRINGEN, M.ACHTERPOOT)):
        R0 = rand(G, *vak); k = len(R0); t = np.array(tabel, float); f = 2 * np.pi * (np.arange(k) - (vak[1] - vak[0]) / 2) / k
        ringen = []
        for py in niveaus:
            v, a, bu, bi = [np.interp(py, t[:, 0], t[:, c]) for c in (1, 2, 3, 4)]
            sch = float(m._schuif(np.float64(Z(py)), 1, naam))
            Q = np.stack([(v + a) / 2 + sch - (a - v) / 2 * np.sin(f), (bu + bi) / 2 + (bu - bi) / 2 * np.cos(f), np.full(k, Z(py))], -1); ringen.append(Q)
        tussen = 4; vorige = R0; A = np.array([n.P[i] for i in R0]); alle = []
        for q in range(1, tussen + 1):                            # schouder en heup: vrij, worden straks glad verdeeld
            w = q / (tussen + 1); r = n.rij(A * (1 - w) + ringen[0] * w); n.band(vorige, r, True); vorige = r; alle.append(r)
        for Q in ringen: r = n.rij(Q, vast=True); n.band(vorige, r, True); vorige = r; alle.append(r)
        c = ringen[-1].mean(0)
        for sch, z in ((.955, .6), (.84, 0)):                     # zoolrand rond de hoek, dan een ring op de zool
            r = n.rij([(c[0] + (p[0] - c[0]) * sch, c[1] + (p[1] - c[1]) * sch, z) for p in ringen[-1]], vast=True, plooi=.0); n.band(vorige, r, True); vorige = r; alle.append(r)
        _, nieuw = deksel(n, vorige, vak[1] - vak[0], vak[3] - vak[2], vast=True, plooi=0.0)
        n.noem("poot_" + naam, [v for r in alle for v in r] + nieuw); n.noem("zool", nieuw + vorige)
        n.__dict__["ringen_" + naam] = alle

    # ---- oor: plat zakje, voorkant en achterkant met een rand ertussen
    hoeken = lambda a, h, nn: _oor_wereld(a, h, nn)
    vast_a = np.array([(17, 26), (17, 16.5), (15.5, 5), (16.5, -6), (18.5, -16.5), (18, -28), (15.5, -40)], float)
    vrij = np.array([(29.5, 25.6), (40.6, 18), (45.7, 8.5), (44, -1.5), (38.4, -13), (32.2, -24), (23.5, -37.5)], float)
    R0 = rand(G, *OOR); vorige = R0; alle = []
    def oorring(w, dik, uit=1.2):
        P2 = vast_a * (1 - w) + vrij * w; mid0, mid1 = P2[0] + (0, uit), P2[-1] - (0, uit)
        # het oor staat 45 graden op de kop: aan de achterkant komt de schelp verder naar buiten uit de huid dan aan de voorkant
        sch = min(1, max(0, 1 - w / .55)); kant = lambda p, t: hoeken(p[0] - t * dik * sch, p[1], t * (dik if dik > 0 else _oorschelp(*p)[1]))
        q = [kant(P2[0], -1), hoeken(*mid0, 0)] + [kant(p, 1) for p in P2] + [hoeken(*mid1, 0)] + [kant(p, -1) for p in P2[:0:-1]]
        return np.array(q)
    zet(R0, oorring(-.12, 7, 5), vast=False); n.oorringen = [R0]
    for w in (.12, .3, .48, .65, .8, .91): r = n.rij(oorring(w, 4.2 if w < .3 else 3.4 if w < .48 else 2.4), vast=True, plooi=.2); n.band(vorige, r, True); vorige = r; alle += r; n.oorringen.append(r)
    G2 = [[None] * 7 for _ in range(3)]
    for (i, j), v in zip([(0, 0), (1, 0)] + [(2, j) for j in range(6)] + [(2, 6), (1, 6)] + [(0, j) for j in range(6, 0, -1)], vorige): G2[i][j] = v
    for j in range(1, 6): G2[1][j] = n.punt(hoeken(*(vrij[j]), 0), vast=True, plooi=.2); alle.append(G2[1][j])
    n.rooster(G2); n.noem("oor", alle); n.oorrand = G2[1]

    # ---- oog: ringen evenwijdig aan de ooglidspleet, naar binnen om de oogbol heen
    ox, oy, ol, r_ = M.OOG; a = np.radians(-13); R0 = rand(G, *OOG); f = np.pi / 4 + 2 * np.pi * np.arange(16) / 16
    def spleet(o):
        b = np.cos(f); w = np.where(np.sin(f) > 0, r_ * .56 * (1 - np.abs(b) ** 2.3), -r_ * .40 * (1 - np.abs(b) ** 1.9)); u = r_ * 1.18 * b
        u, w = u + o * np.cos(f), w + o * np.sin(f)
        return np.stack([ox + np.cos(a) * u - np.sin(a) * w, np.zeros(16), Z(oy) + np.sin(a) * u + np.cos(a) * w], -1)
    def buitenkant(Q):
        Q = Q.copy(); Q[:, 1] = ol + 28
        for _ in range(60):
            d = np.clip(m(tuple(Q.T)), -2, 3); Q[:, 1] -= d * .8
            if np.abs(d).max() < .004: break
        return Q
    zet(R0, buitenkant(spleet(10.6)), vast=False); vorige = R0; alle = []; leden = []
    bol = lambda Q, extra: np.sqrt(np.maximum((r_ + extra) ** 2 - (Q[:, 0] - ox) ** 2 - (Q[:, 2] - Z(oy)) ** 2, .0))
    rimQ = buitenkant(spleet(.35))
    lagen = [(buitenkant(spleet(o)), 1.0) for o in (8.2, 6.2, 4.4, 2.8, 1.3)]
    q = rimQ.copy(); q[:, 1] -= .35; lagen.append((q, 0.0))
    q = spleet(-.12); y = ol + bol(q, .3); q[:, 1] = np.maximum(y, rimQ[:, 1] - 4.2); lagen.append((q, 0.0))      # binnenrand rust op de oogbol
    for o, dy in ((1.0, .3), (2.2, .45)): q = spleet(o); y = ol + bol(q, dy + .2); q[:, 1] = np.minimum(np.maximum(y, ol - 1.0), rimQ[:, 1] - 2.0 - o); lagen.append((q, 0.0))
    for sch, y in ((r_ + 1.9, ol - 1.6), (r_ + .6, ol - 5.0)):
        lagen.append((np.stack([ox + sch * np.cos(f + a), np.full(16, y), Z(oy) + sch * np.sin(f + a)], -1), 0.0))
    for k, (Q, vl) in enumerate(lagen):
        r = n.rij(Q, vast=True, vlak=vl, plooi=vl); n.band(vorige, r, True); vorige = r; alle += r
        if k < 9: leden.append(r)
    deksel(n, vorige, 4, 4, vast=True, vlak=0.0, plooi=0.0); n.noem("ooglid", alle); n.ooglid = leden; n.oogrand = R0

    # ---- slagtandkas: huid loopt dun uit op het ivoor, daarna een binnenkoker om de tand
    tp = spline([(x, l, Z(y), r) for x, y, l, r in M.SLAGTAND], 14); Lt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(tp[:, :3], axis=0), axis=1))]
    pt = lambda s: np.array([np.interp(s, Lt, tp[:, c]) for c in range(4)]) if s >= 0 else np.r_[tp[0, :3] + (tp[1, :3] - tp[0, :3]) / np.linalg.norm(tp[1, :3] - tp[0, :3]) * s, tp[0, 3]]
    av, bv = np.array([315., 40, Z(160)]), np.array([279., 60, Z(233)]); tt = (bv - av) / np.linalg.norm(bv - av); e1 = np.array([0, 1., 0]); e1 -= (e1 @ tt) * tt; e1 /= np.linalg.norm(e1); e2 = np.cross(tt, e1)
    s_nul = Lt[np.argmin(np.linalg.norm(tp[:, :3] - av, axis=1))]; ph = 2 * np.pi * np.arange(20) / 20
    rnd = 34 + 3.4 * np.sin(ph + .6) + 1.4 * np.sin(2 * ph + 1.9) + .5 * np.sin(5 * ph)
    schuif = np.zeros(20)
    def kasring(ds, extra):
        if np.ndim(ds) == 0 and -17.5 <= ds and extra > .15:
            laag = -17.5 + schuif; hoog = np.maximum(-.25, laag + 7.5); ds = np.maximum(ds, laag + (ds + 17.5) / 17.25 * (hoog - laag)) + rnd
        q = []
        for p, s in zip(ph, s_nul + (rnd if np.ndim(ds) == 0 else 0) + ds):
            c = pt(s); t = pt(s + 1)[:3] - pt(s - 1)[:3]; t /= np.linalg.norm(t); a1 = e1 - (e1 @ t) * t; a1 /= np.linalg.norm(a1); a2 = np.cross(t, a1)
            R_ = a1 * np.cos(p) + a2 * np.sin(p); q.append(np.r_[c[:3], R_, t, c[3]])
        q = np.array(q); c, R_, t, r = q[:, :3], q[:, 3:6], q[:, 6:9], q[:, 9:]
        ruim = buis(tuple((c + R_ * r).T), m.slurf)[:, None]
        # aan de slurfkant is nauwelijks ruimte: de huid blijft dun en loopt via een vlies over op de slurf
        P = c + R_ * (r + (np.minimum(extra, np.maximum(.8 * ruim, .3)) if extra > .6 else extra))
        return P, t, ruim[:, 0]
    P, t, ruim = kasring(-17.5, 5.0); huid_ = lambda P: m(tuple(P.T))
    for _ in range(24):
        k = (ruim < 9) & (huid_(P) < -.15)
        if not k.any(): break
        P += t * .8 * k[:, None]; schuif += .8 * k
    schuif[:] = np.maximum(schuif, (np.roll(schuif, 1) + 2 * schuif + np.roll(schuif, -1)) / 4); kasring_ = kasring; kasring = lambda ds, ex: kasring_(ds, ex)[0]
    R0 = rand(G, *KAS); eerste = kasring(-15, 5.0); ri, sc = uitlijnen(n, R0, eerste); draai = lambda Q: np.roll(Q[::ri], sc, 0)
    vorige = R0; A = np.array([n.P[i] for i in R0]); alle = []; huidring = []
    r = n.rij(A * .5 + draai(kasring(-24, 6)) * .5); n.band(vorige, r, True); vorige = r; huidring.append(r)
    for ds, ex, vl in ((-17.5, 5.0, 1), (-11.5, 4.0, 1), (-7, 2.9, .5), (-3.8, 1.9, 0), (-1.5, 1.05, 0), (-.25, .5, 0), (-.5, .12, 0)):
        r = n.rij(draai(kasring(ds, ex)), vast=True, vlak=vl, plooi=min(1, vl + .5 * (ds < -3))); n.band(vorige, r, True); vorige = r; huidring.append(r)
    for ds in (-5, -14, -28): r = n.rij(draai(kasring(ds, .15)), vast=True, vlak=0, plooi=0); n.band(vorige, r, True); vorige = r; alle += r
    for vaste in (-12, -30): r = n.rij(draai(kasring(np.full(20, float(vaste)), .15)), vast=True, vlak=0, plooi=0); n.band(vorige, r, True); vorige = r; alle += r
    r = n.rij(draai(kasring(np.full(20, -s_nul - 1.5), -2.0)), vast=True, vlak=0, plooi=0); n.band(vorige, r, True)
    deksel(n, r, 5, 5, vast=True, vlak=0, plooi=0); n.noem("kas", [v for q in huidring for v in q] + alle); n.kas = huidring; n.kasringen = [R0] + huidring; n.kasrand = R0

    # ---- mond: lippen, wangen en een gesloten mondholte
    lip = [(312.6, 207.5, 0), (315.5, 202.5, 7), (321, 194, 12.5), (328, 184, 17), (334, 174.5, 20.5), (339, 167.5, 23), (340.5, 163, 24), (338.5, 158.5, 23.5), (333, 153, 20), (327, 149, 15.5), (321.5, 146, 10.5), (317.5, 145, 5), (316, 144.5, 0)]
    R0 = rand(G, *MOND); zet(R0, [(x, y, Z(p)) for x, p, y in lip]); vorige = R0; LQ = np.array([(x, y, Z(p)) for x, p, y in lip]); alle = []
    # kin: twee ringen evenwijdig aan de onderlip, vast. Vrije punten zouden hier over de lip heen kruipen.
    for i, Q in ((33, [(339, 26, 175), (336, 23, 184), (330, 18.5, 195), (324, 12.5, 207), (318, 6.5, 216), (316.5, 0, 217.5)]),
                 (32, [(346, 29, 176), (343, 25, 186), (338, 20, 197), (332, 14.5, 208), (327.5, 8, 217), (326, 0, 219)])):
        zet([G[i][j] for j in range(19, 25)], [(x, y, Z(p)) for x, y, p in Q])
    # per ring: onderkant, mondhoek en bovenkant (px, py), halve breedte. Eerst over de lip heen, dan de holte in.
    for (lx, lp), (sx, sp), hb, (ux, up) in (((319, 194), (342, 163.5), 22.5, (324, 143)), ((332, 181), (348, 161), 20.5, (337, 146.5)), ((348, 175.5), (357, 159, ), 18.5, (350, 148.5)),
                                             ((362, 171), (366, 157), 17.5, (363, 147)), ((374, 162), (376, 154), 12.5, (374, 148.5))):
        Q = []
        for h in np.linspace(-np.pi / 2, np.pi / 2, 13):
            w = abs(np.sin(h)) ** 1.3; ex, ep = (lx, lp) if h < 0 else (ux, up); Q.append((sx + (ex - sx) * w, hb * np.cos(h), Z(sp + (ep - sp) * w)))
        r = n.rij(Q, vast=True, plooi=0.0); n.band(vorige, r, False); vorige = r; alle += r
    _, nieuw = deksel(n, vorige, 2, 5, open_=True, vast=True, plooi=0.0); n.noem("mond", alle + nieuw); n.lippen = R0

    # ---- achterste: rooster over de bil, met de staart als aftakking
    Gb, nieuw = deksel(n, [G[0][j] for j in range(N + 1)], 12, 6, open_=True)   # volgorde: middenlijn boven, opzij, middenlijn onder
    # rijen 0..12 van boven naar beneden, kolom b=6 is de middenlijn
    _tak(n, Gb, (1, 4, 4, 6), "staart", _staartringen(m), 3, 2)
    # ---- slurfpunt: vinger, duim en twee neusgaten in het eindrooster
    Gp, nieuw = deksel(n, [G[I][j] for j in range(N + 1)], 12, 6, open_=True); n.noem("slurf", nieuw)
    _tak(n, Gp, (1, 4, 2, 6), "slurf", _puntringen(m.vinger, (.44, .57, .7, .82, .93, 1.03), +1), 3, 4)
    _tak(n, Gp, (9, 11, 1, 6), "slurf", _puntringen(m.duim, (.5, .7, .88, 1.04), +1), 2, 5)
    _neusgat(n, m, Gp, (5, 8, 3, 5))
    # uitgespaarde hoofdpunten opruimen
    gebruikt = np.unique(np.array(n.F)); nr = -np.ones(len(n.P), int); nr[gebruikt] = np.arange(len(gebruikt))
    n.P = np.array(n.P)[gebruikt]; n.F = orienteer(nr[np.array(n.F)]); n.vast = np.array(n.vast)[gebruikt]; n.vlak = np.array(n.vlak, float)[gebruikt]; n.plooi = np.array(n.plooi, float)[gebruikt]
    n.groep = {k: np.unique(nr[[i for i in v if nr[i] >= 0]]) for k, v in n.groep.items()}
    n.pootringen = [[nr[r] for r in n.__dict__["ringen_" + w][4:-2]] for w in ("voor", "achter")]
    n.nr = nr; n.midden = np.abs(n.P[:, 1]) < 1e-6
    return n


def _oorschelp(a, h):
    """Middenvlak en halve dikte van de oorschelp van v005 (zelfde formules als Mammoet.oor)."""
    from vorm import pchip
    a, h = np.atleast_1d(np.asarray(a, float)), np.atleast_1d(np.asarray(h, float)); t = np.clip((h + 43) / 71, 0, 1)
    lo = pchip([0, .15, .3, .6, .85, 1], [13, 11, 9, 6, 6, 10], t); hi = pchip([0, .07, .2, .42, .68, .88, 1], [17, 24, 30, 39, 46, 41, 24], t) + np.sin(h * .15 + 1)
    rand_ = np.maximum(np.abs(a - (lo + hi) / 2) - np.maximum((hi - lo) / 2, .8), np.abs(h + 7.5) - 35.5) * .85; vrij = smooth(a, 8, 18)
    kom = 4.5 * np.clip((a - 17) / 20, -1, 1.3) ** 2 - 1.5 + .9 * np.sin(h * .13 + a * .06); krul = 3.4 * vrij * smooth(rand_, -11, 1) * smooth(h, -36, 8)
    richel = 1.5 * np.exp(-((rand_ + 11.5) / 2.6) ** 2) * smooth(h, -26, -8); schelp = -2.6 * np.exp(-(((a - 8) / 7) ** 2 + ((h - 4) / 12) ** 2))
    return (kom + krul + richel + schelp)[0], (1.55 + 2.6 * (1 - smooth(a, 2, 20)) + 1.15 * vrij * np.exp(-((rand_ + 2.2) / 2.0) ** 2))[0]


def _oor_wereld(a, h, nn):
    """nn: afstand tot het middenvlak van de schelp."""
    s, g, q = _oorstand(0); nn = nn + _oorschelp(a, h)[0]; a0, dz = np.cos(q) * a + np.sin(q) * h, -np.sin(q) * a + np.cos(q) * h
    return np.array([383 + s * (a0 * np.cos(g) - nn * np.sin(g)), 50 + s * (a0 * np.sin(g) + nn * np.cos(g)), Z(83) + s * dz])


def _haal(n, G, i0, i1, j0, j1):
    weg = {tuple(sorted((G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]))) for i in range(i0, i1) for j in range(j0, j1)}
    n.F = [f for f in n.F if tuple(sorted(f)) not in weg]


def _tak(n, G, vak, naam, ringen, a, b):
    """Aftakking op de middenlijn van een eindrooster: halve ringen, daarna een half deksel."""
    i0, i1, j0, j1 = vak; _haal(n, G, *vak)
    R0 = [G[i0][j] for j in range(j1, j0 - 1, -1)] + [G[i][j0] for i in range(i0 + 1, i1 + 1)] + [G[i1][j] for j in range(j0 + 1, j1 + 1)]
    vorige = R0; alle = []
    for Q in ringen(len(R0)): r = n.rij(Q, vast=True); n.band(vorige, r, False); vorige = r; alle += r
    Q = np.array(ringen(len(R0))[-1]); W = np.array(ringen(len(R0))[-2]); e = Q.mean(0) - W.mean(0); e[1] = 0; e /= np.linalg.norm(e)
    _, nieuw = deksel(n, vorige, a, b, open_=True, vast=True, duw=e * .35 * np.ptp(Q[:, 0])); n.noem(naam, alle + nieuw)


def _langs(P, t):
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, [0, 2]], axis=0).T))]; L /= L[-1]
    return np.array([np.interp(t, L, P[:, c]) for c in range(5)])


def _halve_ring(P, t, k, kant):
    c = _langs(P, t); e = _langs(P, min(t + .02, 1)) - _langs(P, min(max(t - .02, 0), .96)); e = e[[0, 2]] / np.hypot(e[0], e[2]); v = np.array([e[1], -e[0]]) * kant
    if t > 1: c[[0, 2]] += e * c[3] * .55; c[3:] *= .72                # laatste ring op de ronding van de top
    return [(c[0] + v[0] * c[3] * np.cos(h), c[4] * np.sin(h), c[2] + v[1] * c[3] * np.cos(h)) for h in np.linspace(0, np.pi, k)]


def _puntringen(P, ts, kant): return lambda k: [_halve_ring(P, t, k, kant) for t in ts]


def _staartringen(m):
    # bovenkant van de staart kijkt naar achteren (+x)
    return lambda k: [_halve_ring(m.staart, t, k, -1) for t in (.38, .44, .51, .58, .66, .74, .82, .9, .97, 1.02)]


def _neusgat(n, m, G, vak):
    i0, i1, j0, j1 = vak; _haal(n, G, *vak)
    R0 = [G[i][j0] for i in range(i0, i1)] + [G[i1][j] for j in range(j0, j1)] + [G[i][j1] for i in range(i1, i0, -1)] + [G[i0][j] for j in range(j1, j0, -1)]
    k = len(R0); f = 2 * np.pi * np.arange(k) / k; maak = lambda sch, z: np.stack([293.8 + 3.3 * sch * np.cos(f), 3.9 + 2.5 * sch * np.sin(f), np.full(k, z)], -1)
    q = np.array([[293.8, 3.7, Z(392)]])
    for _ in range(60):
        d = np.clip(m(tuple(q.T)), -2, 2); q[:, 2] -= d * .7
        if np.abs(d).max() < .004: break
    zn = float(q[0, 2]); ri, sc = uitlijnen(n, R0, maak(1, 0)); vorige = R0; alle = []
    for sch, z in ((1.15, zn + .1), (.95, zn - 1.6), (.88, zn - 5.5), (.7, zn - 10)): r = n.rij(np.roll(maak(sch, z)[::ri], sc, 0), vast=True, plooi=0.0, vlak=0.0); n.band(vorige, r, True); vorige = r; alle += r
    _, nieuw = deksel(n, vorige, i1 - i0, j1 - j0, vast=True, vlak=0.0, plooi=0.0); n.noem("slurf", alle + nieuw)


def orienteer(F):
    """Geef alle vlakken dezelfde draairichting: buren doorlopen hun gedeelde ribbe in tegengestelde richting."""
    F = F.copy(); kant = {}
    for f, v in enumerate(F.tolist()):
        for i in range(4): kant.setdefault(frozenset((v[i], v[(i + 1) % 4])), []).append((f, v[i]))
    klaar = np.zeros(len(F), bool); om = np.zeros(len(F), bool); stapel = [0]; klaar[0] = True; L = F.tolist()
    while stapel:
        f = stapel.pop(); v = L[f]
        for i in range(4):
            for g, begin in kant[frozenset((v[i], v[(i + 1) % 4]))]:
                if klaar[g]: continue
                klaar[g] = True; om[g] = om[f] ^ (begin == v[i]); stapel.append(g)
    F[om] = F[om][:, ::-1]; return F


def buren(F, k):
    E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); return E, np.bincount(E.ravel(), minlength=k).astype(float)


def ontspan(n, rk, rondes=30, per=8, melding=print):
    """Verdeel de vrije punten gelijkmatig over het oppervlak. Vaste ringen blijven op hun plaats."""
    E, gr = buren(n.F, len(n.P)); P = n.P; vrij = ~n.vast; vl = n.vlak > .99
    P[vl], _, _ = naar_vlak(rk, P[vl], 10); P[n.midden, 1] = 0
    for r in range(rondes):
        for _ in range(per):
            s = np.zeros_like(P); np.add.at(s, E[:, 0], P[E[:, 1]]); np.add.at(s, E[:, 1], P[E[:, 0]])
            s[n.midden, 1] = 0; g = s / gr[:, None]
            # op de middenlijn telt de spiegelzijde dubbel mee
            P[vrij] += .5 * (g - P)[vrij]; P[n.midden, 1] = 0
        P[vrij], _, _ = naar_vlak(rk, P[vrij], 1)
        P[n.midden, 1] = 0
    # pootringen: punten gelijk verdelen rond de poot, elke ring blijft op zijn hoogte
    for alle in n.pootringen:
        for _ in range(6):
            for r in alle: P[r] += .5 * ((P[np.roll(r, 1)] + P[np.roll(r, -1)]) / 2 - P[r])
            q = np.concatenate(alle); P[q], _, _ = naar_vlak(rk, P[q], 2, plat=np.ones(len(q), bool))
    P[vl], _, d = naar_vlak(rk, P[vl], 4); P[n.midden, 1] = 0; P[:, 2] = np.maximum(P[:, 2], 0)
    melding("NET %d punten, %d vlakken (helft), rest %.3f" % (len(P), len(n.F), np.abs(d).max())); return n


def naden(n):
    """UV-naden als ribben: op verborgen plekken en langs de ringen, zodat elk eiland bijna plat kan liggen."""
    nr, G, uit = n.nr, n.G, set(); I = len(G) - 1; P = n.P; m_ = n.midden; F = n.F
    ribben = {tuple(sorted((v[i], v[(i + 1) % 4]))) for v in F.tolist() for i in range(4)}
    def lijn(ids, dicht=False):
        ids = [int(nr[i]) for i in ids]
        for a, b in zip(ids, ids[1:] + ids[:1] if dicht else ids[1:]):
            if a >= 0 and b >= 0 and tuple(sorted((a, b))) in ribben: uit.add(tuple(sorted((a, b))))
    def omtrek(k):                                                # rand van een groep vlakken
        tel = {}
        for v in F[k].tolist():
            for i in range(4): e = tuple(sorted((v[i], v[(i + 1) % 4]))); tel[e] = tel.get(e, 0) + 1
        uit.update(e for e, c in tel.items() if c == 1 and not (m_[e[0]] and m_[e[1]]))
    groep = lambda k: np.isin(np.arange(len(P)), n.groep[k])
    lijn([G[i][N] for i in range(I + 1)])                         # buik, keel en onderkant slurf
    lijn(G[24]); lijn(G[43]); lijn(G[I - 3])                      # hals, slurfwortel, slurfpunt
    for w, (i0, i1, _, _) in (("voor", VOOR), ("achter", ACHTER)):
        R_ = n.__dict__["ringen_" + w]; k = len(R_[0]); b = (k // 2 + (i1 - i0) // 2) % k
        lijn(R_[3], True); lijn([r[b] for r in R_[3:-1]]); lijn(R_[-2], True)      # bovenrand, binnenkant, zool
    lijn(n.oorringen[1], True); lijn([r[1] for r in n.oorringen[1:]] + n.oorrand[1:-1] + [r[9] for r in n.oorringen[:0:-1]])
    k = n.kasrand.index(G[38][18]); lijn([r[k] for r in n.kasringen]); lijn(G[38][18:])        # kas tot de middenlijn
    omtrek((n.vlak[F] < .01).all(1)); mond = groep("mond"); omtrek(mond[F].any(1) & (n.vlak[F] > .01).all(1))
    staart = groep("staart"); omtrek(staart[F].any(1)); punt_ = set(int(nr[v]) for v in G[I - 3])
    for a, b in ribben:                                           # ribben op de middenlijn
        if not (m_[a] and m_[b]): continue
        q = (P[a] + P[b]) / 2; x, z = q[0], q[2]
        if mond[a] and mond[b]: uit.add((a, b))
        elif staart[a] and staart[b] and x < np.interp(-z, [-Z(134), -Z(154), -Z(176), -Z(199), -Z(221), -Z(240)], [822, 842, 854, 862, 866, 867]): uit.add((a, b))
        elif x > 795 and z < Z(180) and not (staart[a] or staart[b]): uit.add((a, b))
    eind = np.isin(np.arange(len(P)), n.groep["slurf"]) & ~np.isin(np.arange(len(P)), [nr[v] for r in G[43:I - 2] for v in r])
    for a, b in ribben:
        if m_[a] and m_[b] and eind[a] and eind[b]: uit.add((a, b))
    return np.array(sorted(uit))


def beschermd(n):
    """Oorschelp en ooglidringen: dunne vormen die bij gladstrijken zouden krimpen."""
    k = np.zeros(len(n.P), bool); i = n.groep["oor"]; a, _, _ = _oor_lokaal(n.P[i], 0); k[i[a > 23]] = True
    i = n.groep["ooglid"]; k[i] = n.vast[i]; k[n.nr[np.array(n.ooglid[:3])].ravel()] = False; return k


def maak(rk, tussen=None):
    """Bouwt het hele net. tussen: bestand waarin de verdeelde tussenstand wordt bewaard en hergebruikt."""
    import os, pickle
    if tussen and os.path.exists(tussen): n = pickle.load(open(tussen, "rb"))
    else:
        n = ontspan(bouw(Doel()), rk)
        if tussen: pickle.dump(n, open(tussen, "wb"))
    n.P = ontwar(rk, n.P, n.F, n.vlak, n.midden, beschermd(n)); return n


def lidmaat(n):
    """Gewichten voor een boven- en onderooglid dat om de oogbol draait: vol op de lidrand, uitlopend naar buiten."""
    boven, onder = np.zeros(len(n.P)), np.zeros(len(n.P)); f = np.pi / 4 + 2 * np.pi * np.arange(16) / 16; s = np.sin(f); t = np.abs(s) ** .6
    for r, w in zip(n.ooglid, (.05, .18, .38, .62, .85, 1, 1, .9, .75)): i = n.nr[np.array(r)]; boven[i] = w * t * (s > .01); onder[i] = w * t * (s < -.01)
    return boven, onder


def oormaat(n):
    """Per punt: hoe ver hoort het bij de vrije oorschelp (0 aan de kop, 1 buiten)."""
    w = np.zeros(len(n.P)); i = n.groep["oor"]; a, _, _ = _oor_lokaal(n.P[i], 0); w[i] = smooth(a, 12, 24); return w


def _oorstand(links): return .90 * (1 - .035 * links), np.radians(45 + 4 * links), np.radians(-9 + 4 * links)


def _oor_lokaal(P, links):
    s, g, q = _oorstand(links); dx, dy, dz = ((P - [383, 50, Z(83)]) / s).T; a, nn = dx * np.cos(g) + dy * np.sin(g), -dx * np.sin(g) + dy * np.cos(g)
    return np.cos(q) * a - np.sin(q) * dz, np.sin(q) * a + np.cos(q) * dz, nn


def linkeroor(P, w):
    """v005 heeft links een iets kleiner en anders gedraaid oor. Zelfde schelp, andere stand; w laat de aanhechting zitten."""
    k = (w > 0) & (P[:, 1] < 0); Q = P.copy(); p = P[k] * [1, -1, 1]; a, h, nn = _oor_lokaal(p, 0); s, g, q = _oorstand(1)
    a0, dz = np.cos(q) * a + np.sin(q) * h, -np.sin(q) * a + np.cos(q) * h
    r = np.stack([383 + s * (a0 * np.cos(g) - nn * np.sin(g)), 50 + s * (a0 * np.sin(g) + nn * np.cos(g)), Z(83) + s * dz], -1)
    Q[k] = (p + (r - p) * w[k, None]) * [1, -1, 1]; return Q


def ontwar(rk, P, F, vlak, midden, bescherm, rondes=14, melding=print):
    """Zoek hoeken die zijn omgeklapt en trek alleen daar het net weer glad, telkens terug op het oppervlak."""
    from keur import omgeklapt
    E, gr = buren(F, len(P)); P = P.copy(); los = (vlak > .9) & ~bescherm; begin = None
    for r in range(rondes):
        slecht = omgeklapt(rk, P, F, los); aantal = int(slecht.sum())
        if begin is None: begin = aantal; beste = (aantal, P.copy())
        if aantal < beste[0]: beste = (aantal, P.copy())
        if aantal == 0: break
        k = np.zeros(len(P), bool); k[F[slecht].ravel()] = True
        for _ in range(1 + r // 5): h = np.zeros(len(P), bool); e = k[E[:, 0]] | k[E[:, 1]]; h[E[e].ravel()] = True; k = h
        k &= los
        for _ in range(6):
            s = np.zeros_like(P); np.add.at(s, E[:, 0], P[E[:, 1]]); np.add.at(s, E[:, 1], P[E[:, 0]]); s[midden, 1] = 0
            P[k] += .6 * (s / gr[:, None] - P)[k]; P[midden, 1] = 0
        P[k], _, _ = naar_vlak(rk, P[k], 2); P[midden, 1] = 0; P[:, 2] = np.maximum(P[:, 2], 0)
    melding("ONTWAR %d -> %d vlakken in %d rondes" % (begin, beste[0], r + 1)); return beste[1]


def spiegel(P, F, midden):
    k = len(P); nr = np.arange(k); nr2 = nr.copy(); nr2[~midden] = k + np.arange((~midden).sum())
    Q = P[~midden] * [1, -1, 1]; return np.vstack([P, Q]), np.vstack([F, nr2[F][:, ::-1]]), nr2


if __name__ == "__main__":
    import net                                                  # niet als __main__, anders is de tussenstand elders niet te openen
    t = time.time(); rk = Rekenaar(); n = net.maak(rk, sys.argv[2] if len(sys.argv) > 2 else None); print("klaar %.0f s" % (time.time() - t))
    V, F, _ = spiegel(n.P, n.F, n.midden); np.savez(sys.argv[1], V=V, F=F, vlakV=np.r_[n.vlak, n.vlak[~n.midden]])
    from keur import keur; keur(rk, V, F, np.r_[n.vlak, n.vlak[~n.midden]], "laag 0")
