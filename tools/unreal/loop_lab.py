"""Bouwt de testwereld voor het lopen: python tools/unreal/unreal.py script tools/unreal/loop_lab.py OPDRACHT.json stoffen
{"naam": "MammoetLoop", "rigbron": "/Game/Genesis/MammoetRig", "statisch": "MammoetV2", "level": "L_MammothLocomotionLab", "profiel": "C:/.../mammoet.json", "wereld": "C:/.../wereld", "wereldmap": "/Game/Genesis/LoopWereld", "terrein": "terrein", "bouw": true}
bouw false: gebruik de meshes en stoffen die al in wereldmap staan, zonder ze aan te raken.

Meshes uit tools/rig/terrein_mesh.py. Terrein, stenen en stammen botsen met hun echte driehoeken, want daar zoekt de rig de grond mee. De sneeuw botst niet: de voet zakt erin, en de sporen komen uit een klein beeld waarin het spel tekent (loop_spel.py).
"""
import json, sys
from pathlib import Path
import unreal
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "rig")]; import importlib, riglab, showcase as SC
from unreal_hulp import EL, MP, AT, Stof, zet, bewaar
A0 = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); T = importlib.import_module(A0.get("terrein", "terrein")); D = A0.get("wereldmap", "/Game/Genesis/LoopWereld"); SPOOR = (2048, 352); SX0, SX1 = getattr(T.Wereld, "SNEEUW_X", (-30., 24.)); SB = (SX1 - SX0) * 100


def stoffen():
    U = {}
    s = Stof(f"{D}/M_grond"); w = s.k("WorldPosition"); vc = s.k("VertexColor")
    def ruis(schaal, n=3): return s.k("Noise", dict(Position=w), scale=schaal, levels=n, output_min=0., output_max=1., quality=1)
    fijn = ruis(.35, 3); halm = ruis(.09, 4); k = s.maal(vc, s.lerp(s.vast(.62), s.vast(1.45), fijn), s.lerp(s.vast(.75), s.vast(1.25), halm)); t = s.tint("kleur", (1, 1, 1)); s.uit(MP.MP_BASE_COLOR, k); s.uit(MP.MP_ROUGHNESS, s.vast(.95)); s.uit(MP.MP_SPECULAR, s.vast(.2)); U["grond"] = s.klaar()
    s = Stof(f"{D}/M_steen"); w = s.k("WorldPosition"); n = s.k("Noise", dict(Position=w), scale=.25, levels=4, output_min=.6, output_max=1.4, quality=1); s.uit(MP.MP_BASE_COLOR, s.maal(s.k("VertexColor"), n)); s.uit(MP.MP_ROUGHNESS, s.vast(.85)); U["ding"] = s.klaar()
    p = f"{D}/RT_spoor"; rt = EL.load_asset(p) if EL.does_asset_exist(p) else AT.create_asset("RT_spoor", D, unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew()); zet(rt, size_x=SPOOR[0], size_y=SPOOR[1], render_target_format=unreal.TextureRenderTargetFormat.RTF_RGBA8, clear_color=unreal.LinearColor(0, 0, 0, 1), address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP); bewaar(rt)
    s = Stof(f"{D}/M_sneeuw"); w = s.k("WorldPosition"); vc = s.k("VertexColor"); y0, y1 = T.Wereld.SNEEUW; uv = s.eigen("return float2((P.x - %.1f) / %.1f, (P.y + %.1f) / %.1f);" % (SX0 * 100, SB, y1 * 100 + 60, (y1 - y0) * 100 + 120), "FLOAT2", P=w)          # Unreal y = -y
    tk = s.kaart("spoor", rt, uv, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); tk.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS); d = (vc, "B"); zak = s.eigen("float diep = T.r; float rand = T.g; return float3(0, 0, -diep * D * 17. + rand * 2.2 * saturate(D * 4.));", "FLOAT3", T=tk, D=d); s.uit(MP.MP_WORLD_POSITION_OFFSET, zak)
    s.uit(MP.MP_BASE_COLOR, s.eigen("return lerp(float3(.86, .88, .92), float3(.62, .67, .76), T.r * .7);", "FLOAT3", T=tk)); s.uit(MP.MP_ROUGHNESS, s.vast(.7)); s.uit(MP.MP_SPECULAR, s.vast(.35))
    # de helling van het spoor komt uit het spoorbeeld zelf; uit het net afgeleid zou elk driehoekje zichtbaar zijn
    b, h = SB / SPOOR[0] * 1.5, ((y1 - y0) * 100 + 120) / SPOOR[1] * 1.5; K = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): q = s.kaart("spoor", rt, s.eigen(f"return U + float2({dx * b / SB}, {dy * h / ((y1 - y0) * 100 + 120)});", "FLOAT2", U=uv), unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); q.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS); K.append(q)
    hoog = "(-%s.r * D * 17. + %s.g * 2.2 * saturate(D * 4.))"; zet(s.m, tangent_space_normal=False); s.uit(MP.MP_NORMAL, s.eigen("return normalize(N - float3((" + hoog % ("A", "A") + " - " + hoog % ("B", "B") + f") / {2 * b}, (" + hoog % ("C", "C") + " - " + hoog % ("E", "E") + f") / {2 * h}, 0));", "FLOAT3", A=K[0], B=K[1], C=K[2], E=K[3], D=d, N=s.k("VertexNormalWS"))); U["sneeuw"] = s.klaar()
    s = Stof(f"{D}/M_debug", shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, disable_depth_test=True); s.uit(MP.MP_EMISSIVE_COLOR, s.tint("kleur", (1, 1, 1))); s.uit(MP.MP_OPACITY, s.getal("dekking", .8)); U["debug"] = s.klaar()
    return U


