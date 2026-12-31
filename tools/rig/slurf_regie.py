"""Regie voor slurfproeven: een tijdlijn met stuurwaarden en voorwerpen. Gewoon Python zonder pakketten, dus dezelfde code draait in Blender, in losse simulatie en in het spel van Unreal.

Een proef is een dict:
  duur      seconden
  sleutels  [(t, {kanaal: waarde})]     kanalen van slurf_sim.STANDAARD; hoeken in graden. Een kanaal loopt vloeiend van de ene naar de volgende sleutel die het noemt.
            doel mag een plek zijn of ("naam", dx, dy, dz): de beginplek van een voorwerp met een verschuiving in de wereld
  lijf      sleutels voor de stuurbotten (tools/rig/proef.py)
  dingen    {naam: dict(a, b, r, wat, grijp, wikkel, vast)}     capsules in meters. grijp = vinger en duim; wikkel = omheen rollen; vast = kan niet bewegen
  helling   (punt, normaal)
Een ding hecht pas aan de slurf als het echt geraakt wordt: grijp = vinger en duim allebei contact en het ding ligt in de greep; wikkel = minstens vier knopen liggen er tegenaan en omvatten hem ruim.
Het valt zodra dat contact weg is.
"""
import math
V3 = lambda a, b, f=1.: tuple(x + y * f for x, y in zip(a, b))
STANDAARD = dict(krul=0., krul_punt=0., zwaai=0., draai_=0., rek=0., golf_x=0., golf_z=0., golf_plek=.5, strek=0., rol=0., rol_kant=0., knik=0., knik_plek=.7, punt_x=0., punt_y=0., punt_z=0., houd=0., houd_plek=1., doel=(0, 0, 0), doel_kracht=0., doel_richting=(0, 0, -1), richting_kracht=0., tonus=.7, traag=.6, zwaar=1., wrijving=.6, ronden=6, zelf=1., om=1,
                 vinger=0., duim=0., vinger_zij=0., duim_zij=0., gr_p=(0, 0, 0), gr_n=(0, 0, 1), gr2_p=(0, 0, -50), gr2_n=(0, 0, 1))
GRADEN = ("krul", "krul_punt", "zwaai", "draai_", "golf_x", "golf_z", "knik", "punt_x", "punt_y", "punt_z", "vinger", "duim", "vinger_zij", "duim_zij")
VEC = ("doel", "doel_richting", "gr_p", "gr_n", "gr2_p", "gr2_n")


def vloei(f): f = min(max(f, 0.), 1.); return f * f * f * (f * (6 * f - 15) + 10)
def qdraai(q, v): x, y, z, w = q; tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0]); return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)
def qinv(q): return (-q[0], -q[1], -q[2], q[3])
def af(p, a, b): k = V3(b, a, -1); u = min(max(sum(x * y for x, y in zip(V3(p, a, -1), k)) / max(sum(x * x for x in k), 1e-9), 0.), 1.); q = V3(a, k, u); return math.dist(p, q), q


