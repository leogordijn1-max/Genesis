"""Bewegend dier in Unreal: skeletnet met lichtere standen en correctievormen, bewegingen met krommen, stoffen, en grooms die aan de huid vastzitten.

python tools/unreal/unreal.py rig UITMAP NAAM profiel.json STATISCH DEEL ...
DEEL: kaarten | stoffen | net | beweging | groom=AANTAL | binding=AANTAL          UITMAP uit tools/rig/uitvoer.py; STATISCH = naam van het bestaande onbewogen dier, dat alleen gelezen wordt

Volgorde: kaarten, stoffen, net; daarna beweging en grooms. Het net is bewust geen Nanite: Unreal 5.9 kan grooms daar niet aan binden (GroomManager.cpp).
"""
import json, sys, time
from pathlib import Path
import unreal
HIER = Path(sys.argv[0]).resolve().parent; sys.path.insert(0, str(HIER)); import dier_stoffen as DS, dier_invoer as DI
from unreal_hulp import EL, zet, eis, bewaar, lees, schrijf_toets, variant
BOV = "/Game/Genesis/"


def fbx(pad, doel, naam, skelet=None, beweging=False):
    o = zet(unreal.FbxImportUI(), import_mesh=not beweging, import_as_skeletal=not beweging, import_materials=False, import_textures=False, import_animations=beweging, create_physics_asset=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_ANIMATION if beweging else unreal.FBXImportType.FBXIT_SKELETAL_MESH, automated_import_should_detect_type=False); skelet and o.set_editor_property("skeleton", skelet)
    if not beweging: zet(o.skeletal_mesh_import_data, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, import_morph_targets=True, use_t0_as_ref_pose=False, convert_scene=True, convert_scene_unit=True)
    t = zet(unreal.AssetImportTask(), filename=str(pad), destination_path=doel, destination_name=naam, replace_existing=True, automated=True, save=False, options=o); unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); a = EL.load_asset(f"{doel}/{naam}")
    if a is None: raise RuntimeError(f"Import mislukt: {pad}: {[str(x) for x in t.imported_object_paths]}")
    return a


def stoffen(bron, doel, vast, P):
    T = {n: {s: EL.load_asset(f"{doel}/T_{n}_{s}") for s in DS.SOORTEN} for n in ("huid_kop", "huid_lijf")}; mi = EL.load_asset(f"{vast}/T_micro"); G = P.get("stofmap", "/Game/Genesis/Stoffen"); mh = EL.load_asset(f"{G}/M_dierhuid"); W = P.get("stofwaarden", {})
    for n in T: variant(f"{doel}/MI_{n}", mh, {**T[n], "micro": mi}, {**W.get("huid", {}), **W.get(n, {})}, P.get("tinten", {}).get("huid", {}), override_subsurface_profile=True, subsurface_profile=EL.load_asset(f"{vast}/SSP_huid"))
    To = {n: {s: EL.load_asset(f"{vast}/T_{n}_{s}") for s in ("kleur", "orm")} for n in P["ogen"]["tegelnamen"]}; mo = DS.oog(f"{G}/M_oog_rig", next(iter(To.values())), True); maat = json.loads((Path(a_["statischmap"]) / "hoornvlies.json").read_text(encoding="utf8"))["kaartmaat_cm"]
    for n in To: w, t = W.get("oog", {}), P.get("tinten", {}).get("oog", {}); variant(f"{doel}/MI_{n}", mo, To[n], {**w, "breking": 0.}, t); variant(f"{doel}/MI_vlies_{n.split('_')[-1]}", mo, To[n], {**w, "breking": 1., "kaartmaat_cm": maat}, t)


