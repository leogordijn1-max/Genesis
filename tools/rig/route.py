"""Zoekt een begaanbare weg voor een groot dier: A* over een raster, daarna strakgetrokken en aangeboden als punten. Gewoon Python zonder pakketten.

K = Kaart(wereldmodule, breed=1.55, helling=.32)      breed: halve ruimte die het lijf met slagtanden nodig heeft; de slagtanden zijn hier breder (1,36 m) dan de buik
z = K.zoek((x0, y0), (x1, y1)); for _ in z: ...; z.weg      z is een zoektocht in kleine stukjes, zodat het spel geen beeld overslaat. z.weg = [(x, y), ...] of None als er niets past
Een opening smaller dan 2 x breed is dus dicht. Hellingen, sneeuw, stenen en stammen kosten extra; te steil is verboden.
"""
import heapq, math


class Kaart:
    STAP = .75
    def __init__(s, W, breed=1.55, helling=.32, rand=None):
        s.W, s.breed, s.w = W, breed, W.Wereld(); s.r = rand or W.RAND; s.n = int(2 * s.r / s.STAP) + 1; n = s.n; s.kost = [0.] * (n * n); H = [[s.w.grond(*s.plek(i, j)) for j in range(n)] for i in range(n)]
        for i in range(n):
            for j in range(n):
                x, y = s.plek(i, j); g = math.hypot(H[min(i + 1, n - 1)][j] - H[max(i - 1, 0)][j], H[i][min(j + 1, n - 1)] - H[i][max(j - 1, 0)]) / (2 * s.STAP); d = s.ruimte(x, y)
                c = -1. if d < 0 or g > helling else 1 + 5 * max(g - .06, 0) + 1.6 * max(1 - d / 1.6, 0) ** 2
                if c > 0:
                    if any(abs(x - q.x) + abs(y - q.y) < 1.5 for q in s.w.dingen if not hasattr(q, "l")): c += .5
                    if any(math.hypot(x - q.x, y - q.y) < q.l + .8 for q in s.w.dingen if hasattr(q, "l")): c += 1.2
                    if W.Wereld.SNEEUW[0] < y < W.Wereld.SNEEUW[1] and W.Wereld.SNEEUW_X[0] < x < W.Wereld.SNEEUW_X[1]: c += .25
                s.kost[i * n + j] = c
    def plek(s, i, j): return i * s.STAP - s.r, j * s.STAP - s.r
    def cel(s, x, y): k = lambda q: min(max(int(round((q + s.r) / s.STAP)), 0), s.n - 1); return k(x) * s.n + k(y)
    def ruimte(s, x, y):
        """Afstand tot het dichtste blok, min de halve breedte van het dier. Min = past niet."""
        return min(math.hypot(x - b[0], y - b[1]) - b[2] for b in s.W.BLOK) - s.breed
    def vrij(s, x, y): return s.kost[s.cel(x, y)] > 0
    def recht(s, a, b, marge=0.):
        d = math.dist(a, b); k = max(int(d / .4), 1); k0 = s.kost[s.cel(*a)]
        return all((lambda x, y: s.ruimte(x, y) > marge and 0 < s.kost[s.cel(x, y)] < max(1.5, k0 + .4))(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1))
    def dichtbij(s, x, y, tot=3.):
        """Vrije plek zo dicht mogelijk bij (x, y), of None."""
        if s.vrij(x, y): return x, y
        k = [(math.dist((x, y), s.plek(i, j)), s.plek(i, j)) for i in range(s.n) for j in range(s.n) if s.kost[i * s.n + j] > 0 and abs(s.plek(i, j)[0] - x) < tot and abs(s.plek(i, j)[1] - y) < tot]; k = [q for q in k if q[0] < tot]; return min(k)[1] if k else None
    def zoek(s, a, b): return Zoektocht(s, a, b)


class Zoektocht:
    PER = 260          # vakjes per keer
    def __init__(s, k, a, b): s.k, s.a, s.b, s.weg, s.klaar = k, a, b, None, False; s.g = s._zoek()
    def __iter__(s): return s
    def __next__(s): return next(s.g)
    def alles(s):
        for _ in s: pass
        return s.weg
    def _zoek(s):
        k, n = s.k, s.k.n; a = k.dichtbij(*s.a, 4.)
        if a is None or not k.vrij(*s.b): s.klaar = True; return
        st, eind = k.cel(*a), k.cel(*s.b); ei, ej = divmod(eind, n); open_, van, G = [(0., st)], {st: None}, {st: 0.}; dicht = set(); tel = 0; R = [(i, j, math.hypot(i, j)) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
        while open_:
            _, c = heapq.heappop(open_)
            if c == eind: break
            if c in dicht: continue
            dicht.add(c); i, j = divmod(c, n); tel += 1
            if tel % s.PER == 0: yield
            for di, dj, l in R:
                p, q = i + di, j + dj
                if 0 <= p < n and 0 <= q < n:
                    e = p * n + q; w = k.kost[e]
                    if w <= 0 or e in dicht: continue
                    g = G[c] + l * w
                    if g < G.get(e, 1e9): G[e] = g; van[e] = c; heapq.heappush(open_, (g + math.hypot(p - ei, q - ej), e))
        if eind in van:
            P, c = [], eind
            while c is not None: P.append(k.plek(*divmod(c, n))); c = van[c]
            P = P[::-1]; P[0], P[-1] = s.a, s.b; uit = [P[0]]; i = 0
            while i < len(P) - 1:          # strak trekken: zo ver mogelijk vooruit in een rechte lijn
                j = len(P) - 1
                while j > i + 1 and not k.recht(P[i], P[j]): j -= max((j - i) // 6, 1)
                uit.append(P[j]); i = j; yield
            s.weg = uit[1:]
        s.klaar = True