class Regie:
    def __init__(s, proef, standaard, N):
        s.p, s.N, s.std = proef, N, standaard; s.spoor = {}
        for t, w in proef["sleutels"]:
            for k, v in w.items(): s.spoor.setdefault(k, []).append((t, v))
        s.d = {n: dict(d, staat="ligt", v=0., teller=0, a0=d["a"], b0=d["b"]) for n, d in proef.get("dingen", {}).items()}; s.log = []; s.vloer = lambda x, y: 0.; s.houd, s.plek = 0., 1.; s.L = None          # L: rustlengte van het handvlak. Dan rekt en krimpt een vastgepakt ding met het handvlak mee, net als vinger en duim in slurf_kern.py
    def waarde(s, k, t):
        r = s.spoor[k]; los = lambda v: V3(tuple((x + y) / 2 for x, y in zip(s.d[v[0]]["a0"], s.d[v[0]]["b0"])), v[1:]) if isinstance(v, tuple) and isinstance(v[0], str) else v
        if t <= r[0][0]: a = los(r[0][1]); return a if k in VEC or r[0][0] <= 0 else s.std[k] + (a - s.std[k]) * vloei(t / r[0][0])
        for (t0, a), (t1, b) in zip(r, r[1:]):
            if t < t1: f = vloei((t - t0) / (t1 - t0)); a, b = los(a), los(b); return tuple(x + (y - x) * f for x, y in zip(a, b)) if k in VEC else a + (b - a) * f
        return los(r[-1][1])
    def voor(s, t):
        """(stuurwaarden, obstakels voor de slurf, dingen voor vinger en duim)"""
        w = {k: s.waarde(k, t) for k in s.spoor}
        if "helling" in s.p: w["gr2_p"], w["gr2_n"] = s.p["helling"]
        klem = [d for d in s.d.values() if d.get("wikkel") and d["staat"] == "vast"]          # om een ding geklemd: vorm vasthouden, en het ding is dan geen obstakel meer
        if klem: s.houd = min(s.houd + .1, 1.); s.plek = klem[0]["eerste"] / s.N
        else: s.houd = max(s.houd - .05, 0.)
        w["houd"], w["houd_plek"] = s.houd, s.plek
        return w, [(d["a"], d["b"], d["r"] + d.get("marge", 0.), d.get("vanaf", 1)) for d in s.d.values() if not d.get("grijp") and d not in klem], [(d["la"], d["lb"], d["r"], 1.) if d["staat"] == "vast" else (d["a"], d["b"], d["r"], 0.) for d in s.d.values() if d.get("grijp")]
    def na(s, t, dt, P, QS, R, raak):
        """Na een stap van de kern: dingen laten hechten, meenemen, vallen."""
        N = s.N
        m1 = math.dist(P[N - 1], P[N - 2]) / s.L if s.L else 1.; maat = lambda v, f, d: (v[0], v[1] * f, v[2]) if d.get("grijp") else v
        for n, d in s.d.items():
            if d.get("vast"): continue
            i = N - 2 if d.get("grijp") else max(d.get("knoop", N - 4), 0)
            if d.get("grijp"): h, q = af(P[N], d["a"], d["b"]); greep = (max if d["staat"] == "vast" else min)(raak[0], raak[1]) > 0. and h < .072 + d["r"] * .5          # pakken vraagt vinger en duim; daarna houdt een van beide het vast, want de lip duwt de duim soms een paar mm los
            else: m = [k for k in range(N + 1) if af(P[k], d["a"], d["b"])[0] < R[k] + d["r"] + d.get("marge", 0.) + .018]; greep = len(m) >= 4 and s.omvat(P, m, d) > d.get("omvat", 150)
            hart = P[i] if d.get("grijp") else tuple(sum(P[k][x] for k in range(i - 2, i + 3)) / 5 for x in range(3))          # een omwikkeld ding hangt aan vijf knopen samen, anders duwt het zijn eigen houvast weg
            d["teller"] = min(d["teller"] + 1, 16) if greep else max(d["teller"] - 1, 0)
            if d["staat"] != "vast" and d["teller"] >= 4:          # daarna mag het contact een kwart seconde haperen: wrijving houdt een geklemd ding vast
                d["staat"] = "vast"; d["teller"] = 16; d["i"] = i; d["eerste"] = max(min(m) - 1, 1) if d.get("wikkel") else 0; d["la"], d["lb"] = (maat(qdraai(qinv(QS[i]), V3(d[k], hart, -1)), 1. / m1, d) for k in "ab"); s.log.append((round(t, 3), n, "gepakt"))
            elif d["staat"] == "vast" and d["teller"] == 0: d["staat"] = "valt"; d["v"] = 0.; s.log.append((round(t, 3), n, "losgelaten"))
            if d["staat"] == "vast": d["a"], d["b"] = (V3(hart, qdraai(QS[d["i"]], maat(d[k], m1, d))) for k in ("la", "lb"))
            elif d["staat"] == "valt":
                d["v"] -= 9.81 * dt; z = [(d[k][2] + d["v"] * dt, d["r"] + s.vloer(*d[k][:2])) for k in "ab"]; d["a"], d["b"] = ((*d[k][:2], max(q)) for k, q in zip("ab", z)); all(p <= q for p, q in z) and d.update(staat="ligt")
    @staticmethod
    def omvat(P, m, d):
        """Hoe ver de slurf om het ding heen ligt, in graden."""
        k = V3(d["b"], d["a"], -1); l = math.sqrt(sum(x * x for x in k)); k = tuple(x / l for x in k); e = (0, 0, 1) if abs(k[2]) < .9 else (1, 0, 0); c = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); x = c(k, e); l = math.sqrt(sum(q * q for q in x)); x = tuple(q / l for q in x); y = c(k, x); tot = 0.; vorig = None
        for i in range(min(m), max(m) + 1):
            r = V3(P[i], d["a"], -1); h = math.degrees(math.atan2(sum(p * q for p, q in zip(r, y)), sum(p * q for p, q in zip(r, x)))); tot += 0. if vorig is None else (h - vorig + 180) % 360 - 180; vorig = h
        return abs(tot)
