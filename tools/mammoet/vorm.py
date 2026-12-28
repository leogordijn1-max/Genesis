"""De mammoet als één afstandsveld (v005). Werkt in beeldpunten van blad 01, z = 457 - py."""
import numpy as np
from sdf import (Loft, buis, carve, ellipsoide, pchip, smax, smin, smooth, spline, ver_weg, VER)
from plooi import plooiveld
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
    def __init__(self, stand="neutraal", asym=1.0):
        self.stand, self.asym = M.STAND[stand], asym
        self.romp = _loft_romp()
        self.voor = _loft_poot(M.VOORPOOT, (2.2,) * 4)
        self.achter = _loft_poot(M.ACHTERPOOT, (2.2,) * 4)
        self.slurf = _pad([(x, y, 0, r, q) for x, y, r, q in M.SLURF], 5)
        self.tand = _pad([(x, y, l, r, r) for x, y, l, r in M.SLAGTAND], 6)
        self.staart = _pad([(x, y, 0, r, q) for x, y, r, q in M.STAART], 16)     # fijn verdeeld: elke knik tussen twee stukjes wordt een ring
        # de kas loopt dun uit over het ivoor in plaats van te eindigen als een pijp
        self.koker = _pad([(346, 106, 31, 17, 14), (331, 130, 37, 22, 17), (317, 155, 41, 22, 19), (306.5, 176, 43.5, 19.3, 18.6),
                           (299, 191.5, 45.5, 16.6, 16.6), (293.5, 203, 49.5, 14.6, 14.8)], 5)
        self.kaak = _pad([(384, 122, 40, 22, 14), (374, 150, 33, 22, 15), (357, 167, 21, 20, 17), (342, 184, 9, 16, 16), (331, 200, 0, 12, 14), (322, 212, 0, 7.5, 10)], 4)
        self.jukboog = _pad([(328, 114, 44, 6, 6), (346, 114, 51, 7, 6), (366, 108, 54, 7.5, 6), (388, 97, 51, 7, 6)], 3)
        self.vinger = _pad([(301, 408, 0, 8.5, 9), (305, 397, 0, 7.4, 8.4), (306.8, 388, 0, 6.0, 7.2), (306.3, 380.5, 0, 4.9, 6.0), (304.6, 375.5, 0, 3.9, 4.8)], 9)
        self.duim = _pad([(288, 405, 0, 7, 10), (284, 396, 0, 5.4, 10), (283, 390, 0, 4.3, 8.6), (283.2, 386.5, 0, 3.4, 6.6)], 9)
        self.kam = _pad([(508, 56, 66, 9, 7), (494, 98, 89, 9, 7), (478, 146, 105, 10, 8)], 3)

    def _schuif(self, z, zij, welke):
        """Poot scharniert vanuit de schouder of heup, de voet schuift mee."""
        l, r = self.stand[welke]
        dx = np.where(zij < 0, l, r)
        top = Z(150) if welke == "voor" else Z(185)
        return dx * np.clip((top - z) / (top - Z(425)), 0, 1.0) ** .95

    # ---------------------------------------------------------------- oog
    @staticmethod
    def _oogspleet(x, z):
        """Afstand tot de amandelvormige opening in zijaanzicht, negatief = open."""
        ox, oy, _, r = M.OOG
        a = np.radians(-13); dx, dz = x - ox, z - Z(oy)
        u, w = np.cos(a) * dx + np.sin(a) * dz, -np.sin(a) * dx + np.cos(a) * dz
        b = u / (r * 1.18)
        boven = r * .56 * (1 - np.abs(b) ** 2.3)                    # bovenlid boller en iets overhangend
        onder = -r * .40 * (1 - np.abs(b) ** 1.9)
        # buiten de ooghoeken gewone afstand tot de hoek, anders lopen de plooien naar oneindig
        d = np.maximum(w - np.maximum(boven, 0), np.minimum(onder, 0) - w)
        hoek = np.hypot(np.maximum(np.abs(u) - r * 1.18, 0), np.maximum(np.abs(w), 0))
        return np.where(np.abs(b) > 1, hoek, d), u, w

    def oog(self, p, d):
        ox, oy, ol, r = M.OOG
        if ver_weg(p, (ox - 2, ol - 8, Z(oy) - 2), (ox + 2, ol + 8, Z(oy) + 2), 34):
            return d
        x, y, z = p
        E = lambda px, py, l, q, h=0, g=0: ellipsoide(p, (px, l, Z(py)), q, h, g)
        d = carve(d, E(ox + 1, oy + 1, ol + 12.5, (15, 10.5, 10.5), -12), 9)     # oogkas
        d = smin(d, E(ox + 1, oy, ol - 1.2, (r * 1.75, r * 1.36, r * 1.62), -13), 5.5)   # bol onder de oogleden
        o, u, w = self._oogspleet(x, z)
        nabij = 1 - smooth(np.hypot(x - ox, z - Z(oy)), 10, 21)
        zicht = smooth(y, ol - 8, ol - 2) * nabij
        op = smooth(w, -.5, 1.0)
        g = lambda m, b: np.exp(-((o - m) / b) ** 2)
        d = d - zicht * (.55 * g(1.2, 1.3) * (.6 + .4 * op))                     # dikke lidrand
        spleet = smax(o, np.maximum(ol - y, y - ol - 14), .5)
        return carve(d, spleet, .55)

    # ---------------------------------------------------------------- kop
    def kop(self, p):
        x, y, z = p
        E = lambda px, py, l, r, h=0, g=0: ellipsoide(p, (px, l, Z(py)), r, h, g)
        d = E(367, 50, 0, (50, 52, 44))                          # hoge schedelkoepel
        d = smin(d, E(386, 84, 0, (42, 53, 48)), 16)             # achterhoofd met nekspieren
        d = smin(d, E(354, 100, 0, (50, 47, 50)), 16)            # hersenschedel
        d = smin(d, E(318, 92, 0, (37, 41, 32), -20), 24)        # voorhoofd, loopt door in de slurfbasis
        d = smin(d, E(304, 108, 0, (24, 36, 26), -28), 20)       # neusrug
        d = smin(d, E(333, 82, 39, (22, 11.5, 9), 16), 11)       # wenkbrauwboog
        d = smin(d, E(383, 132, 37, (25, 19, 38), -14), 13)      # kauwspier
        d = smin(d, E(392, 62, 34, (24, 20, 26), 20), 18)        # slaapspier achter
        d = smin(d, buis(p, self.jukboog), 11)
        d = carve(d, E(364, 78, 65, (25, 13, 15), -18), 13)      # slaapkuil
        d = carve(d, E(352, 141, 57, (9, 11, 24), -22), 12)      # holte tussen wang en slagtandkas
        d = smin(d, buis(p, self.kaak), 12)
        d = smin(d, buis(p, self.slurf), 9 + 9 * smooth(z, Z(190), Z(120)))
        d = smin(d, buis(p, self.koker), 11 + 5 * smooth(z, Z(185), Z(140)))
        d = smin(d, E(324, 128, 38, (18, 17, 24), -25), 18)      # bovenkaak onder het oog
        d = self.oog(p, d)
        d = self.kasrand(p, d)
        return self.slurfpunt(p, d)

    def _langs_tand(self, x, y, z):
        """Plaats langs de uittredende slagtand en hoek eromheen (rechtlijnige benadering bij de kas)."""
        a, b = np.array([315., 40, Z(160)]), np.array([279., 60, Z(233)])
        t = (b - a) / np.linalg.norm(b - a); e1 = np.array([0, 1., 0]); e1 -= (e1 @ t) * t; e1 /= np.linalg.norm(e1); e2 = np.cross(t, e1)
        q = (x - a[0], y - a[1], z - a[2]); dot = lambda v: q[0] * v[0] + q[1] * v[1] + q[2] * v[2]
        return dot(t), np.arctan2(dot(e2), dot(e1)), np.hypot(dot(e1), dot(e2))

    def kasrand(self, p, d):
        """Onregelmatige, dun uitlopende huidrand op het ivoor."""
        if ver_weg(p, (280, 28, Z(212)), (325, 68, Z(150)), 25):
            return d
        s, phi, r = self._langs_tand(*p)
        rand = 35 + 3.6 * np.sin(phi + .6) + 1.5 * np.sin(2 * phi + 1.9) + .8 * np.sin(5 * phi)
        k = np.maximum(s - rand, r - 24)                          # alleen de huid dicht rond de tand
        tand = buis(p, self.tand + np.array([0, 0, 0, .35, .35]))
        rond_tand = smax(tand - 7, -(s - rand) , 1.0)             # kraag voorbij de rand weghalen
        buiten_slurf = buis(p, self.slurf)                        # maar de slurf zelf niet
        weg = smax(rond_tand, -(buiten_slurf - 1.5), 1.5)
        d = np.where(s > 20, smax(d, -weg, 3.2), d)
        return carve(d, tand, 1.0)

    def slurfpunt(self, p, d):
        """Lange vinger aan de voorkant (circa 10 cm) en brede duim aan de keelkant (circa 5 cm)."""
        if ver_weg(p, (278, -14, Z(425)), (314, 14, Z(372)), 30):
            return d
        E = lambda px, py, l, r, h=0: ellipsoide(p, (px, l, Z(py)), r, h)
        d = smin(d, buis(p, self.vinger), 5)
        d = smin(d, buis(p, self.duim), 5)
        d = carve(d, E(294.3, 389, 0, (4.6, 7.5, 7.5), 4), 4.5)     # holte tussen vinger en duim
        return carve(d, E(293.8, 400, 3.7, (3.3, 2.7, 10), 5), 1.2)   # neusgaten, tussenschot blijft staan

    # ---------------------------------------------------------------- oor
    def oor(self, p, y0):
        """Klein oor, 42 cm hoog: dikke aanhechting, dunne schelp, omgekrulde rand en een binnenrichel."""
        ax, ay, az = 383.0, 50.0, Z(83)
        if ver_weg(p, (ax - 8, ay - 10, az - 45), (ax + 40, ay + 40, az + 30), 24):
            return np.full(p[0].shape, VER)
        x, y, z = p
        links = (y0 < 0) * self.asym
        s = .90 * (1 - .035 * links)                             # linkeroor iets kleiner en anders gedraaid
        g = np.radians(45 + 4 * links); q = np.radians(-9 + 4 * links)
        dx, dy, dz = (x - ax) / s, (y - ay) / s, (z - az) / s
        a = dx * np.cos(g) + dy * np.sin(g); n = -dx * np.sin(g) + dy * np.cos(g)
        a, h = np.cos(q) * a - np.sin(q) * dz, np.sin(q) * a + np.cos(q) * dz
        t = np.clip((h + 43) / 71, 0, 1)
        lo = pchip([0, .15, .3, .6, .85, 1], [13, 11, 9, 6, 6, 10], t.ravel()).reshape(t.shape)
        hi = pchip([0, .07, .2, .42, .68, .88, 1], [17, 24, 30, 39, 46, 41, 24], t.ravel()).reshape(t.shape)
        hi = hi + 1.0 * np.sin(h * .15 + 1)              # licht golvende rand
        c, w = (lo + hi) / 2, np.maximum((hi - lo) / 2, .8)
        rand = np.maximum(np.abs(a - c) - w, np.abs(h + 7.5) - 35.5) * .85
        vrij = smooth(a, 8, 18)                                   # rand krult alleen aan de vrije kant
        kom = 4.5 * np.clip((a - 17) / 20, -1, 1.3) ** 2 - 1.5 + .9 * np.sin(h * .13 + a * .06)
        richel = 1.5 * np.exp(-((rand + 11.5) / 2.6) ** 2) * smooth(h, -26, -8)  # binnenrichel evenwijdig aan de rand
        schelp = -2.6 * np.exp(-(((a - 8) / 7) ** 2 + ((h - 4) / 12) ** 2))      # gehoorholte bij de aanhechting
        krul = 3.4 * vrij * smooth(rand, -11, 1) * smooth(h, -36, 8)
        m = n - kom - richel - schelp - krul
        dik = 1.55 + 2.6 * (1 - smooth(a, 2, 20)) + 1.15 * vrij * np.exp(-((rand + 2.2) / 2.0) ** 2)
        return smax((np.abs(m) - dik) * .8, rand, 2.8) * s

    # ---------------------------------------------------------------- poten
    def poot(self, p, zij, voor=True):
        x, y, z = p
        w = "voor" if voor else "achter"
        q = (x - self._schuif(z, zij, w), y, z)
        d = (self.voor if voor else self.achter)(z, q[0], y)
        E = lambda px, py, l, r, h=0: ellipsoide(q, (px, l, Z(py)), r, h)
        if voor:
            d = smin(d, E(539, 272, 76, (13, 16, 27), 18), 22)       # elleboogpunt (olecranon)
            d = carve(d, E(553, 312, 74, (10, 26, 20), 10), 24)      # holte onder de elleboog
            d = smin(d, E(480, 326, 84, (15, 15, 36), -4), 18)       # strekkers op de onderarm
            d = smin(d, E(517, 334, 58, (15, 16, 32), 3), 18)        # buigers aan de binnenkant
            d = smin(d, E(489, 379, 67, (14, 27.5, 20)), 18)         # handwortel: breed en vlak
            d = smin(d, E(528, 394, 74, (8, 12, 13)), 16)            # erwtenbeen achter de pols
            d = carve(d, E(506, 408, 110, (24, 10, 10)), 16)          # inham boven de voet, buitenkant
        else:
            d = smin(d, E(720, 302, 68, (14, 20, 22), 14), 20)       # knieschijf
            d = smin(d, E(727, 328, 66, (11, 14, 16), 8), 18)        # knieband op het scheenbeen
            d = smin(d, E(792, 330, 64, (17, 18, 34), -8), 18)       # kuit
            d = carve(d, E(815, 372, 78, (11, 12, 26), -6), 20)      # naast de achillespees
            d = smin(d, E(801, 396, 50, (10, 16, 22)), 18)           # hielbeen
            d = smin(d, E(774, 398, 77.5, (10, 7, 11)), 15)            # buitenenkel
            d = smin(d, E(772, 396, 21, (10, 7, 10)), 12)            # binnenenkel
        return d

    def _nagelvlak(self, x, y, z, zij):
        """Per nagel: afstand tot de omtrek in het nagelvlak (negatief = nagel). Geeft de kleinste terug."""
        uit = np.full(x.shape, 50.0)
        for w, (cx, cy, a, b, lijst) in M.NAGELS.items():
            c = cx + self._schuif(np.float64(Z(448)), zij, w)
            for hoek, breed, hoog in lijst:
                t = np.radians(hoek); T = np.array([a * np.sin(t), b * np.cos(t)]); T /= np.linalg.norm(T)
                nx, ny = c - a * np.cos(t), cy + b * np.sin(t)
                v = (x - nx) * T[0] + (y - ny) * T[1]; u = (x - nx) * T[1] - (y - ny) * T[0]
                # boogvormige nagel: onderaan breed, bovenaan rond
                e = (np.abs(v / breed) ** 2.6 + np.abs(np.maximum(z - 2.5, 0) / (hoog - 2.5)) ** 2.4) ** (1 / 2.5)
                o = (e - 1) * min(breed, hoog) * .9
                uit = np.minimum(uit, np.where(np.abs(u) < 15, o, 50.0))
        return uit

    def voeten(self, d, p, zij):
        x, y, z = p
        for w, (cx, cy, a, b, lijst) in M.NAGELS.items():
            c = cx + self._schuif(np.float64(Z(448)), zij, w)
            for hoek, breed, hoog in lijst:                       # teenkussen onder elke nagel
                t = np.radians(hoek); r = breed * 1.25
                kx, ky = c - (a - 7.5) * np.cos(t), cy + (b - 7.5) * np.sin(t)
                ry = max(r, 9.5); kd = np.sqrt(((x - kx) / ry) ** 2 + ((y - ky) / ry) ** 2 + ((z - 8) / (hoog * 1.15)) ** 2)
                d = smin(d, (kd - 1) * min(ry, hoog * 1.15), 6)
            # zoolkussen: onder last naar opzij en naar achteren gedrukt
            hx = np.where(x > c, a - 1.5, a - 3.0); kd = np.sqrt(((x - c) / hx) ** 2 + ((y - cy) / (b - 2.5)) ** 2)
            kd = (kd ** 3 + np.abs((z - 7) / 11.5) ** 3) ** (1 / 3)
            d = smin(d, (kd - 1) * 11.5, 13)
        return smax(d, -z, 3.0)                                   # zool op de grond

    # ---------------------------------------------------------------- alles samen
    def __call__(self, p):
        x, y0, z = p
        y = np.abs(y0); q = (x, y, z)
        E = lambda px, py, l, r, h=0, g=0: ellipsoide(q, (px, l, Z(py)), r, h, g)
        xmin, xmax, zmin, zmax = x.min(), x.max(), z.min(), z.max()
        d = np.full(x.shape, VER)
        if xmax > 340:
            d = self.romp(x, y, z)
            d = smin(d, E(446, 78, 22, (46, 22, 32), 6), 24)         # nekspier, vult de hals naast de middenlijn
            d = smin(d, E(746, 128, 60, (36, 28, 28), 25), 34)       # heupknobbel
            d = carve(d, E(712, 128, 128, (34, 12, 44), 12), 34)     # hongergroeve voor de heup
            d = carve(d, E(592, 124, 135, (20, 14, 66), 12), 28)     # overgang achter het schouderblad
            d = smin(d, E(640, 262, 44, (60, 52, 44), 4), 34)        # buikvet, hangt iets lager dan de ribben
        if 320 < xmax and xmin < 640:                                # ruim genoeg voor een voet die naar voren staat
            s = self.poot(q, y0, True)
            s = smin(s, E(547, 208, 88, (27, 31, 50), 14), 18)       # triceps, lange kop
            s = smin(s, E(526, 246, 98, (19, 17, 32), 10), 20)       # triceps, buitenste kop
            s = carve(s, E(504, 214, 131, (8, 11, 50), 16), 28)      # groef tussen delta en triceps
            s = smin(s, E(464, 178, 90, (24, 31, 42), -8), 18)       # schoudergewricht en deltaspier
            s = smin(s, E(500, 118, 72, (27, 27, 62), -14), 26)      # spieren op het schouderblad
            s = smin(s, buis(q, self.kam), 20)                       # kam van het schouderblad
            s = smin(s, E(468, 246, 92, (17, 18, 36), 6), 24)        # armbuiger, voorkant bovenarm
            d = smin(d, s, 10 + 20 * smooth(z, Z(185), Z(90)))       # strak in de oksel, zacht bij de rug
            d = smin(d, E(456, 234, 28, (36, 34, 34), 20), 26)       # borstspier tussen de voorpoten
            d = smin(d, E(572, 260, 82, (26, 20, 22), 18), 30)       # huidvlies achter de elleboog
        if xmax > 640:
            s = self.poot(q, y0, False)
            s = smin(s, E(798, 184, 78, (43, 34, 56), -14), 20)      # bilspier
            s = smin(s, E(726, 244, 85, (27, 26, 60), 14), 18)       # vierhoofdige dijspier
            s = smin(s, E(816, 238, 74, (24, 28, 52), -6), 18)       # hamstrings
            s = carve(s, E(778, 256, 128, (9, 11, 50), -4), 30)      # ondiepe groef tussen beide
            s = smin(s, E(836, 196, 36, (11, 15, 15)), 18)           # zitbeenknobbel
            d = smin(d, s, 10 + 25 * smooth(z, Z(230), Z(140)))
            d = smin(d, E(700, 292, 72, (30, 19, 25), 20), 24)       # huidplooi tussen flank en knie
            d = smin(d, E(690, 324, 0, (20, 9, 8), -8), 20)
        if xmax > 780:
            d = smin(d, buis(q, self.staart), 16)
            d = smin(d, E(834, 188, 0, (12, 14, 28), -14), 14)        # brede huidflap onder de staartwortel
        if xmin < 480:
            d = smin(d, self.kop(q), 20)
            if zmax > 280:
                d = smin(d, self.oor(q, y0), 4.0)
        if zmin < 60:
            d = self.voeten(d, q, y0)
        return d

    # ---------------------------------------------------------------- plooien en fijne vorm langs de normaal
    def _slurf_assen(self, x, y0, z):
        """Plaats langs de slurf, hoek rond de slurf (0 = voorkant) en verhouding tot de straal."""
        S = self.slurf; n = len(x)
        best, langs, straal, voor = np.full(n, VER), np.zeros(n), np.ones(n), np.zeros(n)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(S[:, [0, 2]], axis=0).T))]
        for i in range(len(S) - 1):
            A, B = S[i], S[i + 1]; ab = np.array([B[0] - A[0], B[2] - A[2]]); l = np.hypot(*ab); ab = ab / l
            t = np.clip(((x - A[0]) * ab[0] + (z - A[2]) * ab[1]) / l, 0, 1)
            ex, ez = x - A[0] - t * l * ab[0], z - A[2] - t * l * ab[1]; e = np.hypot(ex, ez); m = e < best
            best[m], langs[m], straal[m] = e[m], (L[i] + t * l)[m], (A[3] + t * (B[3] - A[3]))[m]
            voor[m] = (ex * ab[1] - ez * ab[0])[m]
        return langs, np.arctan2(y0, voor), best / straal, L[-1]

    def plooien(self, P):
        x, y0, z = P.T
        y = np.abs(y0); uit = np.zeros(len(x))
        ruis = lambda f, s: (np.sin(x * f + s) * np.cos(z * f * 1.13 + 2 * s) + np.sin(y0 * f * 1.21 + 3 * s) * np.cos(x * f * .83 - s)) * .5
        # ---- slurf: dichter opeen naar de punt, bovenop meer en dieper dan aan de keelkant
        i = np.where((x < 318) & (y < 46))[0]
        if len(i):
            s, phi, rel, L = self._slurf_assen(x[i], y0[i], z[i])
            kern = (rel < 1.15) * smooth(s, 14, 48) * (1 - smooth(s, L - 14, L - 3)) * (1 - smooth(y[i], 34, 40) * (s < 130))
            rug = .30 + .70 * smooth(np.cos(phi), -.55, .35)
            stap = lambda q: np.interp(q, [0, 90, 200, 300, L], [12.5, 9.8, 7.4, 5.4, 4.0])
            diep = lambda q: np.interp(q, [0, 60, 200, 320, L], [.75, 1.0, .95, .75, .5])
            br = lambda q: np.interp(q, [0, 200, L], [1.9, 1.55, 1.05])
            u = plooiveld(s, phi, 11, 10, L - 4, stap, diep, br, (1.2, 2.9), .35, 1.5, .8, 1.5)
            u += plooiveld(s, phi, 12, 16, L - 6, lambda q: stap(q) * 1.15, lambda q: .62 * diep(q), lambda q: .8 * br(q), (.45, 1.3), 1.1, 3.0, .6, 1.5)
            uit[i] += kern * rug * u + kern * .55 * np.sin(s * .043 + 1.1 * np.sin(phi) + 1) * .6
        # ---- poten
        for w, c0, c1, zaad in (("voor", 320, 640, 31), ("achter", 640, 900, 41)):
            for zij in (-1, 1):
                i = np.where((x > c0) & (x < c1) & (z < 205) & (np.sign(y0) == zij))[0]
                if not len(i): continue
                cx = np.interp(z[i], [0, 60, 130, 205], [505, 505, 501, 506] if w == "voor" else [773, 777, 774, 765]) + self._schuif(z[i], y0[i], w)
                phi = np.arctan2((y[i] - (66 if w == "voor" else 50)), cx - x[i]); zz = z[i] + .06 * (x[i] - cx) * (1 if w == "voor" else -1)
                g = Z(394) if w == "voor" else Z(398)
                sterk = np.exp(-((zz - g) / 17) ** 2) + .55 * np.exp(-((zz - Z(345)) / 26) ** 2) + .5 * np.exp(-((zz - Z(300)) / 22) ** 2) * smooth(np.cos(phi), -1.0, .3)
                k = zaad + (zij > 0) * 5
                u = plooiveld(zz, phi, k, 34, 175, lambda q: 9.5, lambda q: 1.05, lambda q: 1.9, (.7, 2.4), 1.6, 3.2, .9, 2.0)
                u += plooiveld(zz, phi, k + 2, 38, 110, lambda q: 7, lambda q: .7, lambda q: 1.5, (.35, 1.1), 1.8, 3.5, .5, 2.0)
                uit[i] += sterk * u
        # ---- nagels: vlak in de voet, met smalle nagelwal
        i = np.where(z < 34)[0]
        if len(i):
            o = self._nagelvlak(x[i], y[i], z[i], y0[i])
            nagel = 1 - smooth(o, -1.6, -.2)
            uit[i] += .55 * nagel - 1.45 * np.exp(-((o - .35) / .95) ** 2) + .55 * np.exp(-((o - 2.7) / 1.5) ** 2) * smooth(z[i], 5, 11)
        # ---- oogleden: plooien langs de normaal, evenwijdig aan de spleet; naar de ooghoeken worden ze ondieper
        ox, oy, ol, r_ = M.OOG
        i = np.where((np.hypot(x - ox, z - Z(oy)) < 22) & (y > ol - 9))[0]
        if len(i):
            o, u, w = self._oogspleet(x[i], z[i]); g = lambda m, b: np.exp(-((o - m) / b) ** 2)
            zicht = 1 - smooth(np.hypot(x[i] - ox, z[i] - Z(oy)), 9, 20)
            boven = smooth(w / np.maximum(np.hypot(u, w), 1e-6), -.1, .75); onder = smooth(-w / np.maximum(np.hypot(u, w), 1e-6), -.1, .75)
            uit[i] -= zicht * (boven * (.85 * g(4.2, 1.35) + .55 * g(8.4, 1.7) + .25 * g(12.5, 2.0))
                               + onder * (.55 * g(4.0, 1.3) + .60 * g(7.8, 1.6) + .30 * g(11.6, 1.9)))
        # ---- huidrand op het ivoor
        i = np.where((x > 280) & (x < 335) & (z > Z(215)) & (z < Z(140)) & (y > 20))[0]
        if len(i):
            s, phi, r = self._langs_tand(x[i], y[i], z[i]); s = s + 1.2 * np.sin(phi * 2 + y0[i] * .02)
            kern = smooth(s, 2, 20) * (r < 26) * (y[i] > 33)
            uit[i] += kern * plooiveld(s, phi, 51, 4, 40, lambda q: 5.4, lambda q: .95, lambda q: 1.45, (.7, 2.2), 1.4, 2.4, .6, .8)
        # ---- nek, keel, oksel, lies: elk een paar losse plooien
        for zij in (-1, 1):
            for zaad, cx, cz, bx, bz, hel, stap_, d_ in ((61, 420, 262, 24, 90, .10, 12, .75), (62, 588, Z(214), 22, 54, -.20, 15, .75),
                                                         (63, 702, Z(272), 20, 40, .42, 13, .7), (64, 818, Z(288), 30, 34, -.9, 11, .5)):
                i = np.where((np.abs(x - cx) < 2.4 * bx) & (np.abs(z - cz) < 2.4 * bz) & (np.sign(y0) == zij))[0]
                if not len(i): continue
                m = np.exp(-((x[i] - cx) / bx) ** 2 - ((z[i] - cz) / bz) ** 2)
                uit[i] += m * plooiveld(x[i] + hel * (z[i] - cz), (z[i] - cz) / bz * 1.6, zaad + (zij > 0) * 7, cx - 2 * bx, cx + 2 * bx,
                                        lambda q: stap_, lambda q: d_, lambda q: 2.6, (.6, 2.0), .9, 3.0, 1.6, 2.2)
        # ---- romp: ribben schemeren door, wervels op de middenlijn, zachte onregelmatigheid
        flank = np.exp(-((x - 622) / 46) ** 2 - ((z - Z(178)) / 50) ** 2)
        uit += .24 * flank * np.sin((x + .28 * (z - Z(178)) + .0012 * (z - Z(178)) ** 2) * 2 * np.pi / 17.5 + .6 * ruis(.02, 3))
        rug_ = np.exp(-(y0 / 9) ** 2) * smooth(x, 560, 620) * (1 - smooth(x, 800, 830)) * (z > Z(150))
        uit += rug_ * (.4 + .22 * np.sin(x * 2 * np.pi / 15)) * (1 - smooth(x, 735, 775))
        uit += smooth(x, 420, 480) * smooth(z, 60, 120) * (.8 * ruis(.030, 8) + .2 * ruis(.08, 9))
        return uit

    # ---------------------------------------------------------------- kleine asymmetrie over het hele dier
    def scheef(self, V):
        """Vervorm punten (ook slagtanden en ogen): kop iets gedraaid en gekanteld, slurf en romp licht uit het midden."""
        V = np.array(V, float); a = self.asym
        if not a: return V
        x, y, z = V.T.copy()
        h = smooth(z, Z(290), Z(200))                              # hoog: via de hals; laag: alleen de slurf, voeten blijven staan
        w = 1 - smooth((x - (308 + 64 * h)) / (30 + 68 * h), 0, 1)
        g, r = np.radians(1.7) * a * w, np.radians(-1.0) * a * w
        dx, dz = x - 430, z - Z(95)
        X = 430 + dx * np.cos(g) - y * np.sin(g); Y = dx * np.sin(g) + y * np.cos(g)
        Y, D = Y * np.cos(r) - dz * np.sin(r), Y * np.sin(r) + dz * np.cos(r)
        hang = smooth(-z, -Z(200), -Z(400)) * (1 - smooth(x, 300, 330)) * (y ** 2 < 45 ** 2) * smooth(x, 225, 232)
        Y = Y - 7.0 * a * hang * (np.abs(x - 268) < 48)             # slurf hangt een fractie naar links
        hoog = smooth(z, Z(330), Z(250)) * smooth(x, 420, 480)
        Y = Y + a * hoog * (1.5 * np.sin((x - 470) / 62) + 1.1 * np.sin(z / 47 + x / 90))
        V[:, 0], V[:, 1], V[:, 2] = X, Y, Z(95) + D
        return V