def ding(pad, m, botst):
    o = zet(unreal.FbxImportUI(), import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, import_animations=False, automated_import_should_detect_type=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH); zet(o.static_mesh_import_data, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE, auto_generate_collision=False, combine_meshes=True)
    t = zet(unreal.AssetImportTask(), filename=str(pad), destination_path=D, destination_name=pad.stem, replace_existing=True, automated=True, save=False, options=o); unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); a = EL.load_asset(f"{D}/{pad.stem}"); a.set_material(0, m)
    if botst: b = a.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    e = a.get_bounds(); unreal.log(f"GOED  {pad.stem} midden {[round(q) for q in (e.origin.x, e.origin.y, e.origin.z)]} half {[round(q) for q in (e.box_extent.x, e.box_extent.y, e.box_extent.z)]}"); bewaar(a); return a


def main():
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); P = json.loads(Path(a["profiel"]).read_text(encoding="utf8")); ZACHT = ("sneeuw", "struik", "beweger", "voer")
    if a.get("bouw", True): U = stoffen(); M = {p.stem[3:]: ding(p, U["grond"] if "terrein" in p.stem else U["sneeuw"] if "sneeuw" in p.stem else U["ding"], p.stem.split("_")[1] not in ZACHT) for p in sorted(Path(a["wereld"]).glob("SM_*.fbx"))}
    else: U = {k: EL.load_asset(f"{D}/M_{v}") for k, v in dict(grond="grond", ding="steen", sneeuw="sneeuw", debug="debug").items()}; M = {n.split("/")[-1].split(".")[0][3:]: EL.load_asset(n.split(".")[0]) for n in EL.list_assets(D) if "/SM_" in n}
    riglab.dier(a["naam"], P, a["rigbron"]); lv = f"{SC.LAB}/{a['level']}"; SC.level(a["statisch"], P, SC.LAB + "/BP_kijkregels", lv, a["naam"]); A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for x in A.get_all_level_actors():
        if x.get_actor_label() == "grond": g = x
    c = g.static_mesh_component; c.set_static_mesh(M.pop("terrein")); c.set_material(0, U["grond"]); g.set_actor_scale3d(unreal.Vector(1, 1, 1)); g.set_actor_location(unreal.Vector(0, 0, 0), False, False); c.set_collision_profile_name("BlockAll")
    los = [(n, M.pop(n)) for n in ("beweger", "voer") if n in M]
    for n, q in [(f"voer_{i}", q) for m, q in los if m == "voer" for i in range(len(T.VOER))] + [(m, q) for m, q in los if m == "beweger"]: x = A.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -500), unreal.Rotator()); x.set_actor_label(n); x.set_editor_property("tags", [n]); k = x.static_mesh_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_static_mesh(q); k.set_collision_profile_name("NoCollision")
    for n, q in M.items(): x = A.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator()); x.set_actor_label(n); x.set_editor_property("tags", [n.split("_")[0]]); k = x.static_mesh_component; k.set_static_mesh(q); k.set_collision_profile_name("NoCollision" if n.split("_")[0] in ZACHT else "BlockAll")
    for i in range(1, 8): x = A.spawn_actor_from_class(EL.load_blueprint_class(SC.LAB + "/BP_plek"), unreal.Vector(900 * (i // 3), (650 if i % 3 == 1 else -650) if i % 3 else 0, 0)); x.set_actor_label(f"plek_{i}"); x.set_editor_property("tags", ["plek"])
    for n, vorm in [(f"db_{i}", v) for i, v in enumerate(["Sphere"] * 14 + ["Cylinder"] * 12)]: x = A.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator()); x.set_actor_label(n); x.set_editor_property("tags", [n]); k = x.static_mesh_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_static_mesh(EL.load_asset("/Engine/BasicShapes/" + vorm)); k.set_material(0, U["debug"]); k.set_collision_profile_name("NoCollision"); zet(k, cast_shadow=False); x.set_actor_hidden_in_game(True)
    if not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(): raise RuntimeError("Level opslaan mislukt")
    unreal.log(f"GOED  {lv}")


if __name__ == "__main__": main()
