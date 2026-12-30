"""Ingang voor alles wat in Unreal draait. Start eigen processen op en raakt een geopende editor niet aan.

python tools/unreal/unreal.py invoer UITMAP NAAM [onderdeel ...]     inlezen en toetsen (ijk stoffen mesh groom skelet)
                                                                       stoffen eerst en alleen; mesh en groom mogen daarna naast elkaar
python tools/unreal/unreal.py dier UITMAP NAAM profiel.json DEEL ...  volledig dier inlezen (kaarten[=huid] | stoffen | net | groom=AANTAL), zie dier_invoer.py
python tools/unreal/unreal.py rig UITMAP NAAM profiel.json STATISCH DEEL ...   bewegend dier (kaarten | stoffen | net | beweging | groom=N | binding=N), zie rig_invoer.py
python tools/unreal/unreal.py riglab NAAM profiel.json STATISCH LEVEL         testlevel voor het bewegende dier, zie riglab.py
python tools/unreal/unreal.py bouw NAAM [onderdeel ...]              wezens, speler en levels maken (wezens speler levels)
python tools/unreal/unreal.py project                                bewezen instellingen in DefaultEngine.ini zetten; bestaande regels blijven staan
python tools/unreal/unreal.py script BESTAND.py [json]               los script in een eigen Unreal-proces
Omgevingsvariabelen: GENESIS_UE (map met Engine), GENESIS_UPROJECT.
"""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[1]; UIT = R / "cache/unreal"
UE = Path(os.environ.get("GENESIS_UE", Path.home() / "Epic Games/UE_5.9")); PROJECT = Path(os.environ.get("GENESIS_UPROJECT", Path.home() / "GenesisWorld/GenesisWorld.uproject")); BIN = UE / "Engine/Binaries/Win64"
# breedte in cm per dichtheid; lods: schermgrootte, deel haren, dikte, zichtbaar
VACHT = dict(breedte={"10000": .085, "25000": .055, "50000": .040, "100000": .030}, lodharen=50000, lods=[[1., 1., 1., True], [.55, .70, 1.15, True], [.36, .48, 1.25, True], [.25, .32, 1.35, True], [.19, .20, 1.4, True], [.15, .10, 1.4, True], [.12, .02, 1.4, False]])


# Gemeten in fase 7.5B: zonder deze regels hapert het beeld ongeveer 150 ms per keer zodra losse haren buiten beeld raken. De pool (standaard 14) op 8 geeft korrelige schaduwranden.
PROJECTREGELS = {"r.HairStrands.Shadow.CastShadowWhenNonVisible": "0", "r.HairStrands.Voxelization.Virtual.VoxelPageCountPerDim": "10"}


def project():
    p = PROJECT.parent / "Config/DefaultEngine.ini"; ruw = p.read_bytes(); utf16 = ruw[:2] in (b"\xff\xfe", b"\xfe\xff"); t = ruw.decode("utf-16" if utf16 else "utf-8-sig"); nl = "\r\n" if "\r\n" in t else "\n"; nieuw = [f"{k}={w}" for k, w in PROJECTREGELS.items() if k + "=" not in t]
    if nieuw:
        kop = "[SystemSettings]"; t = t.replace(kop, kop + nl + nl.join(nieuw), 1) if kop in t else t.rstrip() + nl * 2 + kop + nl + nl.join(nieuw) + nl; p.write_bytes(t.encode("utf-16") if utf16 else (b"\xef\xbb\xbf" if ruw[:3] == b"\xef\xbb\xbf" else b"") + t.encode("utf8"))
    print("Toegevoegd:" if nieuw else "Stond er al", *nieuw, p)


