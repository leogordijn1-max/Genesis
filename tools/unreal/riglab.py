"""Testlevel voor een bewegend dier (Unreal). Start: python tools/unreal/unreal.py riglab RIG profiel.json STATISCH LEVEL [dier] [level]

/Game/Genesis/<RIG>/BP_<RIG>       skeletnet met gebonden vacht; de vacht hangt onder het net, want daar zoekt de binding zijn skelet
/Game/Genesis/Lab/<LEVEL>          zelfde licht, grond en weergave als de showcase (stoffen van STATISCH), met de rigkijker als speler
"""
import json, sys
from pathlib import Path
import unreal
sys.path.insert(0, str(Path(__file__).resolve().parent)); import showcase as SC
from unreal_hulp import EL; from bouw import blauwdruk


def dier(rig, P, bron=None):
    """bron: ander dier met dezelfde vacht (GR_); alleen de binding hoort bij dit net."""
    d = f"/Game/Genesis/{rig}"; n = P["vacht"].get("standaard", 400000); vrij = unreal.BodyInstance(); vrij.set_editor_property("collision_profile_name", "NoCollision")
    blauwdruk(f"{d}/BP_{rig}", unreal.Actor, [("huid", unreal.SkeletalMeshComponent, dict(skeletal_mesh_asset=EL.load_asset(d + "/SKM"), animation_mode=unreal.AnimationMode.ANIMATION_SINGLE_NODE, body_instance=vrij, visibility_based_anim_tick_option=unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES, bounds_scale=1.3)), ("vacht", unreal.GroomComponent, dict(groom_asset=EL.load_asset(f"{d}/GR_{n}" if EL.does_asset_exist(f"{d}/GR_{n}") else f"{bron}/GR_{n}"), binding_asset=EL.load_asset(f"{d}/GR_{n}_binding")))], True); unreal.log("GOED  " + rig)


def main():
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); P = json.loads(Path(a["profiel"]).read_text(encoding="utf8")); w = a["alleen"]
    if not w or "dier" in w: dier(a["naam"], P, a.get("rigbron"))
    if not w or "level" in w: SC.level(a["statisch"], P, SC.LAB + "/BP_rigregels", f"{SC.LAB}/{a['level']}", a["naam"])


if __name__ == "__main__": main()
