"""Draait slurf_kern.py buiten Unreal: voor proeven, metingen en het bakken van bewegingen in Blender. Gebruikt alleen numpy."""
import json, math
from pathlib import Path
import numpy as np
import slurf_kern as K
from slurf_kern import V, Q
from slurf_regie import STANDAARD, GRADEN, VEC


def quat(M):
    """Draaiing (x, y, z, w) uit een 3x3."""
    m = M; t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0: s = math.sqrt(t + 1) * 2; q = ((m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4)
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1 + m[i, i] - m[j, j] - m[k, k], 1e-12)) * 2; q = [0, 0, 0, (m[k, j] - m[j, k]) / s]; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s
    return K.norm(Q(*map(float, q)))


def mat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


class Slurf:
    def __init__(s, gegevens):
        s.J = J = json.loads(Path(gegevens).read_text(encoding="utf8")); N = s.N = J["N"]
        s.vast = {k: list(J[k]) for k in ("L0", "R", "GK", "GP", "TAU", "STIJF", "DEMP", "LOS", "DW", "MAXB", "RB", "RX")}; s.vast["QR"] = [Q(*q) for q in J["QR"]]; s.vast["P0"] = V(*J["P0"]); s.v2 = {k: [dict(V=V, Q=Q)[t[0]](*q) if t[0] in "VQ" else q for q in J[k]] for k, t in K.VAST2.items()}; s.wis()
    def wis(s): N = s.N; o = lambda n: [V(0., 0., 0.) for _ in range(n)]; s.g = dict(P=o(N + 1), W=o(N + 1), S=o(N + 1), QS=[Q(0, 0, 0, 1)] * N, B=o(N), A=o(N), N1=o(N + 1), N2=o(N + 1), O1=[0.] * (N + 1), O2=[0.] * (N + 1), X1=o(N + 1), X2=o(N + 1), Y1=[0.] * (N + 1), Y2=[0.] * (N + 1), DR=[0.] * (N + 1), PL=o(N + 1), SCH=o(N), TOE=o(N), SL=o(N), VP=o(N + 1), VQ=[Q(0, 0, 0, 1)] * N, GP_=o(N + 1), GN=o(N + 1), GQ_=o(N + 1), GM=o(N + 1)); s.v = dict(HOEK=[0., 0.], RAAK=[0., 0., 0.], FP=o(5), FQ=[Q(0, 0, 0, 1)] * 5); s.kop = [V(0, 0, 0), Q(0, 0, 0, 1), 0., 0, V(0, 0, 0), V(0, 0, 0)]
    def stap(s, dt, bot, invoer, voorwerpen=(), dingen=()):
        """bot: functie naam -> 4x4 in de wereld. voorwerpen: extra capsules (a, b, straal, vanaf) waar de slurf omheen moet; dingen: capsules (a, b, straal) die vinger en duim kunnen grijpen."""
        M = bot(s.J["kop"]); w = {**STANDAARD, **invoer}; w = {k: math.radians(v) if k in GRADEN else (V(*v) if k in VEC else v) for k, v in w.items()}; ca, cb, cr, cv = [], [], [], []
        for c in s.J["caps"]: B = bot(c["bot"]); ca.append(V(*(B[:3, :3] @ c["a"] + B[:3, 3]))); cb.append(V(*(B[:3, :3] @ c["b"] + B[:3, 3]))); cr.append(c["r"]); cv.append(c["vanaf"])
        for a, b, r, v in voorwerpen: ca.append(V(*a)); cb.append(V(*b)); cr.append(r); cv.append(v)
        K.grond(s.N, w["gr_p"], w["gr_n"], w["gr2_p"], w["gr2_n"], s.v["RAAK"], s.vast["R"], *(s.g[k] for k in ("P", "QS", "GP_", "GN", "GQ_", "GM")))
        s.kop = list(K.stap(s.N, dt, V(*M[:3, 3]), quat(M[:3, :3]), *(w[k] for k in list(K.INVOER)[3:-4]), len(ca), w["ronden"], w["zelf"], w["om"], *(s.vast[k] for k in K.VAST), ca, cb, cr, cv, s.g["GP_"], s.g["GN"], s.g["GQ_"], s.g["GM"], *(s.g[k] for k in list(K.GEHEUGEN)[:-6]), *s.kop))
        if s.J["vingerbotten"]: K.grijp(s.N, dt, *(w[k] for k in ("vinger", "duim", "vinger_zij", "duim_zij", "gr_p", "gr_n")), len(dingen), s.g["GP_"], s.g["GN"], *s.v2.values(), [V(*q[0]) for q in dingen], [V(*q[1]) for q in dingen], [q[2] for q in dingen], [q[3] if len(q) > 3 else 0. for q in dingen], *(s.g[k] for k in ("P", "QS", "SCH")), *s.v.values())
    # ---- uitkomst
    @property
    def P(s): return np.array([list(p) for p in s.g["P"]])
    def matrices(s):
        """4x4 per slurfbot en vingerbot in de wereld, met schaal in de kolommen (zonder het onzichtbare laatste stuk)."""
        U = []; n = len(s.J["botten"])
        for p, q, h in list(zip(s.g["P"], s.g["QS"], s.g["SCH"]))[:n] + [(p, q, s.g["SCH"][n - 1]) for p, q in zip(s.v["FP"], s.v["FQ"])]: M = np.eye(4); M[:3, :3] = mat(q) * np.array([h.x, h.y, h.z]); M[:3, 3] = list(p); U.append(M)
        return dict(zip(s.J["botten"] + s.J["vingerbotten"], U))
