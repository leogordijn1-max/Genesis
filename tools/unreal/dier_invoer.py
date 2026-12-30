"""Overdracht van een volledig dier, deel 3 (Unreal): kaarten, stoffen, netten en grooms uit huid_uit.py en vacht_usd.py inlezen en toetsen.

Start via tools/unreal/unreal.py dier UITMAP NAAM profiel.json [kaarten[=huid,tand]] [stoffen] [net[=ogen,vliezen]] [groom=AANTAL ...]
Eerst kaarten, dan stoffen; net en grooms mogen daarna in aparte processen naast elkaar. Overschrijft alleen assets in /Game/Genesis/<NAAM>.
Netten en grooms lopen via Interchange-USD, want alleen die weg neemt kleur, dikte en hemellicht per haarpunt mee.
"""
import json, sys, time
from pathlib import Path
import unreal
HIER = Path(__file__).resolve().parent if "__file__" in globals() else Path(sys.argv[0]).resolve().parent
sys.path.insert(0, str(HIER)); import dier_stoffen as DS
from unreal_hulp import EL, AT, zet, eis, bewaar, lees, schrijf_toets

BOV = "/Game/Genesis/"


def usd(bestand, doel, soort, naam):
    """Leest een USD via Interchange in een tijdelijke map en zet het ene resultaat van de gevraagde soort op zijn vaste plek."""
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.USD 1"); tijdelijk = f"{doel}/_in_{naam}"; EL.does_directory_exist(tijdelijk) and EL.delete_directory(tijdelijk)
    m = unreal.InterchangeManager.get_interchange_manager_scripted(); p = zet(unreal.ImportAssetParameters(), is_automated=True); src = unreal.InterchangeManager.create_source_data(str(bestand)); goed = m.import_asset(tijdelijk, src, p); al = [EL.load_asset(str(x)) for x in EL.list_assets(tijdelijk, True)]; wij = [a for a in al if isinstance(a, soort)]
    if len(wij) != 1: raise RuntimeError(f"{bestand}: {len(wij)} van {soort.__name__}, gelezen: {[a.get_name() for a in al]}")
    pad = f"{doel}/{naam}"; EL.does_asset_exist(pad) and EL.delete_asset(pad); gelukt = EL.rename_asset(wij[0].get_path_name(), pad); eis(f"{naam}: nieuwe versie op zijn plek", gelukt); a = EL.load_asset(pad); [EL.delete_asset(str(x)) for x in EL.list_assets(tijdelijk, True)]; EL.delete_directory(tijdelijk); return a


def net(bron, doel, naam, stoffen, nanite=True):
    f = json.loads((bron / f"{naam}.json").read_text(encoding="utf8")); m = usd(bron / f"{naam}.usdc", doel, unreal.StaticMesh, "SM_" + naam); SM = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); q = SM.get_nanite_settings(m); zet(q, enabled=nanite, fallback_percent_triangles=1. if f["driehoeken"] < 2e5 else .08); SM.set_nanite_settings(m, q)
    vak = [str(s.get_editor_property("material_slot_name")) for s in m.get_editor_property("static_materials")]
    for i, v in enumerate(vak):
        s = next((w for k, w in stoffen.items() if k in v), None); eis(f"{naam}: stof voor vak {v}", s is not None); s and m.set_material(i, s)
    b = m.get_bounding_box(); g = (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z); w = [v * 100 for v in (f["min"][0], -f["max"][1], f["min"][2], f["max"][0], -f["min"][1], f["max"][2])]; eis(f"{naam}: even groot en gelijk georienteerd als in Blender", all(abs(x - y) < .3 for x, y in zip(g, w)), [round(v, 1) for v in g]); eis(f"{naam}: driehoeken", nanite or m.get_num_triangles(0) == f["driehoeken"], f["driehoeken"]); bewaar(m); return m


