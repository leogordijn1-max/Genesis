"""Geeft de lange haren van een dier traagheid: python tools/unreal/unreal.py script tools/unreal/loop_vacht.py OPDRACHT.json      {"map": "/Game/Genesis/MammoetLoop", "bron": "/Game/Genesis/MammoetRig", "aantal": "400000", "zwaai": [0, 1], "stijf": 0.01, ...}

Maakt een eigen kopie van de vacht (de bron blijft zoals hij is). Een klein deel van de haren wordt gids en rekent mee, de rest volgt. Zwaartekracht staat uit: de vacht is al hangend gemodelleerd, dus alleen traagheid en luchtweerstand tellen.
"""
import json, sys
from pathlib import Path
import unreal
A = dict(oplosser="ANGULAR_SPRINGS", vast=False, gids=.01, stijf=5., demp=.3, lucht=.02, stap=2, rond=10, zwaai=[0, 1], maat=4); A.update(json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))); EL = unreal.EditorAssetLibrary; n = A["aantal"]; p = f"{A['map']}/GR_{n}"
if not EL.does_asset_exist(p): EL.duplicate_asset(f"{A['bron']}/GR_{n}", p)
g = EL.load_asset(p); zet = lambda o, **k: [o.set_editor_property(a, b) for a, b in k.items()] and o; OUD = g.get_editor_property("hair_groups_info")[0].get_editor_property("num_guides"); I = list(g.get_editor_property("hair_groups_interpolation"))
for q in I: s = q.get_editor_property("interpolation_settings"); zet(s, guide_type=unreal.GroomGuideType.GENERATED, hair_to_guide_density=A["gids"]); zet(q, interpolation_settings=s)
g.set_editor_property("hair_groups_interpolation", I); P = list(g.get_editor_property("hair_groups_physics"))
for i, q in enumerate(P):
    s = q.get_editor_property("solver_settings"); zet(s, enable_simulation=i in A["zwaai"], niagara_solver=getattr(unreal.GroomNiagaraSolvers, A['oplosser']), sub_steps=A["stap"], iteration_count=A["rond"], gravity_preloading=0.); f = q.get_editor_property("external_forces"); zet(f, gravity_vector=unreal.Vector(0, 0, 0), air_drag=A["lucht"]); m = q.get_editor_property("material_constraints"); b, r, c = (m.get_editor_property(k) for k in ("bend_constraint", "stretch_constraint", "collision_constraint")); zet(b, solve_bend=True, project_bend=A['vast'], bend_damping=A["demp"], bend_stiffness=A["stijf"]); zet(r, solve_stretch=True, project_stretch=True, stretch_damping=.01, stretch_stiffness=1.); zet(c, solve_collision=False, project_collision=False); zet(m, bend_constraint=b, stretch_constraint=r, collision_constraint=c); t = q.get_editor_property("strands_parameters"); zet(t, strands_size=getattr(unreal.GroomStrandsSize, f"SIZE{A['maat']}")); zet(q, solver_settings=s, external_forces=f, material_constraints=m, strands_parameters=t)
g.set_editor_property("hair_groups_physics", P); unreal.log(f"GOED  vacht {n}: gidsen {[q.get_editor_property('num_guides') for q in g.get_editor_property('hair_groups_info')]}, zwaai {A['zwaai']}"); EL.save_loaded_asset(g, False)
# De koppeling met het huidnet hangt alleen van de gidsharen af. Verwijderen en opnieuw maken in een proces geeft een verkeerde naam; haal het oude bestand dus vooraf weg.
b = p + "_binding"
if not EL.does_asset_exist(b): x = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(b, g, EL.load_asset(A["map"] + "/SKM")); EL.save_loaded_asset(x, False); unreal.log(f"GOED  binding {x.get_path_name()}")
