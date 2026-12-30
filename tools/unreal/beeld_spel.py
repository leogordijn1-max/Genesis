"""Draait in het spel: maakt van het showcaselevel beelden met de camera's en lichtstanden uit het profiel. Gestart door beelden.py."""
import json, math, os, time, traceback
from pathlib import Path
import unreal
O = json.loads(Path(os.environ["GENESIS_BEELD"]).read_text(encoding="utf8")); P = json.loads(Path(O["profiel"]).read_text(encoding="utf8")); UIT = Path(O["uit"]); GS = unreal.GameplayStatics; V = unreal.Vector; LC = unreal.LinearColor; MID = {}; NAAM = {}


def wereld(): return unreal.find_object(None, O["level"] + "." + O["level"].split("/")[-1])
def cmd(t): unreal.SystemLibrary.execute_console_command(wereld(), t)
def met(tag): return GS.get_all_actors_with_tag(wereld(), tag)[0]


def mid(tag, i=0):
    if tag not in MID: MID[tag] = met(tag).static_mesh_component.create_dynamic_material_instance(i)
    return MID[tag]


def grondlicht(l, schaduw=.7):
    """Wat de grond terugkaatst: albedo x (zon + hemel), met een deel eraf voor de schaduw van het dier zelf. De hemelkoepel levert dit als licht van onderen."""
    r = l["zonrichting"]; c = r[2] / math.sqrt(sum(q * q for q in r)); return [a * (l["zon"] * z * c / math.pi + h) * schaduw for a, z, h in zip(l["grond"], l["zonkleur"], l["hemel"])]


def licht(n):
    l = P["licht"][n]; z = met("zon"); r = l["zonrichting"]; z.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(V(-r[0], r[1], -r[2])), False); c = z.light_component; c.set_intensity(l["zon"]); c.set_light_color(LC(*l["zonkleur"], 1), True); c.set_light_source_angle(l["zonbreed"]); k = mid("koepel")
    kk = l.get("koepel", {}) if O.get("viewerlicht") else {}
    for q in ("top", "horizon"): k.set_vector_parameter_value(q, LC(*kk.get(q, l["hemel"]), 1))
    k.set_vector_parameter_value("grond", LC(*grondlicht(l), 1))
    k.set_scalar_parameter_value("wolken", kk.get("wolken", 0.)); mid("grond").set_vector_parameter_value("kleur", LC(*l["grond"], 1)); pp = met("weergave"); s = pp.get_editor_property("settings"); m = unreal.MaterialLibrary.create_dynamic_material_instance(wereld(), unreal.load_object(None, "/Game/Genesis/Stoffen/M_agx.M_agx")); m.set_scalar_parameter_value("belichting", 2 ** l["belichting"]); s.set_editor_property("weighted_blendables", unreal.WeightedBlendables(array=[unreal.WeightedBlendable(1., m)])); pp.set_editor_property("settings", s); MID["agx"] = m


def camera(n):
    """Zelfde beeld als Blender. Het spel houdt de verticale hoek van 16:9 vast, dus een ander beeldformaat moet in de hoek verrekend worden."""
    r, d, b, hv, f = P["cameras"][n]; r = V(r[0], -r[1], r[2]).normal(); d = V(d[0] * 100, -d[1] * 100, d[2] * 100); p = d + r * (b * 100 * f / 36); c = met("meetcamera"); c.camera_component.set_editor_property("constrain_aspect_ratio", False); c.camera_component.set_field_of_view(math.degrees(2 * math.atan(18 / f * hv * 16 / 9))); c.set_actor_location_and_rotation(p, unreal.MathLibrary.make_rot_from_x(r * -1), False, True); return O["breed"], int(O["breed"] * hv) // 2 * 2


def haar(G, v):
    """Andere vacht op het dier; een bewegend dier krijgt de bijbehorende binding erbij."""
    d = f"/Game/Genesis/{O['naam']}/GR_{v}"; g = d if unreal.load_object(None, f"{d}.GR_{v}") else f"{O.get('rigbron')}/GR_{v}"; G.set_groom_asset(unreal.load_object(None, f"{g}.GR_{v}")); b = unreal.load_object(None, f"{d}_binding.GR_{v}_binding") if O.get("rig") else None; b and G.set_binding_asset(b)


