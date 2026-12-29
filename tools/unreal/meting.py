"""Meet een of meer varianten na elkaar in eigen spelprocessen op 1920 x 1080 en schrijft een samenvatting.

python tools/unreal/meting.py UIT.json NAAM VARIANT[,VARIANT] [aantallen=0,1,5] [beeld=native|tsr100|tsr67|tsr50] [stil=5] [loop=8] [venster=1] [fotos=1] [reeks=1] [animatie=/Game/...] [extra=opdracht;opdracht] [label=..] [vlak=3]

Nooit twee tegelijk: ze zouden elkaars videokaart gebruiken. Uitvoer: gemiddelde en 1% laagste fps, tijden van GPU en CPU, videogeheugen, werkgeheugen, haperingen.
"""
import csv, json, os, statistics as st, subprocess, sys, threading, time
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import unreal as U
BEELD = {"native": ["r.AntiAliasingMethod 2", "r.ScreenPercentage 100"], "tsr100": ["r.AntiAliasingMethod 4", "r.ScreenPercentage 100"], "tsr67": ["r.AntiAliasingMethod 4", "r.ScreenPercentage 66.7"], "tsr50": ["r.AntiAliasingMethod 4", "r.ScreenPercentage 50"]}
VAST = ["t.MaxFPS 0", "r.VSync 0", "r.DynamicRes.OperationMode 0", "r.GPUCsvStatsEnabled 1", "Scalability 3", "DisableAllScreenMessages"]
FOTOS = {"1": [("vlak", 330, -95, 105, -4, 90), ("dichtbij", 215, -175, 125, -9, 57), ("midden", -130, -460, 150, -6, 45), ("ver", -1438, -1768, 165, -2, 45)], "10": [("groep10", -250, 0, 165, -4, 0)], "50": [("groep50", -250, 0, 165, -4, 0)]}
REEKS = [round(260 * 1.035 ** i, 1) for i in range(72)]          # 2,6 tot 30 meter, elke stap 3,5% verder weg
CSVMAP = U.PROJECT.parent / "Saved/Profiling/CSV"


class Geheugen(threading.Thread):
    """Van buitenaf: videogeheugen en werkgeheugen van dit ene proces, en het totaal op de kaart."""
    def __init__(s, pid): super().__init__(daemon=True); s.pid = pid; s.rij = []; s.p = None
    def run(s):
        ps = f"while($true){{$g=(Get-CimInstance Win32_PerfRawData_GPUPerformanceCounters_GPUProcessMemory -Filter \"Name like 'pid_{s.pid}_%'\"|Measure-Object DedicatedUsage -Sum).Sum;$p=Get-Process -Id {s.pid} -ErrorAction SilentlyContinue;if(!$p){{break}};$n=(nvidia-smi --query-gpu=memory.used,clocks.gr,temperature.gpu --format=csv,noheader,nounits);\"$([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds());$g;$($p.PrivateMemorySize64);$($p.WorkingSet64);$n\";Start-Sleep -Milliseconds 700}}"
        s.p = subprocess.Popen(["powershell", "-NoProfile", "-Command", ps], stdout=subprocess.PIPE, text=True)
        for r in s.p.stdout:
            d = r.strip().split(";")
            try: s.rij.append((int(d[0]) / 1000, int(d[1] or 0) / 2**20, int(d[2]) / 2**20, int(d[3]) / 2**20, *[float(q) for q in d[4].split(",")]))
            except (ValueError, IndexError): pass
    def tussen(s, a, b): return [q for q in s.rij if a <= q[0] <= b] or s.rij[-1:]


def lees_csv(naam):
    p = next(iter(sorted(CSVMAP.glob(naam + ".csv*"), key=lambda q: q.stat().st_mtime, reverse=True)), None)
    if not p: return {}
    R = list(csv.reader(open(p, encoding="utf8", errors="replace"))); kop = next((r for r in reversed(R[-4:]) if "FrameTime" in r), R[0]); uit = {}
    for i, k in enumerate(kop):
        w = []
        for r in R[1:]:
            try: w.append(float(r[i]))
            except (ValueError, IndexError): pass
        if w: uit[k] = w
    return uit


