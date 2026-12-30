"""Interactieve kijker: maakt uit het dierprofiel de grafen voor BP_kijker (speler) en BP_kijkhud (tekst in beeld).

python tools/unreal/kijker.py NAAM profiel.json UITMAP [RIG PROEFMODULE]   schrijft kijker.dsl, kijkhud.dsl en kijker_maak.py
Voer kijker_maak.py daarna uit in een open Unreal-editor via de Unreal-verbinding (die kent call_tool). Draai vervolgens 'unreal.py showcase' voor het level.

Toetsen: WASD lopen, muis kijken, Shift rennen, spatie springen, V vliegen (E omhoog, Q omlaag), muiswiel snelheid, L licht, 1/2/3 kwaliteit, F meetgegevens, H tekst weg, P foto, R terug naar start.
Met RIG (bewegend dier) erbij: N/B volgende/vorige test, K pauze, M volgende houding, T slow motion, G vacht aan/uit, J skelet. Dat worden eigen blauwdrukken (BP_rigkijker enz.), zodat de gewone kijker gelijk blijft.
"""
import importlib, json, math, sys
from pathlib import Path
LAB = "/Game/Genesis/Lab"; LICHTNAAM = {"dag": "Neutraal daglicht", "laag": "Warm laagstaand zonlicht", "wolk": "Bewolkt winterlicht"}


def g(v): return repr(round(float(v), 5))


def rot(r):
    x, y, z = -r[0], r[1], -r[2]; return g(math.degrees(math.atan2(z, math.hypot(x, y)))), g(math.degrees(math.atan2(y, x)))


