"""Bouwt de loopbesturing in Unreal: een Control Rig met tools/rig/gang_kern.py (lopen) en daarachter slurf_kern.py (slurf), in dezelfde graaf.

python tools/unreal/unreal.py script tools/unreal/loop_rig.py OPDRACHT.json      {"map": "/Game/Genesis/MammoetLoop", "gang": "C:/.../gang.json", "slurf": "C:/.../slurf.json", "profiel": "mammoet", "gang_profiel": "mammoet_leeft", "los": ["kaak", "oog_L", ...], "krom": ["adem_borst", ...]}

`los`: botten die met de kop meegaan en die de host zelf draait (gXH, radialen x y z). `krom`: vormsleutels die de host zet (gXK). Beide mogen weg.
Maakt CR_Loop en ABP_Loop en hangt die als nabewerking aan het net. Alles rekent in de wereld (meters, rechtshandig); alleen SCHRIJF en `straal` rekenen om naar de ruimte van het dier.
De host zet elk beeld de actor op gPlek met koers gKoers, en geeft precies diezelfde waarden en de tijdstap gDt aan de rig (loop_spel.py). Daardoor staat een voet die in de wereld vastligt ook in beeld stil.
De grond komt uit gewone straalmetingen op alles wat het kanaal Visibility tegenhoudt: elk level werkt, zonder hoogtekaart.
"""
import ast, importlib, json, sys
from pathlib import Path
import unreal
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "rig"), str(H.parent / "rig/profielen")]
import rigvm, slurf_rig as SR, gang_kern as G
[importlib.reload(m) for m in (rigvm, SR, G)]
from slurf_rig import vec, qu, fl, rij, sleutel, VORM

VOOR = '''
def voor():
    gKoq = Q(0., 0., sin(gKoers * .5), cos(gKoers * .5)); gInq = inv(gKoq)
'''
NAAR = "V({0}.x * 100., {0}.y * -100., {0}.z * 100.)"
BOTTEN = f'''
def botten():
    for j in range(9): gDQ[j] = gRQ[j]; d = gInq * gRQ[j]; p = draai(gInq, gRP[j] - gPlek); zet_bot(gRB[j], {NAAR.format("p")}, Q(0. - d.x, d.y, 0. - d.z, d.w) * gRR[j], V(1., 1., 1.), aan)
    for j in range(gNZ):
        k = gZO[j]; pp = kies(k < 100, gRP[min(k, 8)], gZX[max(k - 100, 0)]); pq = kies(k < 100, gRQ[min(k, 8)], gZR[max(k - 100, 0)]); p = kies(k < 100, pp + draai(pq, gZP[j] - gWer[min(k, 8)]), pp); q = gZR[j]
        if j < 1: p = gZX[j] - draai(pq, gZT[j] - gZP[j]); q = pq
        d = gInq * q; p = draai(gInq, p - gPlek); zet_bot(gVB[j], {NAAR.format("p")}, Q(0. - d.x, d.y, 0. - d.z, d.w) * gVR[j], V(1., 1., 1.), aan)
    for j in range(n_los): h = gXH[j]; d = gInq * gRQ[8] * om_z(h.z) * om_y(h.y) * om_x(h.x); p = draai(gInq, gRP[8] + draai(gRQ[8], gXP[j] - gWer[8]) - gPlek); zet_bot(gXB[j], {NAAR.format("p")}, Q(0. - d.x, d.y, 0. - d.z, d.w) * gXR[j], V(1., 1., 1.), aan)
    for i in range(24): gDQ[i + 9] = gPQ[i]
    for j in range(n_poot):
        i = gPI[j]; c = i - gPV[j] * 6; d = gInq * gPQ[i]; p = draai(gInq, gPP[i] - gPlek); zet_bot(gPB[j], {NAAR.format("p")}, Q(0. - d.x, d.y, 0. - d.z, d.w) * gPR[j], kies(c > 4, gSC[gPV[j]], V(1., 1., 1.)), aan)
    for j in range(n_half):
        qo = gDQ[gHOn[j]]; qb = gDQ[gHB[j]]; d = qo * inv(qb); d = kies(d.w < 0., Q(0. - d.x, 0. - d.y, 0. - d.z, 0. - d.w), d); d = gInq * norm(norm(Q(d.x, d.y, d.z, d.w + 1.)) * qb); p = draai(gInq, gPP[gHOn[j] - 9] + draai(qo, gHV[j]) - gPlek); zet_bot(gHX[j], {NAAR.format("p")}, Q(0. - d.x, d.y, 0. - d.z, d.w) * gHR[j], V(1., 1., 1.), aan)
    for j in range(n_vorm): d = inv(gKQ[j]) * (inv(gDQ[gKA[j]]) * gDQ[gKB[j]]) * gKQ[j]; gKW[j] = klem(tan_(2. * (d.y * d.z + d.w * d.x), 1. - 2. * (d.x * d.x + d.y * d.y)) / gKH[j], 0., 1.25)
%s
'''