def groom(bron, doel, n, stof, schaduw=1., lods=None):
    f = json.loads((bron / f"vacht_{n}.json").read_text(encoding="utf8")); g = usd(bron / f"vacht_{n}.usdc", doel, unreal.GroomAsset, f"GR_{n}"); i = g.get_editor_property("hair_groups_info"); k = sum(q.get_editor_property("num_curves") for q in i); eis(f"groom {n}: aantal haren", k == f["haren"], k); R = list(g.get_editor_property("hair_groups_rendering"))
    for q in R:
        m = q.get_editor_property("geometry_settings"); zet(m, hair_width_override=False, hair_root_scale=1., hair_tip_scale=1.); q.set_editor_property("geometry_settings", m); w = q.get_editor_property("shadow_settings"); zet(w, use_hair_raytracing_geometry=False, voxelize=True, hair_shadow_density=schaduw); q.set_editor_property("shadow_settings", w)
    g.set_editor_property("hair_groups_rendering", R); L = list(g.get_editor_property("hair_groups_lod")); lods = lods or [[1., 1., 1., True]]
    for q in L: q.set_editor_property("lo_ds", [zet(unreal.HairLODSettings(), screen_size=a, curve_decimation=b, vertex_decimation=1., thickness_scale=c, visible=z, geometry_type=unreal.GroomGeometryType.STRANDS) for a, b, c, z in lods])
    g.set_editor_property("hair_groups_lod", L); zet(g, lod_mode=unreal.GroomLODMode.MANUAL); mt = list(g.get_editor_property("hair_groups_materials")) or [unreal.HairGroupsMaterial()]
    for q in mt: q.set_editor_property("material", stof)
    g.set_editor_property("hair_groups_materials", mt); bewaar(g); eis(f"groom {n}: haarstof", all(q.get_editor_property("material") == stof for q in g.get_editor_property("hair_groups_materials"))); return g


def main():
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); bron, doel = Path(a["bron"]), BOV + a["naam"]; P = json.loads(Path(a["profiel"]).read_text(encoding="utf8")); wat = a["alleen"]; t = time.time(); tegels = [n for d in P["delen"].values() for n in d["tegelnamen"]] + P["ogen"]["tegelnamen"]
    for w in wat:
        if w.startswith("kaarten"): f = w.partition("=")[2].split(","); DS.kaarten(bron, doel, [n for n in tegels if not f[0] or n.split("_")[0] in f])
    if "stoffen" in wat: DS.stoffen(bron, doel, P, tegels)
    S = {k: EL.load_asset(f"{doel}/MI_{k}") for k in tegels + ["slijmvlies", "bindvlies", "wimpers", "traanfilm"] + ["vlies_" + n.split("_")[-1] for n in P["ogen"]["tegelnamen"]]}
    for w in wat:
        if w.split("=")[0] == "net":          # net=ogen,vliezen leest alleen die delen; de huid kost minuten
            f = w.partition("=")[2].split(",")
            for n in [q for q in (*P["delen"], "ogen", "vliezen", "hoornvlies", "traanfilm") if not f[0] or q in f]: net(bron, doel, n, S, nanite=n not in ("hoornvlies", "traanfilm"))
    if "kaartvacht" in wat: k = lees(bron / "T_lokken.png", doel, "T_lokken"); zet(k, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_BC7); bewaar(k); m = DS.variant(f"{doel}/MI_kaart", DS.haarkaart("/Game/Genesis/Stoffen/M_haarkaart", k), {}, dict(helderheid=.3, glans=.04), P["tinten"].get("vacht", {})); net(bron, doel, "kaarten", {"kaart": m})
    for w in wat:
        if w.startswith("groom="): n = w.split("=")[1]; groom(bron, doel, n, EL.load_asset(f"{doel}/MI_vacht"), lods=P["vacht"].get("lods", {}).get(n))
    schrijf_toets(bron / f"toets-{'-'.join(wat).replace('=', '')}.json", t)


if Path(sys.argv[0]).stem == "dier_invoer": main()          # ook als bibliotheek te gebruiken
