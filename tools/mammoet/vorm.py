"""De mammoet als één afstandsveld. Werkt in beeldpunten van blad 01, z = 457 - py."""
import numpy as np
from sdf import (Loft, buis, carve, ellipsoide, pchip, smax, smin, smooth, spline, VER)
import maten as M

Z = lambda py: M.GROND - py


def _pad(rijen, m=5):
    """(px, py, lat, r_vlak, r_zij) naar verfijnde buispunten."""
    return spline([(a, c, Z(b), r, q) for a, b, c, r, q in rijen], m)


def _loft_romp():
    px, boven, onder, half, breed = map(np.array, zip(*M.ROMP))
    o = np.zeros_like(px)
    # bovenkant iets puntiger (wervelkam), onderkant voller (buik)
    return Loft(px, -half, o, half, Z(onder), Z(breed), Z(boven), n=(2.35, 2.35, 1.86, 1.86), glad=16)


def _loft_poot(tabel, n):
    t = sorted((Z(py), v, a, bu, bi) for py, v, a, bu, bi in tabel)
    z, voor, achter, bu, bi = map(np.array, zip(*t))
    return Loft(z, voor, (voor + achter) / 2, achter, bi, (bu + bi) / 2, bu, n=n, glad=9, rond=26)


class Mammoet:
    def __init__(self, stand="neutraal"):
        self.stand = M.STAND[stand]
        self.romp = _loft_romp()
        self.voor = _loft_poot(M.VOORPOOT, (2.2, 2.2, 2.2, 2.2))
        self.achter = _loft_poot(M.ACHTERPOOT, (2.2, 2.2, 2.2, 2.2))
        self.slurf = _pad([(x, y, 0, r, q) for x, y, r, q in M.SLURF], 5)
        self.tand = _pad([(x, y, l, r, r) for x, y, l, r in M.SLAGTAND], 6)
        self.staart = _pad([(x, y, 0, r, r * .85) for x, y, r in M.STAART], 4)
        self.koker = _pad([(344, 108, 30, 17, 15), (329, 132, 38, 21, 17.5), (314, 159, 42, 21, 19), (304.5, 178, 44, 18.8, 18.4), (299, 188, 45.5, 16.4, 16.4)], 4)
        self.kaak = _pad([(384, 122, 40, 22, 14), (374, 150, 33, 22, 15), (357, 167, 21, 20, 17), (342, 184, 9, 16, 16), (331, 200, 0, 12, 14), (323, 213, 0, 7, 10)], 4)
        self.jukboog = _pad([(330, 113, 44, 6, 6), (350, 111, 51, 7, 6), (374, 104, 53, 7, 6), (392, 96, 50, 7, 6)], 3)

    # ---- verschuiving van een voet: poot scharniert vanuit de schouder of heup
    def _schuif(self, z, zij, welke):
        l, r = self.stand[welke]
        dx = np.where(zij < 0, l, r)
        top = Z(150) if welke == "voor" else Z(185)
        return dx * np.clip((top - z) / (top - Z(425)), 0, 1.0) ** .95

    # ---- kop
    def kop(self, p):
        x, y, z = p
        E = lambda px, py, l, r, h=0, g=0: ellipsoide(p, (px, l, Z(py)), r, h, g)
        d = E(367, 50, 0, (50, 53, 44), 0)                      # schedelkoepel
        d = smin(d, E(384, 84, 0, (44, 54, 48)), 16)            # achterhoofd met nekspieren
        d = smin(d, E(352, 100, 0, (52, 50, 50), 0), 16)        # hersenschedel en wang
        d = smin(d, E(318, 93, 0, (37, 43, 32), -20), 20)       # voorhoofd boven de slurfbasis
        d = smin(d, E(334, 82, 38, (23, 13, 12), 18), 10)       # wenkbrauwboog
        d = smin(d, E(380, 134, 36, (29, 19, 40), -12), 14)     # kauwspier
        d = smin(d, buis(p, self.jukboog), 12)
        d = carve(d, E(362, 74, 64, (24, 11, 15), -15), 12)     # slaapkuil
        d = smin(d, buis(p, self.kaak), 13)
        d = smin(d, buis(p, self.slurf), 9)
        d = smin(d, buis(p, self.koker), 15)                     # kassen van de slagtanden
        # oog
        ox, oy, ol, r = M.OOG
        d = carve(d, E(ox - 1, oy + 1, ol + 8, (13, 9, 9)), 7)
        oog = E(ox, oy, ol, (r * 1.42, r * 1.2, r * 1.25))
        d = smin(d, oog, 5)
        d = smin(d, E(ox + 1, oy - 9, ol - .5, (12.5, 7.5, 2.8), -14), 4.5)  # plooi boven het ooglid
        d = smin(d, E(ox + 1, oy + 9.5, ol - 1.5, (10.5, 6, 2.4), 8), 3)  # wal onder het oog
        d = carve(d, E(ox - .4, oy + .2, ol + 8, (8.2, 8, 3.7), -10), 1.0)
        # kas rond het ivoor: kleine open rand
        d = carve(d, buis(p, self.tand + np.array([0, 0, 0, .8, .8])), 3.6)
        # slurftip: twee neusgaten en een vinger
        d = smin(d, E(289.5, 391.5, 0, (3.6, 4.4, 6.5), 12), 3)
        d = carve(d, E(293.5, 390.5, 3.3, (2.5, 2.1, 6), 10), 1.2)
        return d

    def oor(self, p):
        """Klein oor als gebogen schaal: omtrek in een eigen vlak, daarna een omgeslagen rand."""
        x, y, z = p
        g = np.radians(33)                                       # hoek met de kop in bovenaanzicht
        ax, ay, az = 383.0, 51.0, Z(88)
        a = (x - ax) * np.cos(g) + (y - ay) * np.sin(g)          # naar de vrije rand
        n = -(x - ax) * np.sin(g) + (y - ay) * np.cos(g)         # dwars op de schaal
        h = z - az
        a = a + .10 * h                                          # lichte kanteling
        # omtrek: brede ronde top, smalle lel
        t = np.clip((h + 43) / 71, 0, 1)
        lo = pchip([0, .2, .5, .8, 1], [11, 4, -4, -5, 5], t.ravel()).reshape(t.shape)
        hi = pchip([0, .12, .35, .65, .88, 1], [24, 31, 37, 42, 35, 14], t.ravel()).reshape(t.shape)
        c, w = (lo + hi) / 2, np.maximum((hi - lo) / 2, .8)
        rand = np.maximum(np.abs(a - c) - w, np.abs(h + 7.5) - 35.5) * .85
        kom = 8.0 * np.clip((a - 14) / 20, -1, 1.3) ** 2 - 2.5 + 1.6 * np.sin(h * .11)
        omslag = -5.0 * smooth(h, 14, 30)                          # bovenrand krult naar voren
        dik = 1.6 + 1.5 * smooth(rand, -6.0, -2.0)
        schil = np.abs(n - kom + omslag) - dik
        return smax(schil * .85, rand, 3.4)

    def poot(self, p, zij, voor=True):
        x, y, z = p
        w = "voor" if voor else "achter"
        q = (x - self._schuif(z, zij, w), y, z)
        d = (self.voor if voor else self.achter)(z, q[0], y)
        E = lambda px, py, l, r, h=0: ellipsoide(q, (px, l, Z(py)), r, h)
        if voor:
            d = smin(d, E(537, 276, 74, (14, 17, 24), 15), 16)       # elleboogpunt (olecranon)
            d = smin(d, E(488, 378, 66, (15, 28, 24)), 14)           # handwortel
            d = carve(d, E(545, 350, 66, (13, 40, 26)), 20)          # holte achter de onderarm
        else:
            d = smin(d, E(722, 304, 66, (16, 22, 22), 12), 18)       # knieschijf
            d = smin(d, E(798, 398, 50, (12, 24, 24)), 18)           # hielbeen
            d = carve(d, E(816, 352, 50, (13, 40, 26)), 20)          # inham boven de hiel
        return d

    # ---- alles samen
    def __call__(self, p):
        x, y0, z = p
        y = np.abs(y0); q = (x, y, z)
        E = lambda px, py, l, r, h=0, g=0: ellipsoide(q, (px, l, Z(py)), r, h, g)
        xmin, xmax, zmin, zmax = x.min(), x.max(), z.min(), z.max()
        d = np.full(x.shape, VER)
        if xmax > 340:
            d = self.romp(x, y, z)
            d = smin(d, E(746, 128, 60, (36, 28, 28), 25), 34)       # heupknobbel
            d = carve(d, E(712, 128, 128, (30, 13, 40), 12), 26)     # hongergroeve voor de heup
            d = carve(d, E(590, 118, 134, (22, 14, 70), 12), 26)     # overgang achter het schouderblad
        if 320 < xmax and xmin < 640:              # ruim genoeg voor een voet die naar voren staat
            s = self.poot(q, y0, True)
            s = smin(s, E(546, 212, 88, (28, 32, 46), 12), 12)       # triceps
            s = carve(s, E(505, 212, 131, (9, 13, 50), 16), 20)      # groef tussen delta en triceps
            s = smin(s, E(462, 176, 90, (24, 32, 42), -8), 16)       # schoudergewricht en deltaspier
            s = smin(s, E(500, 118, 72, (26, 28, 62), -14), 26)      # kam en spieren op het schouderblad
            d = smin(d, s, 8 + 20 * smooth(z, Z(180), Z(90)))         # scherp in de oksel, zacht bij de rug
            d = smin(d, E(456, 238, 26, (36, 34, 32), 20), 26)       # borstspier tussen de voorpoten
        if xmax > 640:
            s = self.poot(q, y0, False)
            s = smin(s, E(798, 186, 78, (44, 34, 56), -14), 20)      # bilspier
            s = smin(s, E(728, 246, 84, (28, 26, 60), 14), 18)       # voorzijde dij
            d = smin(d, s, 9 + 26 * smooth(z, Z(230), Z(140)))
            huid = E(700, 296, 70, (28, 18, 22), 20)                 # huidplooi tussen flank en knie
            d = smin(d, huid, 22)
            d = smin(d, E(690, 324, 0, (20, 9, 8), -8), 20)
        if xmax > 780:
            d = smin(d, buis(q, self.staart), 9)
        if xmin < 480:
            d = smin(d, self.kop(q), 20)
            if zmax > 280:
                d = smin(d, self.oor(q), 3.2)
        if zmin < 60:
            d = self.voeten(d, q, y0)
        return d

    def nagels(self, p, zij):
        """Afstand tot de nagels. Vier per voet is een ontwerpkeuze, geen telling uit de studies."""
        x, y, z = p
        d = np.full(x.shape, VER)
        for w, cx, cy, a, b, hoeken in (("voor", 506, 69.5, 47, 40, (-64, -23, 17, 56)),
                                        ("achter", 771, 52.5, 43.5, 42, (-54, -19, 17, 51))):
            c = cx + self._schuif(np.float64(Z(448)), zij, w)
            for h in hoeken:
                t = np.radians(h)
                nx, ny = c - a * np.cos(t), cy + b * np.sin(t)
                breed = 13.8 if abs(h) < 30 else 11.5
                # assen: normaal, raaklijn, omhoog
                u, v = -(x - nx) * np.cos(t) + (y - ny) * np.sin(t), (x - nx) * np.sin(t) + (y - ny) * np.cos(t)
                m = (u + .40 * (z - 7), v, z)
                d = np.minimum(d, ellipsoide(m, (-4.7, 0, 5.5), (7.2, breed, breed * 1.35)))
        return d

    def voeten(self, d, p, zij):
        n = self.nagels(p, zij)
        d = d + 1.7 * np.exp(-(np.clip(n, -4, 50) / 1.7) ** 2)     # nagelwal: ondiepe groef
        d = smin(d, n, .6)
        return smax(d, -p[2], 6)                                # vlakke zool op de grond

    # ---- grote huidplooien, als verplaatsing langs de normaal (beeldpunten, negatief = naar binnen)
    def plooien(self, P):
        x, y0, z = P.T
        y = np.abs(y0)
        ruis = lambda f, s: (np.sin(x * f + s) * np.cos(z * f * 1.13 + 2 * s) + np.sin(y0 * f * 1.21 + 3 * s) * np.cos(x * f * .83 - s)) * .5
        vouw = lambda fase: -np.exp(-((np.mod(fase, 1) - .5) / .17) ** 2) + .30   # smalle groef, ronde rug
        uit = np.zeros(len(x))
        # slurfringen: plaats langs de slurf
        S = self.slurf
        best, langs, straal = np.full(len(x), VER), np.zeros(len(x)), np.ones(len(x))
        lengte = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S[:, [0, 2]], axis=0), axis=1))]
        for i in range(len(S) - 1):
            A, B = S[i], S[i + 1]; ab = B[[0, 2]] - A[[0, 2]]
            t = np.clip(((x - A[0]) * ab[0] + (z - A[2]) * ab[1]) / (ab @ ab), 0, 1)
            e = np.hypot(x - A[0] - t * ab[0], z - A[2] - t * ab[1])
            m = e < best
            best[m], langs[m] = e[m], (lengte[i] + t * (lengte[i + 1] - lengte[i]))[m]
            straal[m] = (A[3] + t * (B[3] - A[3]))[m]
        op = (best < straal * 1.12) & (x < 312)
        fase = 19 * np.log1p(langs / 150) * 1.9 + .55 * ruis(.09, 1) + .0009 * y ** 2 * np.sign(200 - langs)
        # sterk over de voorkant, aan de keelzijde vlakker
        m = op * smooth(langs, 22, 62) * (1 - smooth(langs, lengte[-1] - 26, lengte[-1] - 10)) * (1 - smooth(y, 33, 39))
        uit += .75 * m * vouw(fase)
        # poten: plooien bij pols en enkel, zwak bij elleboog en knie
        for w, c0, c1 in (("voor", 320, 640), ("achter", 640, 900)):
            hier = (x > c0) & (x < c1) & (z < 200)
            sterk = np.exp(-((z - Z(394)) / 26) ** 2) + .45 * np.exp(-((z - Z(330)) / 34) ** 2)
            uit += .6 * hier * sterk * vouw(z / 10.5 + .95 * ruis(.075, 2 if w == "voor" else 4))
        # nek en keel: brede dwarsplooien
        nek = np.exp(-((x - 418) / 22) ** 2) * smooth(z, 215, 290)
        uit += .55 * nek * vouw((x + .12 * z) / 13 + .5 * ruis(.06, 5))
        # oksel en lies: enkele schuine plooien
        oksel = np.exp(-((x - 585) / 20) ** 2 - ((z - Z(205)) / 60) ** 2)
        uit += .7 * oksel * vouw((x - .22 * z) / 14 + .4 * ruis(.05, 6))
        lies = np.exp(-((x - 700) / 24) ** 2 - ((z - Z(255)) / 50) ** 2)
        uit += .7 * lies * vouw((x + .45 * z) / 14 + .4 * ruis(.05, 7))
        # grote, zachte onregelmatigheid zodat vlakken niet machinaal ogen
        romp = smooth(x, 420, 480)
        uit += romp * (.7 * ruis(.035, 8) + .4 * ruis(.08, 9)) * smooth(z, 12, 60)
        return uit