def houding(D, naam, t):
    """Zet het dier stil op seconde t van een testbeweging."""
    c = D.get_component_by_class(unreal.SkeletalMeshComponent); a = unreal.load_object(None, f"/Game/Genesis/{O['naam']}/Bewegingen/A_{naam}.A_{naam}"); c.play_animation(a, True); c.stop(); c.set_position(t, False)


def stil(pc):
    """Kijker onzichtbaar en zonder tekst in beeld."""
    for c in met("dier").get_components_by_class(unreal.StaticMeshComponent):          # het level bevat een versie van het dier; hier komt de gevraagde versie in beeld
        m = unreal.load_object(None, f"/Game/Genesis/{O['naam']}/SM_{c.get_name()}.SM_{c.get_name()}") if not c.get_name().startswith("schil") else None
        if m: c.set_static_mesh(m); [c.set_material(i, m.get_material(i)) for i in range(c.get_num_materials())]
    w = pc.get_controlled_pawn(); w and w.set_actor_hidden_in_game(True); w and w.get_class().get_name() in ("BP_kijker_C", "BP_rigkijker_C") and w.set_editor_property("tekst", False)


def verloop():
    yield 1.; pc = GS.get_player_controller(wereld(), 0); pc.set_view_target_with_blend(met("meetcamera"), 0.); stil(pc); [cmd(f"r.HairStrands.Voxelization.DensityScale.{k} {w}") for k, w in P["vacht"].get("schaduwdichtheid", {}).items()]; [cmd(q) for q in O["opdrachten"]]; D = met("dier"); G = D.get_component_by_class(unreal.GroomComponent); vorig = None; eerste = True
    for v in O["reeks"]:
        if v["vacht"] != vorig:
            if v["vacht"] == "geen": G.set_visibility(False)
            else: G.set_visibility(True); haar(G, v["vacht"])
            vorig = v["vacht"]; yield 2.
        [cmd(q) for q in v.get("opdrachten", [])]
        if "houding" in v: houding(D, *v["houding"])
        if "schillen" in v: [c.set_visibility(bool(v["schillen"])) for c in D.get_components_by_class(unreal.StaticMeshComponent) if c.get_name().startswith("schil")]
        if "verberg" in v: [c.set_visibility(c.get_name() not in v["verberg"]) for c in D.get_components_by_class(unreal.StaticMeshComponent) if not c.get_name().startswith("schil")]
        if v.get("stof"):
            for c in D.get_components_by_class(unreal.PrimitiveComponent):
                for i in range(c.get_num_materials()):
                    q = c.get_material(i); d = q if isinstance(q, unreal.MaterialInstanceDynamic) else c.create_dynamic_material_instance(i, q); n = q.get_name() if q not in NAAM else NAAM[q]; NAAM[d] = n
                    for k, w in v["stof"].items():
                        deel, par = k.split("."); deel in n and d.set_scalar_parameter_value(par, w)
        licht(v["licht"]); b, h = camera(v["beeld"]); yield 9. if eerste else O["wacht"]; eerste = False; cmd(f'HighResShot {b}x{h} filename="{(UIT / v["bestand"]).as_posix()}"'); yield 1.2; (UIT / "beeld.hart").write_text(v["bestand"])
    yield .5


class Klok:
    def __init__(s): s.v = verloop(); s.tot = 0.; s.h = unreal.register_ticker_callback(s.tik)
    def tik(s, dt):
        if s.v is None: return False
        if time.perf_counter() < s.tot: return True
        try: s.tot = time.perf_counter() + next(s.v)
        except StopIteration: s.v = None; cmd("quit")
        except Exception: s.v = None; (UIT / "beeld.fout").write_text(traceback.format_exc(), encoding="utf8"); cmd("quit")
        return s.v is not None


KLOK = Klok()
