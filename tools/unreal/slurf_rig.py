"""Bouwt de slurfbesturing in Unreal: een Control Rig met de rekenkern uit tools/rig/slurf_kern.py, en een animatiegraaf die hem na elke beweging uitvoert.

python tools/unreal/unreal.py script tools/unreal/slurf_rig.py OPDRACHT.json      met {"map": "/Game/Genesis/MammoetSlurf", "gegevens": "C:/.../slurf.json"}

Maakt CR_Slurf en ABP_Slurf en hangt ABP_Slurf als nabewerking aan het net: elke animatie krijgt vanzelf de slurf erbij. Geen C++ nodig.
De kern rekent rechtshandig in meters, Unreal linkshandig in centimeters: plek (x,-y,z)*100, draaiing (-x,y,-z,w). Een halve draai om y aan weerszijden doet precies dat laatste. Dat gebeurt alleen in LEES en SCHRIJF hieronder.
Sturen tijdens het spel: zie `Slurf` in slurf_spel.py. Alle namen in INVOER en INVOER2 van de kern zijn variabelen van de rig, plus `aan` (0 = de slurf uit de animatie, 1 = deze besturing).
"""
import json, os, sys, time
from pathlib import Path
import unreal
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "rig")]
import importlib, rigvm, slurf_kern as K
[importlib.reload(m) for m in (rigvm, K)]
EL, BL = unreal.EditorAssetLibrary, unreal.BlueprintEditorLibrary
EXTRA = 12          # zoveel losse obstakels kan de host tegelijk doorgeven
DINGEN = 4

LEES = '''
def lees():
    dt = klem(tijdstap(), .001, .034) * tempo
%s
    kop_p = BP[0]; kop_q = BQ[0]
    for j in range(n_vast): CA[j] = BP[CBOT[j]] + draai(BQ[CBOT[j]], CAL[j]); CB[j] = BP[CBOT[j]] + draai(BQ[CBOT[j]], CBL[j])
    for j in range(n_extra): CA[n_vast + j] = XA[j]; CB[n_vast + j] = XB[j]; CR[n_vast + j] = XR[j]; CV[n_vast + j] = XV[j]
    n_caps = n_vast + n_extra
'''
SCHRIJF = '''
def schrijf():
    for i in range(N - 1): p = P[i]; q = QS[i]; zet_bot(SB[i], V(p.x * 100., p.y * -100., p.z * 100.), Q(0., 1., 0., 0.) * q * Q(0., -1., 0., 0.), SCH[i], aan)
    for j in range(5): p = FP[j]; q = FQ[j]; zet_bot(VB[j], V(p.x * 100., p.y * -100., p.z * 100.), Q(0., 1., 0., 0.) * q * Q(0., -1., 0., 0.), SCH[N - 2], aan)
'''


def uitvoerpin(s, n): return "ExecuteContext" if isinstance(getattr(s.c, "_c", s.c), rigvm.Droog) else next(p.get_name() for p in s.c.get_graph().find_node_by_name(n).get_pins() if "ExecuteContext" in p.get_cpp_type())


def tijdstap(s, a): n = s.blok("/Script/RigVM.RigVMFunction_GetDeltaTime"); return ("f", n + ".Result")


def zet_bot(s, a):
    n = s.blok("/Script/ControlRig.RigUnit_SetTransform"); [s.leg(w, f"{n}.{p}") for w, p in zip(a, ("Item", "Value.Translation", "Value.Rotation", "Value.Scale3D", "Weight"))]; s.c.set_pin_default_value(n + ".bPropagateToChildren", "True", True, False); e = uitvoerpin(s, n); s.keten(n, e, e); return None


def lees_bot(botten):
    def f(s, a):
        k = ("bot", a[0][1])
        if k not in s.cache: n = s.blok("/Script/ControlRig.RigUnit_GetTransform"); s.c.set_pin_default_value(n + ".Item", f'(Type=Bone,Name="{botten[a[0][1]]}")', True, False); s.cache[k] = n + ".Transform"
        return k
    return lambda s, a: ("V", s.cache[f(s, a)] + ".Translation"), lambda s, a: ("Q", s.cache[f(s, a)] + ".Rotation")