def vat(dt, C, G):
    s = sorted(dt); n = len(s); traag = s[-max(1, n // 100):]; med = st.median(s); gem = lambda k: round(st.mean(C[k][5:] or C[k]), 2) if k in C else None
    return dict(beelden=n, fps=round(1000 * n / sum(s), 1), fps_1pct_laag=round(1000 / st.mean(traag), 1), beeldtijd_ms=round(sum(s) / n, 2), p99_ms=round(s[min(n - 1, int(n * .99))], 2), langste_ms=round(s[-1], 1), haperingen=sum(q > max(2.5 * med, med + 8) for q in s), boven_16ms=sum(q > 16.7 for q in s), boven_33ms=sum(q > 33.3 for q in s), gpu_ms=gem("GPUTime"), spel_ms=gem("GameThreadTime"), teken_ms=gem("RenderThreadTime"), rhi_ms=gem("RHIThreadTime"), vram_mb=round(max(q[1] for q in G)) if G else None, ram_mb=round(max(q[2] for q in G)) if G else None, kaart_totaal_mb=round(max(q[4] for q in G)) if G else None, klok_mhz=round(st.mean(q[5] for q in G)) if G else None, temp_c=round(max(q[6] for q in G)) if G else None)


def meet(naam, variant, aantallen=(0, 1, 5, 10, 20), beeld="native", stil=5., loop=8., venster=False, fotos=False, reeks=None, extra=(), animatie=None, label=None, vlak=0.):
    uit = U.UIT / "meting"; uit.mkdir(parents=True, exist_ok=True); id_ = label or f"{variant}_{beeld}"
    for q in [uit / f"{id_}.json", uit / f"{id_}.fout", *CSVMAP.glob(f"{id_}_*.csv*")]: q.unlink(missing_ok=True)
    o = dict(naam=id_, uit=str(uit), level="/Game/Genesis/Lab/L_meting", klasse=f"/Game/Genesis/{naam}/BP_{variant}.BP_{variant}_C" if variant != "leeg" else None, aantallen=list(aantallen), opdrachten=VAST + BEELD[beeld] + list(extra), voorwarmen=5., inloop=2.5, stil=stil, loop=loop, vlak=vlak, fotos=FOTOS if fotos else {}, fotowacht=2., reeks=reeks, animatie=animatie); j = uit / f"opdracht-{id_}.json"; j.write_text(json.dumps(o), encoding="utf8"); log = uit / f"{id_}.log"
    t0 = time.time(); p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), o["level"], "-game", "-EnablePython", "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes", *([] if venster else ["-RenderOffscreen"]), "-NoSound", "-nosplash", "-unattended", "-NoVSync", "-ini:Engine:[/Script/Engine.Engine]:bSmoothFrameRate=False", f"-ExecCmds=py {(H / 'meting_spel.py').as_posix()}", f"-abslog={log}"], env={**os.environ, "GENESIS_METING": str(j)}); g = Geheugen(p.pid); g.start()
    hart = uit / f"{id_}.hart"; hart.unlink(missing_ok=True); grens = 75; laatst = time.time()        # geen teken van leven: stoppen in plaats van wachten
    while p.poll() is None:
        time.sleep(.5); w = hart.stat().st_mtime if hart.is_file() else t0
        if w > laatst: laatst = w
        if time.time() - laatst > grens: p.kill(); p.wait(); print("GEEN TEKEN VAN LEVEN, gestopt:", id_); break
    hart.unlink(missing_ok=True)
    if g.p: g.p.kill()
    j.unlink(missing_ok=True); f = uit / f"{id_}.json"
    if not f.is_file(): print("MISLUKT", id_, (uit / f"{id_}.fout").read_text(encoding="utf8") if (uit / f"{id_}.fout").is_file() else f"zie {log}"); return []
    rij = []
    fasen = json.loads(f.read_text(encoding="utf8"))
    for q in fasen:
        if q["soort"] == "grenzen": print("  grenzen groom", q["groom"], "huid", q["huid"])
    for q in fasen:
        if q["soort"] == "grenzen": continue
        rij.append(dict(variant=variant, beeld=beeld, aantal=q["aantal"], soort=q["soort"], venster=venster, animatie=bool(animatie), **vat(q["beeldtijden_ms"], lees_csv(q["naam"]), g.tussen(q["begin"], q["eind"]))))
    print(f"{id_}: {time.time() - t0:.0f}s"); [print(f"  {r['aantal']:>3} {r['soort']:<5} fps {r['fps']:>6} laag {r['fps_1pct_laag']:>6} gpu {r['gpu_ms']} spel {r['spel_ms']} teken {r['teken_ms']} vram {r['vram_mb']} ram {r['ram_mb']} hap {r['haperingen']}", flush=True) for r in rij]; return rij


def main():
    a = sys.argv[1:]
    if len(a) < 3: raise SystemExit(__doc__)
    k = dict(q.split("=", 1) for q in a[3:]); doel = Path(a[0]); alles = json.loads(doel.read_text(encoding="utf8")) if doel.is_file() else []
    for v in a[2].split(","):
        for b in k.get("beeld", "native").split(","):
            r = meet(a[1], v, [int(q) for q in k.get("aantallen", "0,1,5,10,20").split(",")], b, float(k.get("stil", 5)), float(k.get("loop", 8)), k.get("venster") == "1", k.get("fotos") == "1", REEKS if k.get("reeks") == "1" else None, [q for q in k.get("extra", "").split(";") if q], k.get("animatie"), k.get("label"), float(k.get("vlak", 0))); alles += [{**q, "ronde": k.get("ronde", "1")} for q in r]; doel.parent.mkdir(parents=True, exist_ok=True); doel.write_text(json.dumps(alles, indent=1), encoding="utf8")


if __name__ == "__main__": main()
