"""Overdracht, deel 2 (Unreal): alles uit een uitvoermap inlezen onder /Game/Genesis/<naam> en toetsen aan overdracht.json.

Start via tools/unreal/unreal.py: python tools/unreal/unreal.py invoer UITMAP NAAM
Overschrijft alleen assets in die ene map. Schrijft toets-invoer.json naast de bestanden.
"""
import json, math, sys, time
from pathlib import Path
import unreal

ML = unreal.MaterialEditingLibrary; EL = unreal.EditorAssetLibrary; NIET = []; AT = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty
UITSLAG = []


def eis(naam, goed, extra=""): UITSLAG.append(dict(toets=naam, goed=bool(goed), waarde=str(extra))); unreal.log(("GOED  " if goed else "FOUT  ") + naam + f"  ({extra})")


def zet(o, **k):
    for n, w in k.items(): o.set_editor_property(n, w)
    return o


def bewaar(a):
    """Opslaan mislukt stil als een ander Unreal-proces het bestand vasthoudt. Dat mag niet als geslaagd gelden."""
    if not EL.save_loaded_asset(a, False): NIET.append(a.get_name())


def lees(bestand, doel, naam, opties=None):
    t = zet(unreal.AssetImportTask(), filename=str(bestand), destination_path=doel, destination_name=naam, replace_existing=True, automated=True, save=True, **({"options": opties} if opties else {})); AT.import_asset_tasks([t]); p = list(t.get_editor_property("imported_object_paths"))
    if not p: raise RuntimeError(f"Import mislukt: {bestand}")
    eigen = f"{doel}/{naam}"; return EL.load_asset(eigen if EL.does_asset_exist(eigen) else p[0])       # een skeletimport geeft ook skelet en beweging terug


def fbx_stil(nanite=False, botsing=False):
    o = zet(unreal.FbxImportUI(), import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, import_animations=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH, automated_import_should_detect_type=False)
    zet(o.static_mesh_import_data, combine_meshes=True, build_nanite=nanite, auto_generate_collision=botsing, generate_lightmap_u_vs=False, remove_degenerates=False, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, convert_scene=True, convert_scene_unit=True); return o


def fbx_bot(skelet=None, beweging=False):
    o = zet(unreal.FbxImportUI(), import_mesh=True, import_as_skeletal=True, import_materials=False, import_textures=False, import_animations=beweging, create_physics_asset=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH, automated_import_should_detect_type=False)
    if skelet: o.set_editor_property("skeleton", skelet)
    zet(o.skeletal_mesh_import_data, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, use_t0_as_ref_pose=False, convert_scene=True, convert_scene_unit=True); return o


def maten(m): b = m.get_bounding_box() if isinstance(m, unreal.StaticMesh) else None; return [round(v, 2) for v in (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)]


def kaart(pad, doel, soort):
    t = lees(pad, doel, pad.stem); C = unreal.TextureCompressionSettings
    if soort == "kleur": zet(t, srgb=True)
    elif soort == "normaal": zet(t, srgb=False, compression_settings=C.TC_NORMALMAP, flip_green_channel=False)
    elif soort == "ruw": zet(t, srgb=False, compression_settings=C.TC_MASKS)
    else: zet(t, srgb=False, compression_settings=C.TC_BC7, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE, do_scale_mips_for_alpha_coverage=True, alpha_coverage_thresholds=unreal.Vector4(0, 0, 0, .4))
    bewaar(t); return t