vec = lambda a: "(X=%.6f,Y=%.6f,Z=%.6f)" % tuple(a); qu = lambda a: "(X=%.7f,Y=%.7f,Z=%.7f,W=%.7f)" % tuple(a); fl = lambda x: "%.6f" % x; rij = lambda f, A: "(" + ",".join(f(a) for a in A) + ")"
sleutel = lambda n: f'(Type=Bone,Name="{n}")'
VORM = {"V": (vec, (0, 0, 0)), "Q": (qu, (0, 0, 0, 1)), "f": (fl, 0.), "i": (str, 0), "K": (sleutel, "")}
RUST = dict(tonus=.7, traag=.6, zwaar=1., wrijving=.6, golf_plek=.5, knik_plek=.7, zelf=1., dt=1 / 60, ronden=6, om=1, doel_richting=(0, 0, -1), gr_n=(0, 0, 1), gr2_n=(0, 0, 1), gr2_p=(0, 0, -50), aan=1., tempo=1.)


def maak(map_, J, net, lopen=None, naam="CR_Slurf"):
    """lopen: object uit loop_rig.py dat voor de slurf nog blokken toevoegt; dan rekent alles in de wereld in plaats van in de ruimte van het dier."""
    t = time.time(); pad = f"{map_}/{naam}"; N, nc = J["N"], len(J["caps"])
    if EL.does_asset_exist(pad): EL.delete_asset(pad)
    bp = unreal.ControlRigBlueprintFactory.create_new_control_rig_asset(pad); bp.set_auto_vm_recompile(False); bp.hierarchy.get_controller().import_bones_from_asset(net.get_path_name()); bp.set_preview_mesh(net)
    botten = [J["kop"]] + sorted({c["bot"] for c in J["caps"]} - {J["kop"]}); nul = dict(P=N + 1, W=N + 1, S=N + 1, QS=N, B=N, A=N, N1=N + 1, N2=N + 1, O1=N + 1, O2=N + 1, X1=N + 1, X2=N + 1, Y1=N + 1, Y2=N + 1, DR=N + 1, PL=N + 1, SCH=N, TOE=N, SL=N, VP=N + 1, VQ=N, GP_=N + 1, GN=N + 1, GQ_=N + 1, GM=N + 1, CA=nc + EXTRA, CB=nc + EXTRA, HOEK=2, RAAK=3, FP=5, FQ=5, DIA=DINGEN, DIB=DINGEN, DIR=DINGEN, DIV=DINGEN, BP=len(botten), BQ=len(botten), XA=EXTRA, XB=EXTRA, XR=EXTRA, XV=EXTRA)
    W = {k: J[k] for k in [*K.VAST, *K.VAST2]}; W |= dict(CR=[c["r"] for c in J["caps"]] + [0.] * EXTRA, CV=[c["vanaf"] for c in J["caps"]] + [0] * EXTRA, CAL=[c["a"] for c in J["caps"]], CBL=[c["b"] for c in J["caps"]], CBOT=[botten.index(c["bot"]) for c in J["caps"]], SB=J["botten"], VB=J["vingerbotten"], **RUST)
    host = dict(aan="f", tempo="f", n_extra="i", BP="V[]", BQ="Q[]", CAL="V[]", CBL="V[]", CBOT="i[]", XA="V[]", XB="V[]", XR="f[]", XV="i[]", SB="K[]", VB="K[]")
    def vul(bp, vooraf=(), prijs={}):
        v = rigvm.Vertaler(bp, vast=dict(N=N, n_vast=nc)); v.prijs = prijs; [v.lid(q, so, publiek=False) for q, so in vooraf]
        for d in (K.INVOER, K.VAST, K.LEVEL, K.GEHEUGEN, K.INVOER2, K.VAST2, K.LEVEL2, K.GEHEUGEN2, host):
            for k, so in d.items(): f, leeg = VORM[so[0]]; w = W.get(k, [leeg] * nul.get(k, 0) if so.endswith("[]") else leeg); v.lid(k, so, rij(f, w) if so.endswith("[]") else f(w))
        plek, stand = lees_bot(botten); v.eigen = dict(tijdstap=tijdstap, zet_bot=zet_bot, bot_plek=plek, bot_stand=stand); regels = "\n".join(f"    t = bot_plek({i}); BP[{i}] = V(t.x * .01, t.y * -.01, t.z * .01); q = bot_stand({i}); BQ[{i}] = Q(0., 1., 0., 0.) * q * Q(0., -1., 0., 0.)" for i in range(len(botten))); kern = Path(K.__file__).read_text(encoding="utf8")
        if lopen: regels = lopen.vooraf(v, len(botten))
        v.functie(LEES % regels, "lees") if lopen else (v.begin(), v.functie(LEES % regels, "lees")); v.functie(kern, "grond"); v.functie(kern, "stap"); v.functie(kern, "grijp"); n = v.functie(lopen.SCHRIJF if lopen else SCHRIJF, "schrijf"); return v, n
    v0 = vul(rigvm.Droog(bp))[0]; w0 = {q: so for q, so in v0.leden.items() if q.startswith("l_")}; unreal.log(f"SLURF droog gelukt, {len(w0)} hulpvariabelen, {time.time() - t:.1f} s"); v, n = vul(bp, w0.items(), v0.kosten)
    bp.recompile_vm(); EL.save_loaded_asset(bp); unreal.log(f"SLURF hele getallen: {[k for k, q in v.leden.items() if k.startswith(chr(108) + chr(95)) and q == chr(105)]}"); unreal.log(f"SLURF {naam} blokken {n} in {v.delen} delen, {time.time() - t:.1f} s {({k: round(q) for k, q in v.klok.items()})}"); return bp


