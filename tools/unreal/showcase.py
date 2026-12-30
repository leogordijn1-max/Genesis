"""Inspectielevel voor een volledig dier (Unreal). Start: python tools/unreal/unreal.py showcase NAAM profiel.json [dier] [level]

/Game/Genesis/<NAAM>/BP_<naam>          alle netten plus vacht, klaar om te plaatsen
/Game/Genesis/Lab/L_MammothShowcase     vlakte, zon, hemelkoepel en AgX-weergave volgens lichtstand 'dag' uit het profiel
Blender en Unreal delen dezelfde getallen: zonsterkte S = lux, hemelradiantie = koepelkleur, y keert om, meters worden centimeters.
"""
import json, sys
from pathlib import Path
import unreal
sys.path.insert(0, str(Path(__file__).resolve().parent)); from unreal_hulp import EL, zet; from bouw import blauwdruk
V = unreal.Vector; LAB = "/Game/Genesis/Lab"; LEVEL = LAB + "/L_MammothShowcase"; NETTEN = ("huid", "tanden", "nagels", "ogen", "vliezen", "hoornvlies", "traanfilm")


def opruimen(bp, blijft):
    """Haalt onderdelen weg die niet meer in de lijst staan (de blauwdruk zelf blijft bestaan)."""
    S = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); B = unreal.SubobjectDataBlueprintFunctionLibrary; h = S.k2_gather_subobject_data_for_blueprint(bp); weg = [q for q in h if str(B.get_variable_name(B.get_data(q))).startswith("schil_") and str(B.get_variable_name(B.get_data(q))) not in blijft]
    if weg: S.delete_subobjects(h[0], weg, bp); unreal.BlueprintEditorLibrary.compile_blueprint(bp); EL.save_loaded_asset(bp, False); unreal.log(f"GOED  {len(weg)} oude onderdelen weg")


def dier(naam, P):
    d = f"/Game/Genesis/{naam}"; delen = []; vrij = unreal.BodyInstance(); vrij.set_editor_property("collision_profile_name", "NoCollision")
    for n in NETTEN: delen.append((n, unreal.StaticMeshComponent, dict(static_mesh=EL.load_asset(f"{d}/SM_{n}"), mobility=unreal.ComponentMobility.MOVABLE, body_instance=vrij, cast_shadow=n not in ("hoornvlies", "traanfilm"))))
    for i in range(P.get("schillen", {}).get("aantal", 0)): delen.append((f"schil_{i}", unreal.StaticMeshComponent, dict(static_mesh=EL.load_asset(f"{d}/SM_huid"), override_materials=[EL.load_asset(f"{d}/MI_schil_{i}")] * 3, mobility=unreal.ComponentMobility.MOVABLE, body_instance=vrij, cast_shadow=False, visible=False, bounds_scale=1.1)))
    if P.get("kaartproef"): delen.append(("schil_kaart", unreal.StaticMeshComponent, dict(static_mesh=EL.load_asset(f"{d}/SM_kaarten"), mobility=unreal.ComponentMobility.MOVABLE, body_instance=vrij, visible=False)))
    delen.append(("vacht", unreal.GroomComponent, dict(groom_asset=EL.load_asset(f"{d}/GR_{P['vacht'].get('standaard', 400000)}"), mobility=unreal.ComponentMobility.MOVABLE))); bp = blauwdruk(f"{d}/BP_{naam}", unreal.Actor, delen); opruimen(bp, {n for n, *_ in delen}); unreal.log("GOED  dier")