# ---- stoffen -------------------------------------------------------------------------------------------------
class Stof:
    """Kleine hulp om een materiaal in code op te bouwen."""
    def __init__(s, doel, naam, **eigen):
        p = f"{doel}/{naam}"
        s.m = EL.load_asset(p) if EL.does_asset_exist(p) else AT.create_asset(naam, doel, unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(s.m); zet(s.m, **eigen); s.y = 0
    def k(s, soort, **e): s.y += 120; return zet(ML.create_material_expression(s.m, getattr(unreal, "MaterialExpression" + soort), -600, s.y), **e)
    def l(s, a, au, b, bi):
        if not ML.connect_material_expressions(a, au, b, bi): raise RuntimeError(f"Verbinding mislukt: {a.get_name()}.{au} -> {b.get_name()}.{bi}")
        return b
    def u(s, a, au, prop):
        if not ML.connect_material_property(a, au, prop): raise RuntimeError(f"Uitgang mislukt: {a.get_name()}.{au} -> {prop}")
    def getal(s, naam, w): return s.k("ScalarParameter", parameter_name=naam, default_value=w)
    def tint(s, naam, w): return s.k("VectorParameter", parameter_name=naam, default_value=unreal.LinearColor(*w, 1))
    def lerp(s, a, b, f, au="", bu="", fu=""): x = s.k("LinearInterpolate"); s.l(a, au, x, "A"); s.l(b, bu, x, "B"); return s.l(f, fu, x, "Alpha")
    def maal(s, a, b, au="", bu=""): x = s.k("Multiply"); s.l(a, au, x, "A"); return s.l(b, bu, x, "B")
    def klaar(s, *gebruik):
        for g in gebruik: ML.set_material_usage(s.m, g)
        ML.layout_material_expressions(s.m); ML.recompile_material(s.m); bewaar(s.m); return s.m


WORTEL, PUNT = (.030, .017, .009), (.16, .092, .048)
WORTEL_D, PUNT_D = (.048, .031, .017), (.200, .130, .071)      # dichte vlakken missen de doorgelaten strooiing van losse haren en worden anders te rood en te donker


def stoffen(doel, T):
    U = unreal.MaterialUsage; S = unreal.MaterialShadingModel; R = {}
    # huid: gebakken kaarten; 'Vacht' mengt naar de wortelkleur zodat er geen lichte huid door dunne vacht schijnt
    s = Stof(doel, "M_huid"); st = unreal.MaterialSamplerType; a = s.k("TextureSampleParameter2D", parameter_name="Kleur", texture=T["T_kleur"]); n = s.k("TextureSampleParameter2D", parameter_name="Normaal", texture=T["T_normaal"], sampler_type=st.SAMPLERTYPE_NORMAL); r = s.k("TextureSampleParameter2D", parameter_name="Ruw", texture=T["T_ruw"], sampler_type=st.SAMPLERTYPE_MASKS)
    s.u(s.lerp(a, s.tint("Vachtkleur", tuple(.80 * x + .20 * y for x, y in zip(WORTEL_D, PUNT_D))), s.getal("Vacht", 0.), "RGB"), "", MP.MP_BASE_COLOR); s.u(s.lerp(n, s.k("Constant3Vector", constant=unreal.LinearColor(0, 0, 1, 0)), s.getal("Vlak", 0.), "RGB"), "", MP.MP_NORMAL); s.u(r, "R", MP.MP_ROUGHNESS); R["huid"] = s.klaar(U.MATUSAGE_SKELETAL_MESH, U.MATUSAGE_NANITE)
    # losse haren
    s = Stof(doel, "M_haar", shading_model=S.MSM_HAIR, two_sided=True); h = s.k("HairAttributes"); v = s.lerp(s.tint("Wortel", WORTEL), s.tint("Punt", PUNT), h, fu="U"); q = s.lerp(s.k("Constant", r=.65), s.k("Constant", r=1.35), h, fu="Seed"); s.u(s.maal(v, q), "", MP.MP_BASE_COLOR); s.u(s.getal("Ruwheid", .42), "", MP.MP_ROUGHNESS); s.u(s.getal("Glans", .35), "", MP.MP_SPECULAR); R["haar"] = s.klaar(U.MATUSAGE_HAIR_STRANDS)
    # haarkaarten: normaal van de huid op beide kanten, want het haarmateriaal maakt een platte kaart zwart. Atlas R tint, G verloop, B diepte, A dekking
    s = Stof(doel, "M_kaart", shading_model=S.MSM_DEFAULT_LIT, two_sided=True, blend_mode=unreal.BlendMode.BLEND_MASKED, opacity_mask_clip_value=.4, dithered_lod_transition=True); a = s.k("TextureSampleParameter2D", parameter_name="Haar", texture=T["T_haar"], sampler_type=st.SAMPLERTYPE_LINEAR_COLOR); c = s.k("VertexColor"); v = s.lerp(s.tint("Wortel", WORTEL_D), s.tint("Punt", PUNT_D), a, fu="G"); q = s.lerp(s.k("Constant", r=.65), s.k("Constant", r=1.35), a, fu="R"); z = s.lerp(s.k("Constant", r=.7), s.k("Constant", r=1.), a, fu="B"); p = s.lerp(s.k("Constant", r=.8), s.k("Constant", r=1.2), c, fu="R")
    s.u(s.maal(s.maal(s.maal(v, q), z), p), "", MP.MP_BASE_COLOR); s.u(s.getal("Ruwheid", .62), "", MP.MP_ROUGHNESS); s.u(s.getal("Glans", .3), "", MP.MP_SPECULAR); s.u(a, "A", MP.MP_OPACITY_MASK); s.u(s.maal(s.k("Constant3Vector", constant=unreal.LinearColor(0, 0, 1, 0)), s.k("TwoSidedSign")), "", MP.MP_NORMAL); R["kaart"] = s.klaar(U.MATUSAGE_SKELETAL_MESH, U.MATUSAGE_NANITE)
    # dichte plukken
    s = Stof(doel, "M_pluk", dithered_lod_transition=True); c = s.k("VertexColor"); v = s.lerp(s.tint("Wortel", WORTEL_D), s.tint("Punt", PUNT_D), c, fu="G"); p = s.lerp(s.k("Constant", r=.65), s.k("Constant", r=1.35), c, fu="R"); s.u(s.maal(v, p), "", MP.MP_BASE_COLOR); s.u(s.getal("Ruwheid", .72), "", MP.MP_ROUGHNESS); s.u(s.getal("Glans", .25), "", MP.MP_SPECULAR); R["pluk"] = s.klaar(U.MATUSAGE_SKELETAL_MESH, U.MATUSAGE_NANITE)
    i = f"{doel}/MI_ondervacht"; mi = EL.load_asset(i) if EL.does_asset_exist(i) else AT.create_asset("MI_ondervacht", doel, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(mi, R["huid"]); ML.set_material_instance_scalar_parameter_value(mi, "Vacht", .95); ML.set_material_instance_scalar_parameter_value(mi, "Vlak", .75); ML.update_material_instance(mi); bewaar(mi); R["onder"] = mi; return R


# ---- groom ---------------------------------------------------------------------------------------------------
def groom(pad, doel, naam, stof, breedte, lods):
    """lods = [(schermgrootte, deel haren, dikte, zichtbaar)], van dichtbij naar ver."""
    o = unreal.GroomImportOptions(); o.set_editor_property("conversion_settings", unreal.GroomConversionSettings(rotation=GROOMDRAAI, scale=GROOMSCHAAL)); g = lees(pad, doel, naam, o)
    for q in (R := list(g.get_editor_property("hair_groups_rendering"))):
        m = q.get_editor_property("geometry_settings"); zet(m, hair_width_override=True, hair_width=breedte, hair_root_scale=1., hair_tip_scale=.25); q.set_editor_property("geometry_settings", m); w = q.get_editor_property("shadow_settings"); zet(w, use_hair_raytracing_geometry=False, voxelize=True, hair_shadow_density=1.); q.set_editor_property("shadow_settings", w)
    g.set_editor_property("hair_groups_rendering", R); L = list(g.get_editor_property("hair_groups_lod"))
    for q in L: q.set_editor_property("lo_ds", [zet(unreal.HairLODSettings(), screen_size=a, curve_decimation=b, vertex_decimation=1., thickness_scale=c, visible=z, geometry_type=unreal.GroomGeometryType.STRANDS) for a, b, c, z in lods])
    g.set_editor_property("hair_groups_lod", L); zet(g, lod_mode=unreal.GroomLODMode.MANUAL); mt = list(g.get_editor_property("hair_groups_materials"))
    for q in mt: q.set_editor_property("material", stof)
    g.set_editor_property("hair_groups_materials", mt); bewaar(g); i = list(g.get_editor_property("hair_groups_info")); return g, i


# Unreal is linkshandig: y keert om. Gemeten met ijk.fbx en de grenzen van de groom, zie toets-invoer.json.
GROOMDRAAI, GROOMSCHAAL = unreal.Vector(90, 0, 0), unreal.Vector(1, -1, 1)


def main():
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); bron = Path(a["bron"]); doel = "/Game/Genesis/" + a["naam"]; feit = json.loads((bron / "overdracht.json").read_text(encoding="utf8")); t0 = time.time(); alleen = set(a.get("alleen", []))
    doe = lambda n: not alleen or n in alleen; SM = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    if doe("ijk"):
        m = lees(bron / "ijk.fbx", doel, "SM_ijk", fbx_stil()); b = maten(m); eis("schaal en assen van het ijkblok", all(abs(x - y) < .1 for x, y in zip(b, (0, -50, 0, 100, 0, 25))), b)
    if doe("stoffen"):
        T = {n: kaart(bron / f"{n}.png", doel, s) for n, s in (("T_kleur", "kleur"), ("T_normaal", "normaal"), ("T_ruw", "ruw"), ("T_haar", "haar"))}; R = stoffen(doel, T); eis("kaarten ingelezen", all(t.blueprint_get_size_x() > 0 for t in T.values()), {n: t.blueprint_get_size_x() for n, t in T.items()})
    R = {k: EL.load_asset(f"{doel}/{n}") for k, n in (("huid", "M_huid"), ("haar", "M_haar"), ("kaart", "M_kaart"), ("pluk", "M_pluk"), ("onder", "MI_ondervacht"))}
    if doe("mesh"):
        m = lees(bron / "huid.fbx", doel, "SM_huid", fbx_stil(botsing=True)); m.set_material(0, R["onder"]); bewaar(m); b = maten(m); v = feit["huid"]; w = (v["min"][0], -v["max"][1], v["min"][2], v["max"][0], -v["min"][1], v["max"][2]); eis("huid even groot als in Blender", all(abs(x - y) < .2 for x, y in zip(b, w)), b); eis("uv's van de huid", SM.get_num_uv_channels(m, 0) >= 1, SM.get_num_uv_channels(m, 0)); eis("vlakken van de huid", m.get_num_triangles(0) == v["vlakken"] * 2, m.get_num_triangles(0))
        for soort, stof in (("kaarten", R["kaart"]), ("plukken", R["pluk"]), ("onder", R["kaart"])):
            n = sum(k.startswith(soort) for k in feit["delen"]); f = [bron / f"{soort}_{i}.fbx" for i in range(n)]; m = lees(f[0], doel, f"SM_{soort}", fbx_stil())
            for i in range(1, n):
                if SM.import_lod(m, i, str(f[i])) < 0: eis(f"{soort} trap {i}", False)
            SM.set_lod_screen_sizes(m, [1., .30, .10][:n]); m.set_material(0, stof); bewaar(m); d = [m.get_num_triangles(i) for i in range(m.get_num_lods())]; eis(f"{soort}: driehoeken per trap", d == [feit["delen"][f"{soort}_{i}"]["driehoeken"] for i in range(n)], d); eis(f"{soort}: tint per hoekpunt", SM.has_vertex_colors(m))
            if soort == "onder": continue
            z = EL.duplicate_asset(m.get_path_name(), f"{doel}/SM_{soort}_nanite") if not EL.does_asset_exist(f"{doel}/SM_{soort}_nanite") else EL.load_asset(f"{doel}/SM_{soort}_nanite"); q = SM.get_nanite_settings(z); zet(q, enabled=True, shape_preservation=unreal.NaniteShapePreservation.PRESERVE_AREA); SM.set_nanite_settings(z, q); bewaar(z); eis(f"{soort}: Nanite met behoud van oppervlak", SM.get_nanite_settings(z).get_editor_property("enabled"))
    if doe("groom"):
        v = feit["haren"]
        for n in v["dichtheden"]:
            g, i = groom(bron / f"vacht_{n}.abc", doel, f"GR_{n}", R["haar"], a["breedte"][str(n)], [(1., 1., 1., True)]); k = sum(q.get_editor_property("num_curves") for q in i); eis(f"groom {n}: aantal haren", k == n, k)
        g, i = groom(bron / f"vacht_{a['lodharen']}.abc", doel, "GR_lod", R["haar"], a["breedte"][str(a["lodharen"])], [tuple(x) for x in a["lods"]]); eis("groom met trappen", len(g.get_editor_property("hair_groups_lod")[0].get_editor_property("lo_ds")) == len(a["lods"]), len(a["lods"]))
    if doe("skelet"):
        m = lees(bron / "dier.fbx", doel, "SK_huid", fbx_bot(beweging=True)); zet(m, materials=[zet(unreal.SkeletalMaterial(), material_interface=R["onder"], material_slot_name="M_huid")]); bewaar(m); sk = m.get_editor_property("skeleton"); an = [str(x) for x in EL.list_assets(doel) if str(EL.find_asset_data(str(x)).asset_class_path.asset_name) == "AnimSequence"]; eis("beweging ingelezen", len(an) == 1, an)
        for soort, stof in (("kaarten", R["kaart"]), ("plukken", R["pluk"]), ("onder", R["kaart"])):
            z = lees(bron / f"dier_{soort}_0.fbx", doel, f"SK_{soort}", fbx_bot(sk)); zet(z, materials=[zet(unreal.SkeletalMaterial(), material_interface=stof, material_slot_name="M_" + soort)]); n = sum(k.startswith(soort) for k in feit["delen"]); SK = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
            for i in range(1, n):
                if SK.import_lod(z, i, str(bron / f"dier_{soort}_{i}.fbx")) != i: eis(f"bewegende {soort} trap {i}", False)
            for i, w in enumerate((1., .30, .10)[:n]): SK.set_lod_properties(z, i, {"ScreenSize": f"(Default={w})"})
            w = [SK.get_lod_properties(z, i)["ScreenSize"] for i in range(n)]; eis(f"bewegende {soort}: wisselpunten", "0.3" in w[1] and "0.1" in w[2], w)
            bewaar(z); eis(f"bewegende {soort}: trappen", SK.get_lod_count(z) == n, SK.get_lod_count(z))
        for g in ("GR_lod", "GR_25000"):
            p = f"{doel}/{g}_binding"; EL.does_asset_exist(p) and EL.delete_asset(p); b = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(p, EL.load_asset(f"{doel}/{g}"), m); eis(f"binding {g}", b is not None and b.get_editor_property("target_skeletal_mesh") == m); bewaar(b)
    eis("alles opgeslagen", not NIET, ", ".join(NIET)); (bron / f"toets-invoer{'-' + '-'.join(sorted(alleen)) if alleen else ''}.json").write_text(json.dumps(dict(unreal=unreal.SystemLibrary.get_engine_version(), seconden=round(time.time() - t0, 1), uitslag=UITSLAG), indent=1, ensure_ascii=False), encoding="utf8"); unreal.log("INVOER KLAAR")


main()
