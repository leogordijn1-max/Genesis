"""Nasleep en flikkering van het showcasedier. python tools/unreal/beweging.py UIT.json NAAM profiel.json [standen=CINEMATIC,ULTRA,BALANCED] [afstanden=5,8,14]

nasleep = gemiddeld verschil (0-255) tussen een beeld tijdens het draaien en stilstaand op dezelfde plek, op de vacht; flikkering = gemiddelde spreiding over acht beelden met stilstaande camera.
"""
import json, os, subprocess, sys, time
from pathlib import Path
import numpy as np, OpenImageIO as oiio
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import unreal as U; from dier_meting import VAST


def lees(f): return oiio.ImageBuf(str(f)).get_pixels(oiio.FLOAT)[..., :3] * 255


def main():
    a = sys.argv[1:]
    if len(a) < 3: raise SystemExit(__doc__)
    k = dict(q.split("=", 1) for q in a[3:]); P = json.loads(Path(a[2]).read_text(encoding="utf8")); uit = U.UIT / "beweging"; uit.mkdir(parents=True, exist_ok=True); [q.unlink() for q in uit.glob("*.png")]; (uit / "beeld.fout").unlink(missing_ok=True); st = k.get("standen", "CINEMATIC,ULTRA,BALANCED").split(","); reeks = [dict(naam=s, vacht=str(P["kwaliteit"][s]["vacht"]), opdrachten=P["kwaliteit"][s]["opdrachten"] + ["t.MaxFPS 60"], afstanden=[]) for s in st]; vast = VAST + [f"r.HairStrands.Voxelization.DensityScale.{q} {w}" for q, w in P["vacht"]["schaduwdichtheid"].items()]
    j = uit / "opdracht.json"; j.write_text(json.dumps(dict(naam=a[1], label="beweging", profiel=str(Path(a[2]).resolve()), uit=str(uit), level="/Game/Genesis/Lab/L_MammothShowcase", breed=1920, vast=vast, reeks=reeks, afstanden=[int(q) for q in k.get("afstanden", "5,8,14").split(",")], duur=1)), encoding="utf8"); p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), "/Game/Genesis/Lab/L_MammothShowcase", "-game", "-EnablePython", "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes", "-RenderOffscreen", "-NoSound", "-nosplash", "-unattended", "-NoVSync", f"-ExecCmds=py {(H / 'beweging_spel.py').as_posix()}", f"-abslog={uit / 'beweging.log'}"], env={**os.environ, "GENESIS_METING": str(j), "GENESIS_MAP": str(H)})
    try: p.wait(130)
    except subprocess.TimeoutExpired: p.kill(); print("TE LANG, gestopt")
    if (uit / "beeld.fout").is_file(): sys.exit((uit / "beeld.fout").read_text(encoding="utf8"))
    R = []
    pak = lambda n: next(iter(sorted(uit.glob(n + "*.png"))), None)
    for s in st:
        d, q = lees(pak(f"{s}_draai")), lees(pak(f"{s}_stil")); F = np.stack([lees(pak(f"{s}_f{i}")) for i in range(8)]); m = q.mean(-1) < 100; v = np.abs(d - q).mean(-1); f = F.mean(-1).std(0); R.append(dict(stand=s, nasleep=round(float(v[m].mean()), 2), flikkering=round(float(f[m].mean()), 2), flikkering_p99=round(float(np.percentile(f[m], 99)), 2), vacht_deel=round(float(m.mean()), 2))); print(R[-1])
    Path(a[0]).write_text(json.dumps(R, indent=1), encoding="utf8")


if __name__ == "__main__":
    import gpuwacht; gpuwacht.verbied(sys.argv[1:] + [o for q in json.loads(Path(sys.argv[3]).read_text(encoding="utf8")).get("kwaliteit", {}).values() for o in q["opdrachten"]] if len(sys.argv) > 3 else [])
    with gpuwacht.Wacht(): main()
