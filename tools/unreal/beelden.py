"""Beelden uit het spel met de camera's en het licht van Blender. python tools/unreal/beelden.py NAAM profiel.json UITMAP beelden=zij,oog [licht=dag] [vacht=400000] [breed=960] [extra="cmd;cmd"] [label=u] [proeven=lijst.json]

proeven: json-lijst met {"stof": {"vacht.helderheid": .5}, "opdrachten": ["r.X 1"]}; stofwaarden blijven staan tot een volgende proef ze wijzigt.
GENESIS_VIEWERLICHT=1 gebruikt de wolkenkoepel van de viewer in plaats van de egale hemel van ijkbeeld.py. proeven kennen ook "verberg": [onderdelen].
Schrijft <label>_<beeld>_<licht>[_<vacht>].png. Bekijk ze naast de beelden van ijkbeeld.py.
"""
import json, os, subprocess, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import unreal as U
LEVEL = "/Game/Genesis/Lab/" + os.environ.get("GENESIS_LEVEL", "L_MammothShowcase")          # alleen de naam: Git Bash verbouwt paden die met / beginnen
VAST = ["r.VSync 0", "t.MaxFPS 60", "r.AntiAliasingMethod 2", "r.ScreenPercentage 100", "DisableAllScreenMessages"]


def maak(naam, profiel, uit, beelden, lichten=("dag",), vachten=("400000",), breed=960, extra=(), label="u", wacht=2., proeven=({},), level=LEVEL):
    uit = Path(uit).resolve(); uit.mkdir(parents=True, exist_ok=True); (uit / "beeld.fout").unlink(missing_ok=True); reeks = [dict(beeld=b, licht=l, vacht=v, bestand=f"{label}_{b}_{l}" + (f"_{v}" if len(vachten) > 1 else "") + (f"_p{i}" if len(proeven) > 1 else "") + ".png", **q) for v in vachten for i, q in enumerate(proeven) for l in lichten for b in beelden]; [(uit / r["bestand"]).unlink(missing_ok=True) for r in reeks]
    j = uit / f"opdracht-{label}.json"; j.write_text(json.dumps(dict(naam=naam, profiel=str(Path(profiel).resolve()), uit=str(uit), level=level, rig="Rig" in level, breed=breed, wacht=wacht, viewerlicht=os.environ.get("GENESIS_VIEWERLICHT") == "1", opdrachten=VAST + list(extra), reeks=reeks)), encoding="utf8"); log = uit / f"{label}.log"; t = time.time()
    p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), level, "-game", "-EnablePython", "-windowed", "-ResX=1280", "-ResY=720", "-ForceRes", "-RenderOffscreen", "-NoSound", "-nosplash", "-unattended", "-NoVSync", f"-ExecCmds=py {(H / 'beeld_spel.py').as_posix()}", f"-abslog={log}"], env={**os.environ, "GENESIS_BEELD": str(j)})
    try: p.wait(150 + 5 * len(reeks))
    except subprocess.TimeoutExpired: p.kill(); print("TE LANG, gestopt")
    j.unlink(missing_ok=True); f = uit / "beeld.fout"; print(f.read_text(encoding="utf8") if f.is_file() else "", end=""); er = [r["bestand"] for r in reeks if (uit / r["bestand"]).is_file()]; print(f"{len(er)}/{len(reeks)} beelden in {time.time() - t:.0f}s", log); return len(er) == len(reeks)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 4: raise SystemExit(__doc__)
    import gpuwacht; k = dict(q.split("=", 1) for q in a[3:]); gpuwacht.verbied(k.get("extra", "").split(";") + [o for q in (json.loads(Path(k["proeven"]).read_text(encoding="utf8")) if "proeven" in k else []) for o in q.get("opdrachten", [])])
    with gpuwacht.Wacht(): goed = maak(a[0], a[1], a[2], k["beelden"].split(","), k.get("licht", "dag").split(","), k.get("vacht", "400000").split(","), int(k.get("breed", 960)), [q for q in k.get("extra", "").split(";") if q], k.get("label", "u"), float(k.get("wacht", 2)), json.loads(Path(k["proeven"]).read_text(encoding="utf8")) if "proeven" in k else ({},))
    sys.exit(not goed)
