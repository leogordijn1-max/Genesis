"""Rekenkern voor een buigzaam grijporgaan zonder botten (slurf, tentakel, staart, lange nek): een stap in de tijd.

Dit bestand is de enige bron. Blender voert het uit als gewoon Python (slurf_sim.py), Unreal als Control Rig (tools/unreal/rigvm.py vertaalt de functie `stap` regel voor regel naar rekenblokken).
Daarom is de taal beperkt: getallen, vectoren (V), draaiingen (Q), arrays, for-range, if/else en de functies hieronder. Geen klassen, geen while, geen tussentijds return.

Eenheden: meters, seconden, radialen; rechtshandig, z omhoog. Een stuk i loopt van knoop i naar knoop i+1; de lokale y-as is de lengterichting, x is de as van het krullen.

Hoe het werkt
1  meenemen    de knopen gaan mee met de kop; `traag` bepaalt hoeveel ze achterblijven. Daarna eigen snelheid en zwaartekracht.
2  spieren     elke spier heeft een gewenste buiging. De punt reageert het eerst, de basis later (olifant: ongeveer 0,2 s verschil bij strekken).
3  doel        een virtuele slurf zonder traagheid of contact zoekt de buigingen waarmee de punt op zijn doel staat (gedempte kleinste kwadraten, 3x3); een trage bijstelling vangt op wat gewicht en contact nog afwijken.
4  contact     per knoop de twee dichtste vlakken: grond, slagtand, poot, lijf, voorwerp en de slurf zelf, met de echte dikte per knoop.
5  oplossen    een paar rondes: buigen van basis naar punt, lengte, contact. De draaiing om de lengteas loopt zonder sprong mee (kleinste-draaiing-assenstelsel).
6  afronden    snelheid met wrijving, en per stuk de schaal: korter = dikker, in de bocht en bij druk platter.
"""
from math import sqrt, sin, cos, exp, acos


class V:
    __slots__ = ("x", "y", "z")
    def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
    def __add__(s, o): return V(s.x + o.x, s.y + o.y, s.z + o.z)
    def __sub__(s, o): return V(s.x - o.x, s.y - o.y, s.z - o.z)
    def __mul__(s, f): return V(s.x * f, s.y * f, s.z * f)
    def __iter__(s): return iter((s.x, s.y, s.z))
    def __repr__(s): return f"V({s.x:.4f},{s.y:.4f},{s.z:.4f})"


class Q:
    __slots__ = ("x", "y", "z", "w")
    def __init__(s, x, y, z, w): s.x, s.y, s.z, s.w = x, y, z, w
    def __mul__(a, b): return Q(a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z)
    def __iter__(s): return iter((s.x, s.y, s.z, s.w))


def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
def cross(a, b): return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)
def lengte(a): return sqrt(a.x * a.x + a.y * a.y + a.z * a.z)
def eenheid(a): l = lengte(a); return V(a.x / l, a.y / l, a.z / l) if l > 1e-9 else V(0., 0., 0.)
def meng(a, b, t): return V(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t)
def inv(q): return Q(-q.x, -q.y, -q.z, q.w)
def draai(q, v): t = cross(V(q.x, q.y, q.z), v) * 2.; return v + t * q.w + cross(V(q.x, q.y, q.z), t)
def norm(q): l = sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w); return Q(q.x / l, q.y / l, q.z / l, q.w / l)
def as_hoek(v):          # draaiing uit een draaivector (richting = as, lengte = hoek)
    h = lengte(v)
    if h < 1e-9: return Q(0., 0., 0., 1.)
    f = sin(h / 2) / h; return Q(v.x * f, v.y * f, v.z * f, cos(h / 2))
def tussen_vec(a, b):          # kleinste draaiing van eenheidsvector a naar b
    c = cross(a, b); w = 1. + dot(a, b)
    if w < 1e-6: return Q(1., 0., 0., 0.)
    return norm(Q(c.x, c.y, c.z, w))
