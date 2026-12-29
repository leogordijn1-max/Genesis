"""Overdracht, deel 3 (Unreal): wezens als Blueprint per vachttechniek, de speler en twee levels. Start: python tools/unreal/unreal.py bouw NAAM [wezens levels]

/Game/Genesis/<naam>/BP_<variant>     huid plus vacht, klaar om te plaatsen
/Game/Genesis/Lab/L_meting            vlakte met licht, zonder wezens; meting.py zet ze neer
/Game/Genesis/Lab/L_testlab           hetzelfde met wezens en een speler op ooghoogte
"""
import json, sys
from pathlib import Path
import unreal

EL = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); BL = unreal.BlueprintEditorLibrary; SB = unreal.SubobjectDataBlueprintFunctionLibrary; LAB = "/Game/Genesis/Lab"
# variant: (kaarten of plukken, groom). 'lod' is de automatische mengvorm: kaarten als ondervacht, losse haren alleen dichtbij.
VARIANTEN = {"kaal": (None, None), "haar10": (None, "GR_10000"), "haar25": (None, "GR_25000"), "haar50": (None, "GR_50000"), "haar100": (None, "GR_100000"), "kaarten": ("SM_kaarten", None), "kaartnaniet": ("SM_kaarten_nanite", None), "plukken": ("SM_plukken", None), "pluknaniet": ("SM_plukken_nanite", None), "meng25": ("SM_kaarten", "GR_25000"), "lod": ("SM_onder", "GR_lod")}


def zet(o, **k):
    for n, w in k.items(): o.set_editor_property(n, w)
    return o


def blauwdruk(pad, ouder, delen, onder_eerste=False):
    """delen = [(naam, klasse, eigenschappen)]; alles hangt onder de wortel, of onder het eerste deel (een groom met binding zoekt zijn skelet bij zijn ouder).
    Een bestaande blauwdruk wordt bijgewerkt en nooit verwijderd: verwijderen terwijl een level hem gebruikt laat de editor crashen."""
    bp = EL.load_asset(pad) if EL.does_asset_exist(pad) else BL.create_blueprint_asset_with_parent(pad, ouder); S = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); h = S.k2_gather_subobject_data_for_blueprint(bp); wortel = eerste = h[0]; er = {str(SB.get_variable_name(SB.get_data(q))): q for q in h}
    for i, (naam, klasse, eigen) in enumerate(delen):
        n = er.get(naam)
        if n is None:
            n, reden = S.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=eerste if i and onder_eerste else wortel, new_class=klasse, blueprint_context=bp))
            if not SB.is_handle_valid(n): raise RuntimeError(f"{naam}: {reden}")
            S.rename_subobject(n, unreal.Text(naam))
        if not i: eerste = n
        zet(SB.get_object_for_blueprint(SB.get_data(n), bp), **eigen)
    BL.compile_blueprint(bp)
    if not EL.save_loaded_asset(bp, False): raise RuntimeError("Niet opgeslagen: " + pad)
    return bp


