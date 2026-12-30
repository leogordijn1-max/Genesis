"""Prestatiemeting van het showcasedier. python tools/unreal/dier_meting.py UIT.json NAAM profiel.json label=x [vacht=geen,400000] [standen=CINEMATIC,ULTRA] [afstanden=dicht,4,10] [beeld=1920x1080] [duur=3] [schillen=1] [kosten=1] [extra="cmd;cmd"] [rig=stil,beweegt,zonder-correcties] [buitenbeeld=1]

Zonder 'standen' krijgt elke vacht dezelfde instellingen (extra); met 'standen' komen vacht en instellingen uit het profiel (kwaliteit). Beeld is altijd zonder frame generation.
Meet in een venster, zoals een speler het ziet: zonder venster (buitenbeeld=1) staat Unreal 5.9 dichtbij een skeletaal dier elke halve seconde 100 tot 500 ms stil, wat in een venster nooit gebeurt (fase 8A).
Met rig= wordt het gebonden dier in L_MammothRigLab gemeten, elke stand per rigstand: stil (geen animatie), beweegt (alles tegelijk) of zonder-correcties (beweegt, vormcorrecties uit).
"""
import json, os, subprocess, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import unreal as U, meting as M
VAST = ["r.VSync 0", "t.MaxFPS 0", "r.AntiAliasingMethod 2", "r.ScreenPercentage 100", "DisableAllScreenMessages"]

# Kosten per onderdeel: (naam, uitzetten, weer aanzetten). Er staat er steeds een uit.
KOSTEN = [("alles", [], []), ("zonder schaduw", ["ShowFlag.DynamicShadows 0"], ["ShowFlag.DynamicShadows 2"]), ("zonder Lumen", ["ShowFlag.GlobalIllumination 0", "ShowFlag.LumenReflections 0"], ["ShowFlag.GlobalIllumination 2", "ShowFlag.LumenReflections 2"]), ("zonder haarschaduw", ["r.HairStrands.Voxelization 0"], ["r.HairStrands.Voxelization 1"]), ("vlakke stoffen", ["ShowFlag.Materials 0"], ["ShowFlag.Materials 2"])]


def main():
    a = sys.argv[1:]
    if len(a) < 4: raise SystemExit(__doc__)
    k = dict(q.split("=", 1) for q in a[3:]); P = json.loads(Path(a[2]).read_text(encoding="utf8")); uit = U.UIT / "diermeting"; uit.mkdir(parents=True, exist_ok=True); af = k.get("afstanden", "dicht,4,10").split(","); extra = [q for q in k.get("extra", "").split(";") if q]; lab = k["label"]; b, h = k.get("beeld", "1920x1080").split("x")
    if "standen" in k: reeks = [dict(naam=s, vacht=str(P["kwaliteit"][s]["vacht"]), opdrachten=P["kwaliteit"][s]["opdrachten"] + extra, afstanden=af) for s in k["standen"].split(",")]
    else: reeks = [dict(naam=v, vacht=v, opdrachten=extra, afstanden=af) for v in k["vacht"].split(",")]
    if "kosten" in k: basis = reeks[0]; terug = [c for _, _, q in KOSTEN for c in q]; reeks = [dict(basis, naam=n.replace(" ", "-"), opdrachten=basis["opdrachten"] + terug + q) for n, q, _ in KOSTEN] + [dict(basis, naam="zonder-vacht", vacht="geen", opdrachten=basis["opdrachten"] + terug)]
    level = "/Game/Genesis/Lab/" + ("L_MammothRigLab" if "rig" in k else "L_MammothShowcase")
    if "rig" in k: reeks = [dict(q, naam=f"{q['naam']}-{r}", rig=r) for q in reeks for r in k["rig"].split(",")]
    vast = VAST + [f"r.HairStrands.Voxelization.DensityScale.{q} {w}" for q, w in P["vacht"]["schaduwdichtheid"].items()]; j = uit / f"opdracht-{lab}.json"; j.write_text(json.dumps(dict(naam=a[1], label=lab, profiel=str(Path(a[2]).resolve()), uit=str(uit), level=level, rig="rig" in k, breed=1920, schillen=k.get("schillen") == "1", vast=vast, reeks=reeks, duur=float(k.get("duur", 3)), lod_afstand=P["vacht"].get("lod_afstand"))), encoding="utf8"); doel = uit / f"{lab}.json"; doel.unlink(missing_ok=True); (uit / "beeld.fout").unlink(missing_ok=True); [q.unlink() for q in M.CSVMAP.glob(f"{lab}_*.csv*")]; t = time.time()
    p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), level, "-game", "-EnablePython", "-windowed", f"-ResX={b}", f"-ResY={h}", "-ForceRes", *(["-RenderOffscreen"] if k.get("buitenbeeld") == "1" else []), "-NoSound", "-nosplash", "-unattended", "-NoVSync", "-ini:Engine:[/Script/Engine.Engine]:bSmoothFrameRate=False", f"-ExecCmds=py {(H / 'dier_meting_spel.py').as_posix()}", f"-abslog={uit / (lab + '.log')}"], env={**os.environ, "GENESIS_METING": str(j), "GENESIS_MAP": str(H)}); g = M.Geheugen(p.pid); g.start()
    try: p.wait(60 + len(reeks) * (4 + len(af) * (float(k.get("duur", 3)) + 3)))
    except subprocess.TimeoutExpired: p.kill(); print("TE LANG, gestopt")
    if g.p: g.p.kill()
    if not doel.is_file(): f = uit / "beeld.fout"; sys.exit("MISLUKT " + (f.read_text(encoding="utf8") if f.is_file() else str(uit / (lab + ".log"))))
    rij = [dict(label=lab, stand=q["stand"], vacht=q["vacht"], afstand=q["afstand"], beeld=f"{b}x{h}", extra=extra, **M.vat(q["dt"], M.lees_csv(q["naam"]), g.tussen(q["begin"], q["eind"]))) for q in json.loads(doel.read_text(encoding="utf8"))]
    f = Path(a[0]); al = [r for r in (json.loads(f.read_text(encoding="utf8")) if f.is_file() else []) if r["label"] != lab] + rij; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(al, indent=1), encoding="utf8"); print(f"{lab}: {time.time() - t:.0f}s")
    for r in rij: print(f"  {r['stand']:>26} {r['afstand']:>5} fps {r['fps']:>6} laag {r['fps_1pct_laag']:>6} gpu {r['gpu_ms']} spel {r['spel_ms']} teken {r['teken_ms']} vram {r['vram_mb']} ram {r['ram_mb']} hap {r['haperingen']}")


if __name__ == "__main__":
    import gpuwacht; gpuwacht.verbied(sys.argv[1:] + [o for q in json.loads(Path(sys.argv[3]).read_text(encoding="utf8")).get("kwaliteit", {}).values() for o in q["opdrachten"]] if len(sys.argv) > 3 else [])
    with gpuwacht.Wacht(): main()