def klem(x, a, b): return min(max(x, a), b)
def zacht(x, a, b): t = klem((x - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t)
def kies(c, a, b): return a if c else b
def macht(a, b): return a ** b


# invoer per beeld: naam -> soort. De host (Blender of Unreal) zet deze waarden.
INVOER = dict(
    dt="f", kop_p="V", kop_q="Q",
    krul="f", krul_punt="f", zwaai="f", draai_="f", rek="f",          # radialen over de hele lengte; rek = deel van de lengte
    golf_x="f", golf_z="f", golf_plek="f",                            # tegengestelde bochten (S-vorm)
    strek="f",                                                          # 1 = de rustbocht aan de punt uitrollen; reiken naar een doel doet dat vanzelf
    rol="f", rol_kant="f",                                              # deel van de lengte dat vanaf de punt strak is opgerold; kant 0 = in het krulvlak, 1 = dwars
    knik="f", knik_plek="f",                                            # tijdelijk gewricht: hoek en plek langs de slurf
    punt_x="f", punt_y="f", punt_z="f",                                # alleen de grijppunt: buigen, draaien, kantelen
    houd="f", houd_plek="f",                                            # vastklemmen: vanaf deze plek (0-1) blijft de gevoelde vorm staan, de rest beweegt vrij
    doel="V", doel_kracht="f", doel_richting="V", richting_kracht="f",  # waar de punt heen moet en waarheen hij moet wijzen
    tonus="f", traag="f", zwaar="f", wrijving="f",                     # spierspanning, naslingeren, gewicht, grip van de huid
    n_caps="i", ronden="i", zelf="f", om="i")          # om = contact zoeken om de zoveel beelden (1 = altijd), knopen om de beurt
# vaste gegevens per knoop of stuk, en het geheugen tussen beelden
VAST = dict(L0="f[]", QR="Q[]", R="f[]", GK="f[]", GP="f[]", TAU="f[]", STIJF="f[]", DEMP="f[]", LOS="f[]", DW="f[]", MAXB="f[]", RB="f[]", RX="f[]", P0="V")
LEVEL = dict(CA="V[]", CB="V[]", CR="f[]", CV="i[]", GP_="V[]", GN="V[]", GQ_="V[]", GM="V[]")          # capsules (begin, eind, straal, vanaf welke knoop) en per knoop een grondvlak
GEHEUGEN = dict(P="V[]", W="V[]", S="V[]", QS="Q[]", B="V[]", A="V[]", N1="V[]", N2="V[]", O1="f[]", O2="f[]", X1="V[]", X2="V[]", Y1="f[]", Y2="f[]", DR="f[]", PL="V[]", SCH="V[]", TOE="V[]", SL="V[]", VP="V[]", VQ="Q[]", OUD_P="V", OUD_Q="Q", KLAAR="f", TEL="i", DO="V", OFS="V")


def stap(N, dt, kop_p, kop_q, krul, krul_punt, zwaai, draai_, rek, golf_x, golf_z, golf_plek, strek, rol, rol_kant, knik, knik_plek, punt_x, punt_y, punt_z, houd, houd_plek, doel, doel_kracht, doel_richting, richting_kracht, tonus, traag, zwaar, wrijving, n_caps, ronden, zelf, om,
         L0, QR, R, GK, GP, TAU, STIJF, DEMP, LOS, DW, MAXB, RB, RX, P0, CA, CB, CR, CV, GP_, GN, GQ_, GM, P, W, S, QS, B, A, N1, N2, O1, O2, X1, X2, Y1, Y2, DR, PL, SCH, TOE, SL, VP, VQ, OUD_P, OUD_Q, KLAAR, TEL, DO, OFS):
    # ---- 0 eerste keer: ruststand
    if KLAAR < .5:
        OUD_P = kop_p; OUD_Q = kop_q; P[0] = kop_p + draai(kop_q, P0); qv = kop_q
        for i in range(N):
            qv = qv * QR[i]; QS[i] = qv; P[i + 1] = P[i] + draai(qv, V(0., L0[i], 0.)); B[i] = V(0., 0., 0.); A[i] = V(0., 0., 0.); TOE[i] = V(0., 0., 0.); SL[i] = V(0., 0., 0.); W[i + 1] = V(0., 0., 0.)
        KLAAR = 1.; TEL = 0
    # ---- 1 meenemen met de kop, snelheid en zwaartekracht
    dq = kop_q * inv(OUD_Q)
    for i in range(N + 1):
        c = kop_p + draai(dq, P[i] - OUD_P); s0 = meng(c, P[i], traag * LOS[i]); S[i] = s0; v = W[i] * macht(DEMP[i], dt * 60.); m = lengte(v)
        P[i] = s0 + v * (dt * kies(m > 3.6, 3.6 / max(m, 1e-6), 1.)) + V(0., 0., -9.81 * dt * dt * zwaar * (1. - .75 * tonus) * LOS[i])
    P[0] = kop_p + draai(kop_q, P0); OUD_P = kop_p; OUD_Q = kop_q
    # ---- 2 gewenste buiging per stuk
    for i in range(N):
        u = (i + .5) / N; g = zacht(u, 1. - rol - .10, 1. - rol + .10) * zacht(rol, 0., .05); kn = zacht(1. - abs(u - knik_plek) * 7., 0., 1.); pt = zacht(u, .80, .90) * .33; bo = RB[i] * g
        gf = sin(6.2832 * klem((u - golf_plek) * 1.25 + .5, 0., 1.)) * 1.6 / N
        bx = (krul * GK[i] + krul_punt * GP[i]) * (1. - g) - bo * (1. - rol_kant) + golf_x * gf + knik * kn * .30 + punt_x * pt - RX[i] * max(strek, zacht(doel_kracht, 0., .35)) * .85 * (1. - g)
        bz = zwaai / N * (1. - g) + bo * rol_kant + golf_z * gf + punt_z * pt; by = draai_ / N + punt_y * pt
        B[i] = meng(B[i], V(bx, by, bz), 1. - exp(-dt / TAU[i]))
    # ---- 3 doel: een virtuele slurf zonder traagheid zoekt de buigingen, de echte slurf volgt. Regelen op de echte slurf gaf slingeren.
    reik = zacht(doel_kracht, .30, .95); wijs = richting_kracht * zacht(max(doel_kracht, richting_kracht), .30, .95)          # eerst uitrollen vanaf de punt, daarna pas reiken; andersom trekt het doel de krul juist strakker
    actief = max(reik, wijs); vorig = V(0., 0., 0.); lek = exp(-dt * (1.5 + 1.2 * (1. - actief)))
    for i in range(N):          # gladstrijken langs de slurf en teruglopen naar de rustige stand; geen torsie, anders draaien punt- en richtingsdoel elkaar rond
        a = A[i]; nu = a; volgend = A[min(i + 1, N - 1)]; a = meng(a, (vorig + volgend) * .5, kies(i > 0, .12, .04)) * lek; A[i] = V(a.x, 0., a.z); vorig = nu; TOE[i] = TOE[i] * exp(-dt * 2.)
    if actief < .001: DO = P[N]; OFS = V(0., 0., 0.)
    if actief > .001:
        e = (doel - DO) * (1. - exp(-dt * 14. * reik * reik)); m = lengte(e); DO = DO + e * kies(m > dt * 1.5, dt * 1.5 / max(m, 1e-6), 1.); OFS = (OFS + (DO - P[N]) * (dt * 1.5 * reik)) * exp(-dt * .6); m = lengte(OFS); OFS = OFS * kies(m > .12, .12 / max(m, 1e-6), 1.); VP[0] = P[0]
        for h in range(4):
            qv = kop_q; diep = 0.; im = 0; n = V(0., 0., 1.)
            for i in range(N):
                b = meng(B[i] + A[i] + TOE[i], SL[i], houd * kies(i >= houd_plek * N, 1., 0.)) * kies(i < N - 1, 1., 0.); bx = klem(b.x, -MAXB[i], MAXB[i]) + RX[i]; m = sqrt(bx * bx + b.z * b.z); g = kies(m > MAXB[i], MAXB[i] / max(m, 1e-6), 1.); qv = qv * QR[i] * as_hoek(V(bx * g - RX[i], b.y, b.z * g)); VQ[i] = qv; VP[i + 1] = VP[i] + draai(qv, V(0., L0[i] * (1. + rek), 0.))
                d1 = Y1[i + 1] - dot(X1[i + 1], VP[i + 1]); d2 = Y2[i + 1] - dot(X2[i + 1], VP[i + 1])
                if d1 > diep: diep = d1; im = i + 1; n = X1[i + 1]
                if d2 > diep: diep = d2; im = i + 1; n = X2[i + 1]
            if h < 3:
                if diep > .004:          # de diepste knoop uit het contactvlak duwen; daarna zoekt de punt zijn doel weer op
                    top = VP[im]; m = .01
                    for i in range(im): r = cross(top - VP[i], n); m = m + dot(r, r) * DW[i]
                    for i in range(im): A[i] = A[i] + draai(inv(VQ[i]), cross(top - VP[i], n)) * (DW[i] * min(diep, .10) * .8 / m)
                if wijs > .001:
                    w = cross(draai(VQ[N - 1], V(0., 1., 0.)), doel_richting) * (wijs * .25)
                    for i in range(N): u = (i + .5) / N; A[i] = A[i] + draai(inv(VQ[i]), w) * zacht(u, .55, .90) * .35
                top = VP[N]; e = DO + OFS - top; m = lengte(e); e = e * (kies(m > .10, .10 / max(m, 1e-6), 1.) * reik * .7); xx = .004; yy = .004; zz = .004; xy = 0.; xz = 0.; yz = 0.
                for i in range(N):
                    r = top - VP[i]; g = DW[i] * (1. - houd * kies(i >= houd_plek * N, 1., 0.)); xx = xx + g * (r.y * r.y + r.z * r.z); yy = yy + g * (r.x * r.x + r.z * r.z); zz = zz + g * (r.x * r.x + r.y * r.y); xy = xy - g * r.x * r.y; xz = xz - g * r.x * r.z; yz = yz - g * r.y * r.z
                a1 = yy * zz - yz * yz; a2 = xz * yz - xy * zz; a3 = xy * yz - xz * yy; det = xx * a1 + xy * a2 + xz * a3
                f = V((a1 * e.x + a2 * e.y + a3 * e.z) / det, (a2 * e.x + (xx * zz - xz * xz) * e.y + (xy * xz - xx * yz) * e.z) / det, (a3 * e.x + (xy * xz - xx * yz) * e.y + (xx * yy - xy * xy) * e.z) / det)
                for i in range(N): a = A[i] + draai(inv(VQ[i]), cross(top - VP[i], f)) * (DW[i] * (1. - houd * kies(i >= houd_plek * N, 1., 0.))); m = lengte(a); A[i] = a * kies(m > MAXB[i], MAXB[i] / max(m, 1e-6), 1.)
    # ---- 4 contact zoeken: per knoop de twee dichtste vlakken, eerst de grond
    TEL = TEL + 1
    if houd < .001:          # de vorm zoals hij nu echt is, met alles wat contact eraan verbogen heeft
        qv = kop_q
        for i in range(N): r = draai(inv(qv * QR[i]), draai(QS[i], V(0., 1., 0.))); m = sqrt(r.x * r.x + r.z * r.z); g = kies(m > .001, acos(klem(r.y, -1., 1.)) / max(m, 1e-6), 1.); SL[i] = V(r.z * g, B[i].y + A[i].y + TOE[i].y, -r.x * g); qv = QS[i]
    for i in range(N + 1):
        DR[i] = 0.
        if (i + TEL) % om == 0 or TEL < 3:
            p = P[i]; r0 = R[i]; n1 = GN[i]; o1 = dot(n1, GP_[i]) + r0; d1 = dot(n1, p) - o1; n2 = GM[i]; o2 = dot(n2, GQ_[i]) + r0; d2 = dot(n2, p) - o2
            for j in range(n_caps):
                if i >= CV[j]:
                    a = CA[j]; ab = CB[j] - a; t = klem(dot(p - a, ab) / max(dot(ab, ab), 1e-8), 0., 1.); q = a + ab * t; w = p - q; m = lengte(w); d = m - r0 - CR[j]
                    if d < min(d2, .08):
                        n = w * (1. / max(m, 1e-6)); o = min(dot(n, q) + r0 + CR[j], dot(n, p) + 1.5 * dt)          # hooguit 1,5 m/s terugduwen, dan schiet er niets weg
                        if d < d1: n2 = n1; o2 = o1; d2 = d1; n1 = n; o1 = o; d1 = d
                        else: n2 = n; o2 = o; d2 = d
            X1[i] = n1; Y1[i] = o1; X2[i] = n2; Y2[i] = o2          # voor de virtuele slurf: alleen de buitenwereld, niet zichzelf
            if zelf > .5:
                for j in range(i - 3):
                    w = p - P[j]; m = lengte(w); d = m - (r0 + R[j]) * .92
                    if d < min(d2, .04) and L0[min(i, N - 1)] * (i - j) > (r0 + R[j]) * 1.25:
                        n = w * (1. / max(m, 1e-6)); o = min(dot(n, P[j]) + (r0 + R[j]) * .92, dot(n, p) + .006)
                        if d < d1: n2 = n1; o2 = o1; d2 = d1; n1 = n; o1 = o; d1 = d
                        else: n2 = n; o2 = o; d2 = d
            N1[i] = n1; O1[i] = o1; N2[i] = n2; O2[i] = o2
    # ---- 5 oplossen
    koers = .7 * reik
    for k in range(ronden):
        qv = kop_q; vorig = V(0., 0., 0.)
        for i in range(N - 1):
            vast = houd * kies(i >= houd_plek * N, 1., 0.); b = meng(B[i] + A[i] + TOE[i], SL[i], vast); bx = klem(b.x, -MAXB[i], MAXB[i]) + RX[i]; m = sqrt(bx * bx + b.z * b.z); g = kies(m > MAXB[i], MAXB[i] / max(m, 1e-6), 1.); qf = qv * QR[i] * as_hoek(V(bx * g - RX[i], b.y, b.z * g)); r = draai(qf, V(0., 1., 0.))
            if koers * (1. - vast) > .001: p = eenheid(meng(r, draai(VQ[i], V(0., 1., 0.)), koers * (1. - vast))); qf = norm(tussen_vec(r, p) * qf); r = p          # wie ergens tegenaan stoot, houdt de rest op koers
            le = L0[i] * (1. + rek); a = P[i]; w = P[i + 1] - a; m = lengte(w)
            d = (r * le - w) * STIJF[i]          # buigen: de rest van de slurf krijgt een klein deel van de reactie
            if i > 0: a = a - d * .12; P[i] = a
            p = P[i + 1] + d * .88; w = p - a; m = max(lengte(w), 1e-6); p = a + w * (klem(m, le * .93, le * 1.07) / m)
            for h in range(2):          # contact
                n = kies(h == 0, N1[i + 1], N2[i + 1]); o = kies(h == 0, O1[i + 1], O2[i + 1]); d1 = o - dot(n, p)
                if d1 > 0.: p = p + n * min(d1, .03); DR[i + 1] = max(DR[i + 1], d1); PL[i + 1] = n
            P[i + 1] = p; w = eenheid(p - a); qv = norm(tussen_vec(r, w) * qf); QS[i] = qv
            if k == ronden - 1 and DR[i] + DR[i + 1] > 0.: TOE[i] = TOE[i] + draai(inv(qf), cross(r, w)) * (min(1., dt * 8.) * (1. - .8 * reik))          # spieren geven mee waar de slurf ergens tegenaan ligt
        q = QS[N - 2] * QR[N - 1]; QS[N - 1] = q; p = P[N - 1] + draai(q, V(0., L0[N - 1], 0.))          # palm tot grijppunt is star
        for h in range(2):
            n = kies(h == 0, N1[N], N2[N]); d1 = kies(h == 0, O1[N], O2[N]) - dot(n, p)
            if d1 > 0.: a = n * min(d1, .03); p = p + a; P[N - 1] = P[N - 1] + a; DR[N] = max(DR[N], d1); PL[N] = n
        P[N] = p
    # ---- 6 snelheid met wrijving, en de schaal per stuk
    for i in range(N + 1):
        v = P[i] - S[i]; n = PL[i]; g = kies(DR[i] > 0., max(dot(v, n), 0.), 0.); t = v - n * g; m = lengte(t); d1 = min(lengte(W[i]) + 45. * dt, 3.) * dt          # optrekken met hooguit 45 m/s2 tot 3 m/s: klapt de vorm om, dan zwaait de punt in plaats van te springen. Wegduwen door contact blijft vrij
        if m > d1: t = t * (d1 / m)
        v = t + n * g; m = lengte(v)
        if m > 5.1 * dt: v = v * (5.1 * dt / m)
        P[i] = S[i] + v
        if DR[i] > 0.: n = PL[i]; g = dot(v, n); t = v - n * g; m = lengte(t); t = t * (1. - min(1., wrijving * (DR[i] + .002) / max(m, 1e-6))); P[i] = kies(i > 0, S[i] + n * g + t, P[i]); v = t + n * max(g, 0.) * .2
        W[i] = v * (1. / dt)
        for h in range(3):          # wie twee dingen tegelijk raakt, onthoudt er maar een; de duw van het andere verdween dan in grens en wrijving en het punt bleef in de vloer steken. De grond telt het laatst en wint
            n = kies(h == 0, N2[i], kies(h == 1, N1[i], GN[i])); d1 = kies(h == 0, O2[i], kies(h == 1, O1[i], dot(GN[i], GP_[i]) + R[i])) - dot(n, P[i])
            if i > 0 and d1 > 0.: P[i] = P[i] + n * min(d1, .03)
    for i in range(N):          # een stuk wordt nooit korter dan 88% of langer dan 114%, ook niet als contact en snelheidsgrens elkaar tegenwerken
        w = P[i + 1] - P[i]; m = max(lengte(w), 1e-6); g = klem(m, L0[i] * .88, L0[i] * 1.14) / m; P[i + 1] = kies(abs(g - 1.) > 1e-5, P[i] + w * g, P[i + 1])
    for i in range(N):
        w = P[i + 1] - P[i]; m = lengte(w) / L0[i]; dik = klem(1. / sqrt(max(m, .2)), .85, 1.18); b = B[i] + A[i] + TOE[i]; pers = klem((DR[i] + DR[i + 1]) * 1.5, 0., .07); n = draai(inv(QS[i]), PL[i + 1]); g = klem(abs(n.x), 0., 1.); bocht = klem(lengte(V(b.x, 0., b.z)) / MAXB[i], 0., 1.) * .06; h = klem(abs(b.x) / max(abs(b.x) + abs(b.z), 1e-6), 0., 1.)
        SCH[i] = V(dik * (1. + bocht * (h - .5) * 2. * .7 + pers * (1. - 2. * g) * .6), m, dik * (1. - bocht * (h - .5) * 2. - pers * (1. - 2. * g)))
    return OUD_P, OUD_Q, KLAAR, TEL, DO, OFS


# ---- grijppunt en omgeving: losse functies die de host na of voor `stap` aanroept
INVOER2 = dict(vinger="f", duim="f", vinger_zij="f", duim_zij="f", gr_p="V", gr_n="V", gr2_p="V", gr2_n="V", n_ding="i")          # sluiten in radialen (min = open), twee grondvlakken (vloer en helling)
VAST2 = dict(FM="V[]", FR0="Q[]", FL="f[]", FD="f[]", FG="f[]", FZ="f[]", FS="f[]", FA="f[]")          # per vingerbot: plek en stand op zijn ouder, lengte, dikte, extra steunhoogte als het handvlak plat ligt, hart van de huid, sluitrichting, aandeel
LEVEL2 = dict(DIA="V[]", DIB="V[]", DIR="f[]", DIV="f[]")          # voorwerpen die gegrepen kunnen worden, als capsules; DIV 1: vastgepakt, dan staan a en b in de ruimte van het handvlak en lopen ze geen beeld achter
GEHEUGEN2 = dict(HOEK="f[]", RAAK="f[]", FP="V[]", FQ="Q[]")


def grond(N, gr_p, gr_n, gr2_p, gr2_n, RAAK, R, P, QS, GP_, GN, GQ_, GM):
    """Per knoop de twee vlakken, het dichtste eerst: vloer en helling. RAAK[2] tilt de punt op als vinger of duim anders door de grond zou gaan."""
    for i in range(N + 1):
        d1 = dot(gr_n, P[i] - gr_p); d2 = dot(gr2_n, P[i] - gr2_p); GP_[i] = kies(d1 < d2, gr_p, gr2_p); GN[i] = kies(d1 < d2, gr_n, gr2_n); GQ_[i] = kies(d1 < d2, gr2_p, gr_p); GM[i] = kies(d1 < d2, gr2_n, gr_n)
    w = eenheid(P[N] - P[N - 1]); s = dot(w, GN[N]); GP_[N] = GP_[N] + GN[N] * max(RAAK[2] - R[N], -R[N - 1] * .75 * s * s)          # staat de palm rechtop, dan voelen vinger en duim de grond zelf en mag het punt ertussen verder zakken
    GP_[N - 1] = GP_[N - 1] + GN[N - 1] * (R[N - 1] * .5 * zacht(dot(draai(QS[N - 2], V(0., 0., 1.)), GN[N - 1]), .5, .95) - R[N - 1] * .7 * s * s)          # en aan de duimkant is het handvlak dikker


def grijp(N, dt, vinger, duim, vinger_zij, duim_zij, gr_p, gr_n, n_ding, GP_, GN, FM, FR0, FL, FD, FG, FZ, FS, FA, DIA, DIB, DIR, DIV, P, QS, SCH, HOEK, RAAK, FP, FQ):
    """Vinger (botten 0-2) en duim (3-4) gaan naar hun gewenste stand en stoppen zodra hun huid een voorwerp, de vloer of elkaar raakt."""
    rest = -1.; a0 = GP_[N - 2]; n0 = GN[N - 2]; plat = dot(draai(QS[N - 2], V(0., 1., 0.)), n0); plat = (1. - plat * plat) * (1. - plat * plat)          # niet N - 1: dat vlak is opgehoogd voor het handvlak
    klemt = 0.          # wie iets vasthoudt, houdt zijn handvlak op dikte: anders verschuiven vinger en duim ten opzichte van het ding
    for t in range(n_ding): klemt = max(klemt, DIV[t])
    for k in range(2):
        wens = kies(k == 0, vinger, duim); zij = kies(k == 0, vinger_zij, duim_zij); arm = kies(k == 0, .17, .10); HOEK[k] = HOEK[k] + (wens - HOEK[k]) * (1. - exp(-dt / .07)); RAAK[k] = 0.
        for h in range(4):          # een vinger op de grond schuift naar binnen, tegen een voorwerp stopt hij
            p = P[N - 2]; q = QS[N - 2]; sc = SCH[N - 2]; sc = V(sc.x + (1. - sc.x) * klemt, sc.y, sc.z + (1. - sc.z) * klemt); diep = 0.; bodem = -1.
            for j in range(5):
                if (k == 0 and j < 3) or (k == 1 and j > 2):
                    m = FM[j]; p = p + draai(q, V(m.x * sc.x, m.y * sc.y, m.z * sc.z)); q = q * FR0[j] * as_hoek(V(FS[j] * HOEK[k] * FA[j], 0., zij * FA[j])); FP[j] = p; FQ[j] = q
                    for g in range(3):
                        c = p + draai(q, V(0., FL[j] * (.4 + .3 * g), FZ[j])); d = dot(n0, c - a0) - FD[j] - FG[j] * plat; bodem = max(bodem, -d)
                        for t in range(n_ding):
                            da = DIA[t]; db = DIB[t]; a = kies(DIV[t] > .5, P[N - 2] + draai(QS[N - 2], V(da.x, da.y * sc.y, da.z)), da); ab = kies(DIV[t] > .5, draai(QS[N - 2], V(db.x - da.x, (db.y - da.y) * sc.y, db.z - da.z)), db - da); u = klem(dot(c - a, ab) / max(dot(ab, ab), 1e-8), 0., 1.); d = lengte(c - a - ab * u) - FD[j] - DIR[t]; diep = max(diep, -d)
                        if k == 1:          # de duim stopt tegen de vinger
                            for t in range(2):
                                a = FP[t + 1]; ab = draai(FQ[t + 1], V(0., FL[t + 1], 0.)); u = klem(dot(c - a, ab) / max(dot(ab, ab), 1e-8), 0., 1.); d = lengte(c - a - ab * u) - FD[j] - FD[t + 1]; diep = max(diep, -d)
            if h == 0: RAAK[k] = diep
            if h == 3: rest = max(rest, bodem)
            if bodem > .002 and diep < .0005 and HOEK[k] < .75: HOEK[k] = HOEK[k] + min(bodem, .02) / arm * .5
            if diep > .0005: HOEK[k] = HOEK[k] - diep / arm * .8
    RAAK[2] = klem(dot(n0, P[N] - a0) + rest + .004, -.2, .25)          # de hoogte van het grijppunt waarbij de laagste top precies op de grond staat