def wezens(naam):
    d = f"/Game/Genesis/{naam}"; geen = unreal.CollisionEnabled.NO_COLLISION
    for v, (mesh, groom) in VARIANTEN.items():
        delen = [("huid", unreal.StaticMeshComponent, dict(static_mesh=EL.load_asset(d + "/SM_huid")))]
        if mesh: delen.append(("vacht_mesh", unreal.StaticMeshComponent, dict(static_mesh=EL.load_asset(f"{d}/{mesh}"), affect_distance_field_lighting=False)))
        if groom: delen.append(("vacht_haar", unreal.GroomComponent, dict(groom_asset=EL.load_asset(f"{d}/{groom}"))))
        blauwdruk(f"{d}/BP_{v}", unreal.Actor, delen); unreal.log("GOED  wezen " + v)
    if not EL.does_asset_exist(d + "/GR_lod_binding"): return
    zelf = dict(animation_mode=unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    for v, (mesh, groom) in {"kaal_beweegt": (None, None), "haar25_beweegt": (None, "GR_25000"), "kaarten_beweegt": ("SK_kaarten", None), "lod_beweegt": ("SK_onder", "GR_lod")}.items():
        delen = [("huid", unreal.SkeletalMeshComponent, dict(skeletal_mesh_asset=EL.load_asset(d + "/SK_huid"), **zelf))]
        if mesh: delen.append(("vacht_mesh", unreal.SkeletalMeshComponent, dict(skeletal_mesh_asset=EL.load_asset(f"{d}/{mesh}"), **zelf)))
        if groom: delen.append(("vacht_haar", unreal.GroomComponent, dict(groom_asset=EL.load_asset(f"{d}/{groom}"), binding_asset=EL.load_asset(f"{d}/{groom}_binding"))))
        blauwdruk(f"{d}/BP_{v}", unreal.Actor, delen, True); unreal.log("GOED  wezen " + v)


def stof(naam, kleur, ruw):
    p = f"{LAB}/{naam}"; m = EL.load_asset(p) if EL.does_asset_exist(p) else AT.create_asset(naam, LAB, unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m); k = zet(ML.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0), parameter_name="Kleur", default_value=unreal.LinearColor(*kleur, 1)); r = zet(ML.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 200), r=ruw); w = ML.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1100, 300); n = zet(ML.create_material_expression(m, unreal.MaterialExpressionNoise, -900, 300), scale=.012, levels=3, output_min=.82, output_max=1.); q = ML.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 0)
    ML.connect_material_expressions(w, "", n, "Position"); ML.connect_material_expressions(k, "", q, "A"); ML.connect_material_expressions(n, "", q, "B"); ML.connect_material_property(q, "", unreal.MaterialProperty.MP_BASE_COLOR); ML.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS); ML.recompile_material(m); EL.save_loaded_asset(m); return m


def plekken(n):
    """Vaste opstelling binnen beeld: de eerste vlakbij, de rest in steeds verdere bogen. Zelfde plekken voor elke variant."""
    import math
    uit = [(330., 0.)]; r = 620.; 
    while len(uit) < n:
        k = max(2, int(r * 1.15 / 230)); boog = [(r * math.cos(a), r * math.sin(a)) for a in (((i + .5) / k - .5) * 1.15 for i in range(k))]; uit += boog; r += 330.
    return [(x, y, (i * 137.5) % 360) for i, (x, y) in enumerate(uit[:n])]