def script(pad, gegevens=None, tijd=1500, naam=None, kaal=True):
    """Draait een Python-script in een eigen, onzichtbare editor zonder grafische kant (dus zonder shaderwerk). Geeft (code, logregels van Python)."""
    UIT.mkdir(parents=True, exist_ok=True); naam = naam or Path(pad).stem; j = UIT / f"opdracht-{naam}-{os.getpid()}.json"; j.write_text(json.dumps(gegevens or {}), encoding="utf8"); log = UIT / f"log-{naam}-{os.getpid()}.log"
    r = subprocess.run([str(BIN / "UnrealEditor-Cmd.exe"), str(PROJECT), f"-ExecutePythonScript={Path(pad).resolve().as_posix()} {j.as_posix()}", "-unattended", "-nopause", "-nosplash", *(["-nullrhi"] if kaal else ["-RenderOffscreen"]), "-EnablePlugins=USDImporter,InterchangeOpenUSD", "-ModelContextProtocolPort=8011", f"-abslog={log}"], capture_output=True, timeout=tijd); j.unlink(missing_ok=True); t = log.read_text(encoding="utf8", errors="replace") if log.is_file() else ""
    regels = [q.split("LogPython: ")[-1] for q in t.splitlines() if ("LogPython" in q and not any(w in q for w in ("start-up script", "Python Content Module", "test runner", "registering <class"))) or ": Error:" in q and "[Callstack]" not in q]; return r.returncode, regels, log


def opzij(naam, delen):
    """Zet oude grooms die opnieuw ingelezen worden eerst opzij. Unreal weigert ze te vervangen zolang een blauwdruk ernaar verwijst; het pad blijft gelijk, dus de verwijzing klopt daarna weer."""
    oud = PROJECT.parent / "Saved/genesis-oud"
    for d in delen:
        f = PROJECT.parent / f"Content/Genesis/{naam}/GR_{d[6:]}.uasset"
        if d.startswith("groom=") and f.is_file(): oud.mkdir(parents=True, exist_ok=True); os.replace(f, oud / f.name)


def main():
    a = sys.argv[1:]
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf8")
    [compile(p.read_text(encoding="utf8"), str(p), "exec") for p in H.glob("*.py")]          # tikfouten kosten anders een hele Unreal-start
    if not a: raise SystemExit(__doc__)
    t = time.time()
    if a[0] == "project": return project()
    if a[0] == "invoer": c, r, log = script(H / "invoer.py", dict(bron=str(Path(a[1]).resolve()), naam=a[2], alleen=a[3:], **VACHT), naam="invoer-" + "-".join(a[3:]) if a[3:] else "invoer", kaal="stoffen" not in a[3:] and bool(a[3:]))
    elif a[0] == "dier": opzij(a[2], a[4:]); c, r, log = script(H / "dier_invoer.py", dict(bron=str(Path(a[1]).resolve()), naam=a[2], profiel=str(Path(a[3]).resolve()), alleen=a[4:]), naam="dier-" + "-".join(a[4:]).replace("=", ""), kaal=not {"stoffen", "kaartvacht"} & set(a[4:]))
    elif a[0] == "rig": opzij(a[2], a[5:]); c, r, log = script(H / "rig_invoer.py", dict(bron=str(Path(a[1]).resolve()), naam=a[2], profiel=str(Path(a[3]).resolve()), statisch=a[4], statischmap=os.environ.get("GENESIS_STATISCH", str(UIT / "mammoet75d")), rigbron=os.environ.get("GENESIS_RIGBRON"), alleen=a[5:]), naam="rig-" + "-".join(a[5:]).replace("=", ""), kaal="stoffen" not in a[5:])
    elif a[0] == "riglab": c, r, log = script(H / "riglab.py", dict(naam=a[1], profiel=str(Path(a[2]).resolve()), statisch=a[3], level=a[4], rigbron=os.environ.get("GENESIS_RIGBRON"), alleen=a[5:]), naam="riglab")
    elif a[0] == "showcase": c, r, log = script(H / "showcase.py", dict(naam=a[1], profiel=str(Path(a[2]).resolve()), alleen=a[3:]), naam="showcase")
    elif a[0] == "bouw": c, r, log = script(H / "bouw.py", dict(naam=a[1], alleen=a[2:], feit=str(UIT / a[1].lower() / "overdracht.json")), naam="bouw", kaal=False)
    elif a[0] == "script": c, r, log = script(a[1], json.loads(Path(a[2]).read_text(encoding="utf8")) if len(a) > 2 else {}, kaal="stoffen" not in a[3:])
    else: raise SystemExit(__doc__)
    print("\n".join(r[-60:])); print(f"code {c}, {time.time() - t:.0f}s, log {log}"); sys.exit(1 if c or any(q.startswith("FOUT") or "Traceback" in q for q in r) else 0)


if __name__ == "__main__": main()
