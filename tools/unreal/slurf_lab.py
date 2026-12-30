"""Bouwt de testomgeving voor de slurf in Unreal: voorwerpen met stof, het dier als blauwdruk en het level.

python tools/unreal/unreal.py script tools/unreal/slurf_lab.py OPDRACHT.json stoffen      {"naam": "MammoetSlurf", "rigbron": "/Game/Genesis/MammoetRig", "statisch": "MammoetV2", "level": "L_MammothTrunkLab", "profiel": "C:/.../mammoet.json", "dingen": "C:/.../dingen"}
Spelen, filmen en meten: tools/unreal/slurflab.py
"""
import json, math, sys
from pathlib import Path
import unreal
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "rig")]; import riglab, showcase as SC, proeven_slurf as PS
from unreal_hulp import EL, MP, Stof, zet, bewaar
D = "/Game/Genesis/SlurfDingen"


def stof():
    s = Stof(f"{D}/M_ding"); k = s.k("Power", dict(Base=s.k("VertexColor")), const_exponent=1.6); r = s.k("Constant", r=.82); s.uit(MP.MP_BASE_COLOR, k); s.uit(MP.MP_ROUGHNESS, r); unreal.MaterialEditingLibrary.recompile_material(s.m); bewaar(s.m); return s.m


def ding(pad, m):
    o = zet(unreal.FbxImportUI(), import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, import_animations=False, automated_import_should_detect_type=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH); zet(o.static_mesh_import_data, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE, auto_generate_collision=False, combine_meshes=True)
    t = zet(unreal.AssetImportTask(), filename=str(pad), destination_path=D, destination_name=pad.stem, replace_existing=True, automated=True, save=False, options=o); unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); a = EL.load_asset(f"{D}/{pad.stem}"); a.set_material(0, m); e = a.get_bounds().box_extent; unreal.log(f"GOED  {pad.stem} {[round(q, 1) for q in (e.x, e.y, e.z)]}"); bewaar(a); return a


def main():
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); P = json.loads(Path(a["profiel"]).read_text(encoding="utf8")); m = stof(); M = {p.stem[3:]: ding(p, m) for p in sorted(Path(a["dingen"]).glob("SM_*.fbx"))}; riglab.dier(a["naam"], P, a["rigbron"]); lv = f"{SC.LAB}/{a['level']}"; SC.level(a["statisch"], P, SC.LAB + "/BP_kijkregels", lv, a["naam"])
    A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    def zetneer(label, mesh, stof_, p, rot, schaal): x = A.spawn_actor_from_class(unreal.StaticMeshActor, p, rot); x.set_actor_label(label); x.set_editor_property("tags", [label]); c = x.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(mesh); stof_ and c.set_material(0, stof_); c.set_collision_profile_name("NoCollision"); x.set_actor_scale3d(schaal); x.set_actor_hidden_in_game(True); return x
    for n, q in M.items(): zetneer("ding_" + n, q, None, unreal.Vector(0, 0, 0), unreal.Rotator(), unreal.Vector(1, 1, 1))
    (p, n), = [q["helling"] for q in PS.P.values() if "helling" in q]; h = math.degrees(math.atan2(n[0], n[2])); L = 2.6; c = (p[0] - L / 2 * n[2], p[1], p[2] + L / 2 * n[0]); c = tuple(q - .25 * w for q, w in zip(c, n)); zetneer("helling", EL.load_asset("/Engine/BasicShapes/Cube"), EL.load_asset(f"/Game/Genesis/{a['statisch']}/MI_grond_dag"), unreal.Vector(c[0] * 100, -c[1] * 100, c[2] * 100), unreal.MathLibrary.make_rot_from_zx(unreal.Vector(n[0], -n[1], n[2]), unreal.Vector(n[2], 0, -n[0])), unreal.Vector(L, 2.6, .5))
    for i in range(1, 8): x = A.spawn_actor_from_class(EL.load_blueprint_class(SC.LAB + "/BP_plek"), unreal.Vector(900 * (i // 3), (650 if i % 3 == 1 else -650) if i % 3 else 0, 0)); x.set_actor_label(f"plek_{i}"); x.set_editor_property("tags", ["plek"])          # lege plekken voor de meting met meer dieren
    if not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(): raise RuntimeError("Level opslaan mislukt")
    unreal.log(f"GOED  {lv} met {len(M)} voorwerpen, helling {h:.0f} graden")


if __name__ == "__main__": main()