def level(naam, P, spelregels=None, LEVEL=LEVEL, dier=None):          # naam levert hemel, grond en weergave; dier is de blauwdruk die er komt te staan
    L = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); l = P["licht"]["dag"]; D = f"/Game/Genesis/{naam}"; G = "/Game/Genesis/Stoffen"
    if EL.does_asset_exist(LEVEL): L.load_level(LEVEL); [A.destroy_actor(a) for a in A.get_all_level_actors() if not isinstance(a, unreal.WorldSettings) and type(a) is not unreal.Brush]
    elif not L.new_level(LEVEL): raise RuntimeError("Level maken mislukt")
    def S(k, label, x=0, y=0, z=0, rot=None): a = A.spawn_actor_from_class(k, V(x, y, z), rot or unreal.Rotator(0, 0, 0)); a.set_actor_label(label); a.set_editor_property("tags", [label]); return a
    def vorm(label, mesh, stof, z, schaal, schaduw): a = S(unreal.StaticMeshActor, label, 0, 0, z); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(EL.load_asset(mesh)); c.set_material(0, EL.load_asset(stof)); a.set_actor_scale3d(schaal); zet(c, cast_shadow=schaduw); c.set_collision_profile_name("BlockAll" if schaduw else "NoCollision"); return a
    vorm("grond", "/Engine/BasicShapes/Cube", D + "/MI_grond_dag", -50, V(120, 120, 1), True); k = vorm("koepel", "/Engine/BasicShapes/Sphere", D + "/MI_koepel_dag", 0, V(3000, 3000, 3000), False); zet(k.static_mesh_component, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False);
    r = [-l["zonrichting"][0], l["zonrichting"][1], -l["zonrichting"][2]]; zon = S(unreal.DirectionalLight, "zon", 0, 0, 900, unreal.MathLibrary.make_rot_from_x(V(*r))); zet(zon.light_component, mobility=unreal.ComponentMobility.MOVABLE, intensity=l["zon"], light_source_angle=l["zonbreed"], atmosphere_sun_light=False, contact_shadow_length=.0); zon.light_component.set_light_color(unreal.LinearColor(*l["zonkleur"], 1), True)
    h = S(unreal.SkyLight, "hemel"); zet(h.light_component, mobility=unreal.ComponentMobility.MOVABLE, real_time_capture=True, intensity=1., lower_hemisphere_is_black=False)
    for i, n in enumerate(P["licht"]):
        pp = S(unreal.PostProcessVolume, "weergave_" + n); zet(pp, unbound=True, enabled=not i, tags=["weergave_" + n] + ([] if i else ["weergave"])); s = pp.get_editor_property("settings"); zet(s, override_auto_exposure_method=True, auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, override_auto_exposure_bias=True, auto_exposure_bias=0., override_auto_exposure_apply_physical_camera_exposure=True, auto_exposure_apply_physical_camera_exposure=False, override_motion_blur_amount=True, motion_blur_amount=0., override_bloom_intensity=True, bloom_intensity=0., override_vignette_intensity=True, vignette_intensity=0., weighted_blendables=unreal.WeightedBlendables(array=[unreal.WeightedBlendable(1., EL.load_asset(f"{D}/MI_agx_{n}"))])); pp.set_editor_property("settings", s)
    b = A.spawn_actor_from_class(EL.load_blueprint_class(f"/Game/Genesis/{dier or naam}/BP_{dier or naam}"), V(0, 0, 0)); b.set_actor_label((dier or naam).lower()); b.set_editor_property("tags", ["dier"]); S(unreal.CameraActor, "meetcamera", -600, 600, 165); st = S(unreal.PlayerStart, "start", -680, 430, 100, unreal.Rotator(roll=0, pitch=0, yaw=-34))
    W.get_editor_world().get_world_settings().set_editor_property("default_game_mode", EL.load_blueprint_class(spelregels) if spelregels and EL.does_asset_exist(spelregels) else unreal.GameModeBase)
    if not L.save_current_level(): raise RuntimeError("Level opslaan mislukt")
    unreal.log("GOED  level " + LEVEL)


def main():
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); P = json.loads(Path(a["profiel"]).read_text(encoding="utf8")); w = a["alleen"]
    if not w or "dier" in w: dier(a["naam"], P)
    if not w or "level" in w: level(a["naam"], P, LAB + "/BP_kijkregels")


if __name__ == "__main__": main()