def level(pad, naam, speler=None):
    L = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if EL.does_asset_exist(pad): L.load_level(pad); [A.destroy_actor(a) for a in A.get_all_level_actors() if not isinstance(a, (unreal.WorldSettings, unreal.Brush))]
    elif not L.new_level(pad): raise RuntimeError("Level maken mislukt: " + pad)
    S = lambda k, x=0, y=0, z=0, p=0, g=0: A.spawn_actor_from_class(k, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=p, yaw=g))
    vloer = S(unreal.StaticMeshActor, 0, 0, -50); vloer.set_actor_label("sneeuwvlakte"); vloer.set_actor_scale3d(unreal.Vector(1500, 1500, 1)); c = vloer.static_mesh_component; c.set_static_mesh(EL.load_asset("/Engine/BasicShapes/Cube")); c.set_material(0, stof("M_sneeuw", (.62, .66, .72), .75))
    zon = S(unreal.DirectionalLight, 0, 0, 800, -24, 128); zet(zon.light_component, mobility=unreal.ComponentMobility.MOVABLE, intensity=7., use_temperature=True, temperature=5000., atmosphere_sun_light=True, light_source_angle=.7); S(unreal.SkyAtmosphere); lucht = S(unreal.SkyLight); zet(lucht.light_component, mobility=unreal.ComponentMobility.MOVABLE, real_time_capture=True, intensity=1.)
    mist = S(unreal.ExponentialHeightFog); zet(mist.component, fog_density=.012, fog_height_falloff=.15); pp = S(unreal.PostProcessVolume); zet(pp, unbound=True); s = pp.get_editor_property("settings"); zet(s, override_auto_exposure_method=True, auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, override_auto_exposure_bias=True, auto_exposure_bias=BELICHTING, override_auto_exposure_apply_physical_camera_exposure=True, auto_exposure_apply_physical_camera_exposure=False, override_motion_blur_amount=True, motion_blur_amount=0.); pp.set_editor_property("settings", s)
    if speler:
        K = EL.load_blueprint_class(f"/Game/Genesis/{naam}/BP_lod"); start = S(unreal.PlayerStart, -350, 0, 100); start.set_actor_label("start")
        for i, (x, y, g) in enumerate(plekken(10)): q = A.spawn_actor_from_class(K, unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=g)); q.set_actor_label(f"driepoot_{i:02d}"); q.set_folder_path("kudde")
        for i, v in enumerate(("haar100", "haar50", "haar25", "haar10", "kaarten", "pluknaniet", "meng25", "lod")):
            q = A.spawn_actor_from_class(EL.load_blueprint_class(f"/Game/Genesis/{naam}/BP_{v}"), unreal.Vector(-1100, -900 + i * 260, 0), unreal.Rotator(roll=0, pitch=0, yaw=20)); q.set_actor_label("vergelijk_" + v); q.set_folder_path("vergelijking"); t = S(unreal.TextRenderActor, -1000, -900 + i * 260, 175, 0, 0); zet(t.text_render, text=unreal.Text(v), horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, world_size=22., text_render_color=unreal.Color(r=20, g=30, b=60, a=255))
        W.get_editor_world().get_world_settings().set_editor_property("default_game_mode", EL.load_blueprint_class(f"{LAB}/BP_spelregels"))
    else:                       # lege plekken: tijdens het meten krijgt elke plek een wezen, want Python kan in het spel geen actoren neerzetten
        blauwdruk(f"{LAB}/BP_plek", unreal.Actor, [("wezen", unreal.ChildActorComponent, {})]); K = EL.load_blueprint_class(f"{LAB}/BP_plek"); S(unreal.CameraActor, -250, 0, 165).set_actor_label("meetcamera")
        for i, (x, y, g) in enumerate(plekken(50)): A.spawn_actor_from_class(K, unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=g)).set_actor_label(f"plek_{i:02d}")
        W.get_editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.GameModeBase)
    if not L.save_current_level(): raise RuntimeError("Level opslaan mislukt")
    unreal.log("GOED  level " + pad)


BELICHTING = 0.


def main():
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); EL.make_directory(LAB); alleen = a["alleen"]
    if not alleen or "wezens" in alleen: wezens(a["naam"])
    if not alleen or "speler" in alleen:
        if not EL.does_asset_exist(f"{LAB}/BP_speler"):
            blauwdruk(f"{LAB}/BP_speler", unreal.Character, [("ogen", unreal.CameraComponent, dict(use_pawn_control_rotation=True, relative_location=unreal.Vector(0, 0, 72), field_of_view=80.))]); b = EL.load_blueprint_class(f"{LAB}/BP_speler"); d = unreal.get_default_object(b); zet(d.character_movement, max_walk_speed=200., jump_z_velocity=380., gravity_scale=1.); d.capsule_component.set_capsule_size(30, 90); EL.save_asset(f"{LAB}/BP_speler")
        r = blauwdruk(f"{LAB}/BP_spelregels", unreal.GameModeBase, []); zet(unreal.get_default_object(EL.load_blueprint_class(f"{LAB}/BP_spelregels")), default_pawn_class=EL.load_blueprint_class(f"{LAB}/BP_speler")); EL.save_loaded_asset(r); unreal.log("GOED  speler")
    if not alleen or "levels" in alleen: level(f"{LAB}/L_meting", a["naam"]); level(f"{LAB}/L_testlab", a["naam"], True)
    unreal.log("BOUW KLAAR")


if __name__ == "__main__": main()