def graaf(map_, bp, net, naam="ABP_Slurf"):
    pad = f"{map_}/{naam}"; net.set_editor_property("post_process_anim_blueprint", None)
    if EL.does_asset_exist(pad): EL.delete_asset(pad)
    f = unreal.AnimBlueprintFactory(); f.set_editor_property("target_skeleton", net.skeleton); a = unreal.AssetToolsHelpers.get_asset_tools().create_asset(naam, map_, unreal.AnimBlueprint, f); BL.compile_blueprint(a); EL.save_loaded_asset(a)
    o = unreal.AnimBlueprintDslToolset.get_default_object(); ref = VERWIJZING % bp.get_path_name() if VERWIJZING else ""
    r = o.call_method("Write", (f"{pad}.{naam}", f"(animgraph `AnimGraph`\n  (bind In (`LinkedInputPose`))\n  (bind Slurf (`ControlRig` :`Source` In{ref}))\n  (bind Uit (`Root` :`Result` Slurf)))\n", "")); unreal.log("SLURF graaf " + r.export_text()[:900].replace("\n", " ")); ok = BL.compile_blueprint(a); EL.save_loaded_asset(a); net.set_editor_property("post_process_anim_blueprint", a.generated_class()); EL.save_loaded_asset(net); unreal.log(f"SLURF {naam} gebouwd {ok}, nabewerking {net.get_editor_property('post_process_anim_blueprint')}"); return a


VERWIJZING = " :`ControlRigAssetReference` (struct :`BlueprintRigClass` \"%s_C\")"
if __name__ == "__main__":
    A = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); unreal.log(f"SLURF {A}"); net = unreal.load_asset(A["map"] + "/SKM"); J = json.loads(Path(A["gegevens"]).read_text(encoding="utf8"))
    cr = maak(A["map"], J, net) if A.get("rig", True) else unreal.load_asset(A["map"] + "/CR_Slurf"); graaf(A["map"], cr, net)