class Lopen:
    SCHRIJF = f'''
def schrijf():
    for i in range(N - 1): p = draai(gInq, P[i] - gPlek); q = gInq * QS[i]; zet_bot(SB[i], {NAAR.format("p")}, Q(0., 1., 0., 0.) * q * Q(0., -1., 0., 0.), SCH[i], aan)
    for j in range(5): p = draai(gInq, FP[j] - gPlek); q = gInq * FQ[j]; zet_bot(VB[j], {NAAR.format("p")}, Q(0., 1., 0., 0.) * q * Q(0., -1., 0., 0.), SCH[N - 2], aan)
'''
    def __init__(s, J, P, los=(), krom=()): s.J, s.P, s.losse, s.krommen = J, P, list(los), list(krom)
    def vooraf(s, v, n_caps):
        """Zet variabelen en blokken voor het lopen in de graaf en geeft de regels terug waarmee de slurf zijn botten in de wereld leest."""
        J, P, h = s.J, s.P, v.bp.hierarchy; isinstance(v.bp, rigvm.Droog) and h.get_controller().import_curves_from_asset(s.net.get_path_name()); K = unreal.RigElementKey; BT = unreal.RigElementType.BONE
        def rust(b): q = h.get_global_transform(K(type=BT, name=b), True).rotation; return (q.x, q.y, q.z, q.w)
        nz = len(J["gZO"]); pv = [(i * 6 + j, b) for i, p in enumerate(J["poten"]) for j, b in enumerate(p["botten"]) if b]; ix = {b: j for j, b in enumerate(J["romp"])} | {b: 9 + i for i, b in pv}; hf = [(n, ix[bo], ix[on], [a - c for a, c in zip(J["rust"][n]["p"], J["rust"][on]["p"])]) for p in J["poten"] for n, bo, on in p["half"]]
        ou = {b: q[0] for b, q in P.BOTTEN.items()}; lr = lambda b, z: f"{b}_{z}" if f"{b}_{z}" in J["rust"] else b; cor = [(f"cor_{c}_{z}", ix[lr(ou[bot + "_R"].removesuffix("_R"), z)], ix[f"{bot}_{z}"], J["rust"][f"{bot}_{z}"]["q"], hoek * 3.14159265 / 180) for c, (bot, _, hoek, *_) in P.CORRECTIES.items() for z in "LR"]
        leeg = dict(gLos=4, gS=4, gT=4, gTel=4, gVP=4, gVN=4, gVY=4, gAP=4, gAN=4, gAY=4, gDP=4, gDN=4, gDY=4, gHo=4, gRol=4, gRl=4, gLast=4, gDruk=4, gRek=4, gUit=4, gDF=4, gDV=4, gRP=9, gRQ=9, gPP=24, gPQ=24, gSC=4, gZX=nz, gZV=nz, gZR=nz, gZB=nz, gHk=16, gAct=16); W = {k: J[k] for k in G.GVAST} | dict(gNZ=nz, gVar=1., gSpier=1., gVeer=1., gDt=1 / 60, gRem=.6)
        eigen = dict(gGrz=("f", None), gKoq=("Q", None), gInq=("Q", None), gDQ=("Q[]", [(0, 0, 0, 1)] * 33), gRB=("K[]", J["romp"]), gRR=("Q[]", [rust(b) for b in J["romp"]]), gVB=("K[]", J["veren"]), gVR=("Q[]", [rust(b) for b in J["veren"]]), gPI=("i[]", [i for i, _ in pv]), gPV=("i[]", [i // 6 for i, _ in pv]), gPB=("K[]", [b for _, b in pv]), gPR=("Q[]", [rust(b) for _, b in pv]),
            gHX=("K[]", [q[0] for q in hf]), gHB=("i[]", [q[1] for q in hf]), gHOn=("i[]", [q[2] for q in hf]), gHV=("V[]", [q[3] for q in hf]), gHR=("Q[]", [rust(q[0]) for q in hf]), gKA=("i[]", [q[1] for q in cor]), gKB=("i[]", [q[2] for q in cor]), gKQ=("Q[]", [q[3] for q in cor]), gKH=("f[]", [q[4] for q in cor]), gKW=("f[]", [0.] * len(cor)),
            **(dict(gXB=("K[]", s.losse), gXP=("V[]", [J["rust"][b]["p"] for b in s.losse]), gXR=("Q[]", [rust(b) for b in s.losse]), gXH=("V[]", [(0, 0, 0)] * len(s.losse))) if s.losse else {}), **(dict(gXK=("f[]", [0.] * len(s.krommen))) if s.krommen else {}))
        def lid(k, so, w):
            f, nul = VORM[so[0]]
            if w is None: w = [nul] * leeg[k] if so.endswith("[]") else nul
            v.lid(k, so, rij(f, w) if so.endswith("[]") else f(w))
        for d in (G.GINVOER, G.GVAST, G.GGEHEUGEN): [lid(k, so, W.get(k)) for k, so in d.items()]
        [lid(k, so, w) for k, (so, w) in eigen.items()]; v.vast.update(n_poot=len(pv), n_half=len(hf), n_vorm=len(cor), n_los=len(s.losse)); v.vast.pop("gNZ", None)
        spier = [f"spier_{k}_{w}_{z}" for w, k in s.SP for z in "LR"]; si = [(dict(L=0, R=2)[z] + (w == "voor")) * 4 + k for w, k in s.SP for z in "LR"]; namen = [q[0] for q in cor] + spier + s.krommen
        def straal(t, a):
            n = t.blok("/Script/ControlRig.RigUnit_LineTraceByTraceChannel"); t.leg(a[0], n + ".Start"); t.leg(a[1], n + ".End"); return t.roep("kies", [("b", n + ".bHit"), ("f", n + ".HitLocation.Z"), ("f", 0.)])
        def bodem(t, a):
            u = lambda e, **l: (t.lokaal.append({**(t.lokaal[-1] if t.lokaal else {}), **l}), t.u(ast.parse(e, mode="eval").body), t.lokaal.pop())[1]; ra = u("draai(gInq, p - gPlek)", p=a[0]); return u("straal(V(ra.x * 100., ra.y * -100., ra.z * 100. + 160.), V(ra.x * 100., ra.y * -100., ra.z * 100. - 250.)) * .01 + gPlek.z", ra=ra)
        def krom(t, a): n = t.blok("/Script/ControlRig.RigUnit_SetCurveValue"); t.c.set_pin_default_value(n + ".Curve", namen[a[0][1]], True, False); t.leg(a[1], n + ".Value"); e = SR.uitvoerpin(t, n); t.keten(n, e, e)
        v.eigen = {**v.eigen, "straal": straal, "bodem_z": bodem, "bodem_n": lambda t, a: t.roep("V", [("f", 0.), ("f", 0.), ("f", 1.)]), "krom": krom}
        kern = Path(G.__file__).read_text(encoding="utf8"); regels = "\n".join([f"    krom({i}, gKW[{i}])" for i in range(len(cor))] + [f"    krom({i + len(cor)}, gAct[{q}])" for i, q in enumerate(si)] + [f"    krom({i + len(cor) + len(spier)}, gXK[{i}])" for i in range(len(s.krommen))]); v.begin(); v.functie(VOOR, "voor"); n = v.functie(kern, "gang"); unreal.log(f"LOOP gang {n} blokken"); n = v.functie((BOTTEN if s.losse else "\n".join(r for r in BOTTEN.split("\n") if "n_los" not in r)) % regels, "botten"); unreal.log(f"LOOP met botten {n} blokken")
        return "    dt = gDt\n" + "\n".join(f"    t = bot_plek({i}); BP[{i}] = gPlek + draai(gKoq, V(t.x * .01, t.y * -.01, t.z * .01)); q = bot_stand({i}); BQ[{i}] = gKoq * (Q(0., 1., 0., 0.) * q * Q(0., -1., 0., 0.))" for i in range(n_caps)) + "\n    p = kies(KLAAR < .5, BP[0] + draai(gKoq, V(-.6, 0., 0.)), P[N]); h = max(bodem_z(p), bodem_z(p + draai(gKoq, V(gVoor * -.25, 0., 0.)))); gGrz = kies(KLAAR < .5, h, gGrz + (h - gGrz) * (1. - exp(gDt * -10.))); gr_p = V(p.x, p.y, gGrz)"


if __name__ == "__main__":
    import namen
    if (f := namen.botst()): raise SystemExit("STOP: " + "; ".join(f))
    A = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); net = unreal.load_asset(A["map"] + "/SKM"); J = json.loads(Path(A["slurf"]).read_text(encoding="utf8")); PG = importlib.import_module(A.get("gang_profiel", A["profiel"] + "_gang")); L = Lopen(json.loads(Path(A["gang"]).read_text(encoding="utf8")), importlib.import_module(A["profiel"]), A.get("los", ()), A.get("krom", ())); L.net = net; L.SP = list(PG.SPIEREN); cr = SR.maak(A["map"], J, net, L, "CR_Loop"); SR.graaf(A["map"], cr, net, "ABP_Loop")