def proeven(module):
    """[(naam, leesbare tekst, [tijd per houding])] uit de proevenlijst van tools/rig."""
    sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig")); R = []
    for n, rij in importlib.import_module(module).PROEVEN.items():
        t = [a[0] for a, b in zip(rij, rij[1:] + [(0, None)]) if a[1] and a[1] != b[1]] or [rij[len(rij) // 2][0]]; R.append((n, f"{int(n[:2])}/16 {n[3:].replace('_', ' ')}", t))
    return R


def rigdeel(rig, R):
    """Grafen voor testkeuze, houding, snelheid, vacht en skelet."""
    comp = lambda i, *s: f'''(bind _ra{i} (`GameplayStatics.GetAllActorsWithTag` "dier"))
  (for _rd{i} _ra{i}
    (bind _rs{i} (`Actor.GetComponentByClass` _rd{i} "/Script/Engine.SkeletalMeshComponent"))
    ''' + "\n    ".join(q.replace("@", f"_rs{i}") for q in s) + ")"; tempo = "(select `bool` (== (`self.traag`) 0) :`true` 1.0 :`false` (select `bool` (== (`self.traag`) 1) :`true` 0.25 :`false` 0.1))"
    proef = "\n  ".join(f'''(:`{i}`
    (set `self.proefnaam` "{t}")
    {comp(i, f'(`SkeletalMeshComponent.PlayAnimation` @ "/Game/Genesis/{rig}/Bewegingen/A_{n}.A_{n}" true)', f"(`SkeletalMeshComponent.SetPlayRate` @ {tempo})")})''' for i, (n, t, _) in enumerate(R)); houding = []
    for i, (_, _, T) in enumerate(R):
        s = g(T[-1])
        for j in range(len(T) - 2, -1, -1): s = f"(select `bool` (== (`self.houding`) {j}) :`true` {g(T[j])} :`false` {s})"
        houding.append(f"(:`{i}`\n    (set `self.houding` (mod (+ (`self.houding`) 1) {len(T)}))\n    (set `self.tijd` {s}))")
    return [f"(event `ZetProef`\n  (set `self.houding` -1)\n  (set `self.loopt` true)\n  (switch `int` (`self.proef`)\n  {proef}))", f"(event `ZetHouding`\n  (switch `int` (`self.proef`)\n  " + "\n  ".join(houding) + f")\n  (set `self.loopt` false)\n  {comp(90, '(`SkeletalMeshComponent.Stop` @)', '(`SkeletalMeshComponent.SetPosition` @ (`self.tijd`) false)')})",
        f"(event `ZetTempo`\n  {comp(91, f'(`SkeletalMeshComponent.SetPlayRate` @ {tempo})', '(if (`self.loopt`) (`SkeletalMeshComponent.Play` @ true) (else (`SkeletalMeshComponent.Stop` @)))')})",
        toets("N", f"(set `self.proef` (mod (+ (`self.proef`) 1) {len(R)}))", "(`self.ZetProef`)"), toets("B", f"(set `self.proef` (mod (+ (`self.proef`) {len(R) - 1}) {len(R)}))", "(`self.ZetProef`)"), toets("K", "(set `self.loopt` (not (`self.loopt`)))", "(`self.ZetTempo`)"), toets("T", "(set `self.traag` (mod (+ (`self.traag`) 1) 3))", "(`self.ZetTempo`)"), toets("M", "(`self.ZetHouding`)"),
        toets("G", "(set `self.kaal` (not (`self.kaal`)))", '(bind _ga (`GameplayStatics.GetAllActorsWithTag` "dier"))', "(for _gd _ga", '  (`SceneComponent.SetVisibility` (`Actor.GetComponentByClass` _gd "/Script/HairStrandsCore.GroomComponent") (not (`self.kaal`)) false))'),
        toets("J", "(set `self.skelet` (not (`self.skelet`)))", "(if (`self.skelet`)", "  " + cc("ShowFlag.Bones 1"), "  (else " + cc("ShowFlag.Bones 0") + "))")]


def cc(t): return f'(`KismetSystemLibrary.ExecuteConsoleCommand` "{t}")'


def toets(k, *s): return f"(event `Key|{k}`\n  (params (Key))\n  (:`Pressed`\n    " + "\n    ".join(s) + "))"


def kijker(naam, P, rig=None, R=()):
    licht, stand = [], []; L = list(P["licht"]); Q = list(P["kwaliteit"])
    for i, n in enumerate(L):
        l = P["licht"][n]; p, y = rot(l["zonrichting"]); k = l["zonkleur"]
        licht.append(f'''(:`{i}`
    (set `self.lichtnaam` "{LICHTNAAM.get(n, n)}")
    (bind _za{i} (`GameplayStatics.GetAllActorsWithTag` "zon"))
    (for _z{i} _za{i}
      (`Actor.K2_SetActorRotation` _z{i} (struct :`Pitch` {p} :`Yaw` {y}) false)
      (bind _zc{i} (`Actor.GetComponentByClass` _z{i} "/Script/Engine.DirectionalLightComponent"))
      (`LightComponent.SetIntensity` _zc{i} {g(l["zon"])})
      (`LightComponent.SetLightColor` _zc{i} (struct :`R` {g(k[0])} :`G` {g(k[1])} :`B` {g(k[2])} :`A` 1.0) true)
      (`DirectionalLightComponent.SetLightSourceAngle` _zc{i} {g(l["zonbreed"])}))
    (bind _ka{i} (`GameplayStatics.GetAllActorsWithTag` "koepel"))
    (for _k{i} _ka{i}
      (bind _kc{i} (`Actor.GetComponentByClass` _k{i} "/Script/Engine.StaticMeshComponent"))
      (`PrimitiveComponent.SetMaterial` _kc{i} 0 "/Game/Genesis/{naam}/MI_koepel_{n}.MI_koepel_{n}"))
    (bind _ga{i} (`GameplayStatics.GetAllActorsWithTag` "grond"))
    (for _g{i} _ga{i}
      (bind _gc{i} (`Actor.GetComponentByClass` _g{i} "/Script/Engine.StaticMeshComponent"))
      (`PrimitiveComponent.SetMaterial` _gc{i} 0 "/Game/Genesis/{naam}/MI_grond_{n}.MI_grond_{n}"))
    (bind _wa{i} (`GameplayStatics.GetAllActorsOfClass` "/Script/Engine.PostProcessVolume"))
    (for _w{i} _wa{i}
      (bind _v{i} (cast `PostProcessVolume` _w{i}))
      (set `PostProcessVolume.bEnabled` _v{i} (`Actor.ActorHasTag` _w{i} "weergave_{n}"))))''')
    for i, n in enumerate(Q):
        q = P["kwaliteit"][n]; stand.append(f'''(:`{i}`
    (set `self.standnaam` "{n}: {q["tekst"]}")
    (bind _da{i} (`GameplayStatics.GetAllActorsWithTag` "dier"))
    (for _d{i} _da{i}
      (bind _h{i} (`Actor.GetComponentByClass` _d{i} "/Script/HairStrandsCore.GroomComponent"))
      (`GroomComponent.SetGroomAsset` _h{i} "/Game/Genesis/{rig or naam}/GR_{q["vacht"]}.GR_{q["vacht"]}"){"" if not rig else f"""
      (`GroomComponent.SetBindingAsset` _h{i} "/Game/Genesis/{rig}/GR_{q["vacht"]}_binding.GR_{q["vacht"]}_binding")"""})
    {chr(10).join("    " + cc(o) for o in q["opdrachten"]).strip()})''')
    stand_ = lambda n: f'(`CharacterMovementComponent.SetMovementMode` :`self` (`self.CharacterMovement`) :`NewMovementMode` "MOVE_{n}")'; as_ = lambda a, b: f'(- (`PlayerController.GetInputAnalogKeyState` _pc "{a}") (`PlayerController.GetInputAnalogKeyState` _pc "{b}"))'; schaduw = "\n  ".join(cc(f"r.HairStrands.Voxelization.DensityScale.{k} {w}") for k, w in P["vacht"]["schaduwdichtheid"].items())
    A = P["vacht"].get("lod_afstand") or []; tel = "0"
    for a in A: tel = f"(+ {tel} (select `bool` (> _af {g(a * 100)}) :`true` 1 :`false` 0))"
    # Unreal's schermmaat voor haar stopt bij 1 en ziet dichtbij geen verschil; daarom telt hier de echte afstand tot de vacht
    lod = "" if not A else f'''
  (bind _la (`GameplayStatics.GetAllActorsWithTag` "dier"))
  (for _ld _la
    (bind (_o _e _s) (`KismetSystemLibrary.GetComponentBounds` (`Actor.GetComponentByClass` _ld "/Script/HairStrandsCore.GroomComponent")))
    (bind _cp (`PlayerCameraManager.GetCameraLocation` (`GameplayStatics.GetPlayerCameraManager` 0)))
    (bind _af (`KismetMathLibrary.Vector_Distance` _cp (`KismetMathLibrary.Vector_BoundedToBox` _cp (- _o _e) (+ _o _e))))
    (bind _n {tel})
    (if (not (== _n (`self.lod`)))
      (set `self.lod` _n)
      (`KismetSystemLibrary.ExecuteConsoleCommand` (`KismetStringLibrary.Concat_StrStr` "r.HairStrands.MinLOD " (`KismetStringLibrary.Conv_IntToString` _n))){"" if not rig else """
      (`SkinnedMeshComponent.SetForcedLOD` (`Actor.GetComponentByClass` _ld "/Script/Engine.SkeletalMeshComponent") (select `bool` (> _n 2) :`true` 2 :`false` 1))"""}))'''
    return "\n\n".join([f'''(event `ZetLicht`
  (switch `int` (`self.licht`)
  ''' + "\n  ".join(licht) + "))", '''(event `ZetStand`
  (switch `int` (`self.stand`)
  ''' + "\n  ".join(stand) + "))", f'''(event `self.ReceiveBeginPlay`
  {cc("r.SetNearClipPlane 2")}
  {cc("r.AntiAliasingMethod 2")}
  {schaduw}
  (set `self.thuis` (`Actor.K2_GetActorLocation`))
  (`self.ZetLicht`)
  (`self.ZetStand`){"" if not rig else "(`self.ZetProef`)"})''', f'''(event `self.ReceiveTick` (params (DeltaSeconds))
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (bind _ren (select `bool` (`PlayerController.IsInputKeyDown` _pc "LeftShift") :`true` 2.6 :`false` 1.0))
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (* (`self.snelheid`) _ren))
  (set `CharacterMovementComponent.MaxFlySpeed` (`self.CharacterMovement`) (* (`self.snelheid`) _ren))
  (if (`PlayerController.WasInputKeyJustPressed` _pc "MouseScrollUp")
    (set `self.snelheid` (`KismetMathLibrary.FMin` (* (`self.snelheid`) 1.25) 1500.0)))
  (if (`PlayerController.WasInputKeyJustPressed` _pc "MouseScrollDown")
    (set `self.snelheid` (`KismetMathLibrary.FMax` (/ (`self.snelheid`) 1.25) 15.0)))
  (`Pawn.AddMovementInput` (select `bool` (`self.vlieg`) :`true` (`KismetMathLibrary.GetForwardVector` (`Pawn.GetControlRotation`)) :`false` (`Actor.GetActorForwardVector`)) {as_("W", "S")})
  (`Pawn.AddMovementInput` (`Actor.GetActorRightVector`) {as_("D", "A")})
  (if (`self.vlieg`)
    (`Pawn.AddMovementInput` (0 0 1) {as_("E", "Q")}))
  (bind (_dx _dy) (`PlayerController.GetInputMouseDelta` _pc))
  (`Pawn.AddControllerYawInput` (* _dx 1.0))
  (`Pawn.AddControllerPitchInput` (* _dy -1.0))
  (set `self.beeldtijd` (`KismetMathLibrary.Lerp` (`self.beeldtijd`) (`GameplayStatics.GetWorldDeltaSeconds`) 0.05)){lod})''',
        "(event `Key|SpaceBar`\n  (params (Key))\n  (:`Pressed` (`Character.Jump`))\n  (:`Released` (`Character.StopJumping`)))",
        toets("V", "(set `self.vlieg` (not (`self.vlieg`)))", "(if (`self.vlieg`)", "  " + stand_("Flying"), "  (else " + stand_("Falling") + "))"),
        toets("L", f"(set `self.licht` (mod (+ (`self.licht`) 1) {len(L)}))", "(`self.ZetLicht`)"), *[toets(w, f"(set `self.stand` {i})", "(`self.ZetStand`)") for i, w in enumerate(("One", "Two", "Three")[:len(Q)])],
        toets("F", "(set `self.meten` (not (`self.meten`)))", cc("stat unit")), toets("H", "(set `self.tekst` (not (`self.tekst`)))"), toets("P", cc("HighResShot 3840x2160")), *(rigdeel(rig, R) if rig else []), toets("R", "(`Actor.K2_SetActorLocation` :`NewLocation` (`self.thuis`) :`bTeleport` true)")]) + "\n"


def hud(P, rig=None):
    r = lambda t, y, s=1.1: f'(`HUD.DrawText` {t} (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 0.9) 24.0 {g(y)} null {g(s)})'; plus = lambda *q: q[0] if len(q) == 1 else f"(`KismetStringLibrary.Concat_StrStr` {q[0]} {plus(*q[1:])})"; K = "BP_rigkijker" if rig else "BP_kijker"; v = lambda n: f"(`{LAB}/{K}.{n}` _k)"; keuze = lambda n, a, b: f'(select `bool` {v(n)} :`true` "{a}" :`false` "{b}")'; extra = "" if not rig else "\n    " + r(plus('"Test "', v("proefnaam"), '"   |   "', keuze("loopt", "speelt", "stil"), '"   |   tempo "', f'(select `bool` (== {v("traag")} 0) :`true` "normaal" :`false` (select `bool` (== {v("traag")} 1) :`true` "1/4" :`false` "1/10"))'), 116, 1.2) + "\n    " + r('"N B test  |  K pauze  |  M volgende houding  |  T slow motion  |  G vacht aan/uit  |  J skelet"', 142, .95)
    return f'''(event `self.ReceiveDrawHUD` (params (SizeX) (SizeY))
  (bind _k (cast `{LAB}/{K}` (`HUD.GetOwningPawn`)))
  (if {v("tekst")}
    (bind _fps (`KismetMathLibrary.Round` (/ 1.0 (`KismetMathLibrary.FMax` {v("beeldtijd")} 0.0005))))
    {r(plus(v("standnaam"), '"   |   "', v("lichtnaam"), '"   |   "', "(`KismetStringLibrary.Conv_IntToString` _fps)", '" fps"'), 20, 1.3)}
    {r(plus('"Snelheid "', "(`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Round` " + v("snelheid") + "))", '" cm/s   |   "', f'(select `bool` {v("vlieg")} :`true` "vliegen (E omhoog, Q omlaag)" :`false` "lopen")'), 46)}
    {r('"WASD + muis  |  Shift rennen  |  Spatie springen  |  V vliegen  |  Muiswiel snelheid  |  R terug"', 70, .95)}
    {r('"L licht  |  1 2 3 kwaliteit  |  F meetgegevens  |  P foto  |  H tekst weg"', 90, .95)}{extra}))
'''


MAAK = '''p='{lab}/{bp[0]}'; h='{lab}/{bp[1]}'; q='{lab}/{bp[2]}'; map_=r'{map}'
import sys; sys.path.insert(0, r'{hier}')
import bouw, importlib; importlib.reload(bouw)
E=unreal.EditorAssetLibrary; B=unreal.BlueprintEditorLibrary; uit=[]
def vars_(b, d):
    for n,(t,w) in d.items():
        B.add_member_variable(b, n, B.get_basic_type_by_name(t) if t!='vector' else B.get_struct_type(unreal.Vector.static_struct())); B.set_blueprint_variable_instance_editable(b, n, True)
    B.compile_blueprint(b)
b=bouw.blauwdruk(p, unreal.Character, [('ogen', unreal.CameraComponent, dict(use_pawn_control_rotation=True, relative_location=unreal.Vector(0,0,72), field_of_view=75.))])
V=dict(licht=('int',0), stand=('int',1), vlieg=('bool',False), tekst=('bool',True), meten=('bool',False), snelheid=('real',170.), beeldtijd=('real',.016), standnaam=('string',''), lichtnaam=('string',''), lod=('int',-1), thuis=('vector',None)); V.update({extra})
c=unreal.get_default_object(E.load_blueprint_class(p))
def mist(n):
    try: c.get_editor_property(n); return False
    except Exception: return True
nieuw = {{n:w for n,w in V.items() if mist(n)}}
if nieuw: vars_(b, nieuw); c=unreal.get_default_object(E.load_blueprint_class(p))
for n,(t,w) in V.items():
    if w is not None: c.set_editor_property(n, w)
m=c.character_movement; m.set_editor_property('jump_z_velocity', 380.); m.set_editor_property('braking_deceleration_flying', 1200.); m.set_editor_property('max_acceleration', 1600.); c.capsule_component.set_capsule_size(24, 90)
b2=bouw.blauwdruk(h, unreal.HUD, []); b3=bouw.blauwdruk(q, unreal.GameModeBase, [])
for pad,f in ((p,'kijker.dsl'),(h,'kijkhud.dsl')):
    r=await call_tool('BlueprintToolsets.BlueprintDslToolset.Write', assetPath=pad+'.'+pad.split('/')[-1], dsl=open(map_+'/'+f, encoding='utf8').read()); t=str(r); uit.append(f+' '+(t[:3000] if 'rror' in t[:4000] else 'geschreven')); B.compile_blueprint(E.load_asset(pad)); uit.append('opgeslagen '+str(E.save_asset(pad)))
d=unreal.get_default_object(E.load_blueprint_class(q)); d.set_editor_property('default_pawn_class', E.load_blueprint_class(p)); d.set_editor_property('hud_class', E.load_blueprint_class(h)); uit.append('regels '+str(E.save_asset(q)))
for m in ('/Game/Genesis/{naam}','/Game/Genesis/Stoffen','{lab}'):          # weer vrijgeven, anders kunnen andere Unreal-processen deze bestanden niet opslaan
    ps=[k for k in (unreal.find_object(None, str(a).split('.')[0]) for a in E.list_assets(m, True) if not m.endswith('Lab') or 'kijk' in str(a) or '/BP_rig' in str(a)) if k]; ps and unreal.EditorLoadingAndSavingUtils.unload_packages(ps)
'\\n'.join(uit)
'''


if __name__ == "__main__":
    naam, prof, uit = sys.argv[1:4]; rig = sys.argv[4] if len(sys.argv) > 5 else None; R = proeven(sys.argv[5]) if rig else (); P = json.loads(Path(prof).read_text(encoding="utf8")); u = Path(uit).resolve(); u.mkdir(parents=True, exist_ok=True); (u / "kijker.dsl").write_text(kijker(naam, P, rig, R), encoding="utf8"); (u / "kijkhud.dsl").write_text(hud(P, rig), encoding="utf8"); (u / "kijker_maak.py").write_text(MAAK.format(lab=LAB, bp=("BP_rigkijker", "BP_righud", "BP_rigregels") if rig else ("BP_kijker", "BP_kijkhud", "BP_kijkregels"), extra="dict(proef=('int',0), houding=('int',-1), traag=('int',0), loopt=('bool',True), kaal=('bool',False), skelet=('bool',False), tijd=('real',0.), proefnaam=('string',''))" if rig else "{}", naam=naam, map=u.as_posix(), hier=Path(__file__).resolve().parent.as_posix()), encoding="utf8"); print("geschreven naar", u)