def net(bron, doel, vast):
    f = json.loads((bron / "rig.json").read_text(encoding="utf8")); m = fbx(bron / "SKM.fbx", doel, "SKM"); SK = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for i in (1, 2): eis(f"lichtere stand {i}", SK.import_lod(m, i, str(bron / f"SKM_LOD{i}.fbx")) == i)
    M = list(m.get_editor_property("materials")); uit = []
    for s in M: n = str(s.get_editor_property("material_slot_name")).removeprefix("S_"); p = next((q for q in (f"{doel}/MI_{n}", *([f"{a_['rigbron']}/MI_{n}"] if a_.get("rigbron") else []), f"{vast}/MI_{n}") if EL.does_asset_exist(q)), None); eis(f"stof voor {n}", p is not None, p); uit.append(zet(unreal.SkeletalMaterial(), material_interface=EL.load_asset(p), material_slot_name=s.get_editor_property("material_slot_name")))
    # schermmaten per stand zijn vanuit Python niet te zetten; de kijker kiest de stand op echte afstand, net als bij de vacht
    m.set_editor_property("materials", uit); b = m.get_bounds(); o, e = b.origin, b.box_extent; w = f["lod0"]; g = (o.x - e.x, o.y - e.y, o.z - e.z, o.x + e.x, o.y + e.y, o.z + e.z); h = (w["min"][0], -w["max"][1], w["min"][2], w["max"][0], -w["min"][1], w["max"][2]); eis("even groot en gelijk georienteerd als in Blender", all(abs(x - y) < 1. for x, y in zip(g, h)), [round(v, 1) for v in g]); eis("correctievormen", len(m.get_all_morph_target_names()) == w["sleutels"], len(m.get_all_morph_target_names())); eis("lichtere standen", SK.get_lod_count(m) == 3, SK.get_lod_count(m)); eis("punten", True, [SK.get_num_verts(m, i) for i in range(3)]); bewaar(m); bewaar(m.get_editor_property("skeleton"))


def beweging(bron, doel):
    sk = EL.load_asset(f"{doel}/SKM").get_editor_property("skeleton"); AL = unreal.AnimationLibrary
    for p in sorted(bron.glob("A_*.fbx")):
        a = fbx(p, f"{doel}/Bewegingen", p.stem, sk, True); J = json.loads(p.with_suffix(".json").read_text(encoding="utf8")); t = [i / J["fps"] for i in range(J["beelden"])]
        for k, w in J["krommen"].items(): AL.does_curve_exist(a, k, unreal.RawCurveTrackTypes.RCT_FLOAT) and AL.remove_curve(a, k); AL.add_curve(a, k, unreal.RawCurveTrackTypes.RCT_FLOAT, False); AL.add_float_curve_keys(a, k, t, w)
        eis(p.stem, abs(a.get_play_length() - t[-1]) < .05 and all(AL.does_curve_exist(a, k, unreal.RawCurveTrackTypes.RCT_FLOAT) for k in J["krommen"]), (round(a.get_play_length(), 2), len(J["krommen"]))); bewaar(a)


a_ = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))


def main():
    a = a_; bron, doel, vast = Path(a["bron"]), BOV + a["naam"], BOV + a["statisch"]; P = json.loads(Path(a["profiel"]).read_text(encoding="utf8")); t = time.time()
    for w in a["alleen"]:
        d, _, n = w.partition("=")
        if d == "kaarten":
            for k in ("huid_kop", "huid_lijf"):
                for s in DS.SOORTEN:
                    pad = bron / f"T_{k}_{'anim_' if s == 'normaal' else ''}{s}.png"; x = lees(pad, doel, f"T_{k}_{s}"); TC = unreal.TextureCompressionSettings; zet(x, srgb=s == "kleur", compression_settings=dict(kleur=TC.TC_BC7, normaal=TC.TC_NORMALMAP, orm=TC.TC_MASKS)[s], flip_green_channel=False, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD, max_texture_size=0); eis(pad.name, x.blueprint_get_size_x() == 8192); bewaar(x)
        elif d == "stoffen": stoffen(bron, doel, vast, P)
        elif d == "net": net(bron, doel, vast)
        elif d == "beweging": beweging(bron, doel)
        elif d == "groom": DI.groom(bron, doel, n, EL.load_asset(f"{vast}/MI_vacht"), lods=P["vacht"].get("lods", {}).get(n))
        elif d == "binding":
            p = f"{doel}/GR_{n}_binding"; m = EL.load_asset(f"{doel}/SKM"); EL.does_asset_exist(p) and EL.delete_asset(p); b = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(p, EL.load_asset(f"{doel}/GR_{n}" if EL.does_asset_exist(f"{doel}/GR_{n}") else f"{a_['rigbron']}/GR_{n}"), m); eis(f"binding {n}", b is not None and b.get_editor_property("target_skeletal_mesh") == m); bewaar(b)
        else: raise SystemExit(__doc__)
    schrijf_toets(bron / f"toets-rig-{'-'.join(a['alleen']).replace('=', '')}.json", t)


main()
