"""Bescherming voor zware Unreal-processen. Een hangende videokaart treft elk programma dat hem gebruikt, dus ook een editor die de maker open heeft staan.

verbied(opdrachten)   weigert instellingen waarvan bewezen is dat ze de kaart laten hangen
python gpuwacht.py PROGRAMMA ...   hetzelfde vanaf de opdrachtregel
met Wacht():          een zwaar proces tegelijk (slotbestand); stopt vooraf bij te weinig videogeheugen en meldt achteraf nieuwe driverfouten als harde fout
"""
import os, re, subprocess, sys, tempfile, time
from pathlib import Path

# 30-12-2026, UE 5.9, driver 610.88, 400.000 haren: DXGI_ERROR_DEVICE_HUNG in HairStrandsVisibility na 9 seconden
VERBODEN = {r"r\.HairStrands\.Visibility\.ComputeRaster\s+[1-9]": "laat de videokaart hangen en sleept andere programma's mee (fase 7.5D)"}
SLOT = Path(tempfile.gettempdir()) / "genesis-zwaar.slot"


def verbied(opdrachten):
    for o in opdrachten:
        for p, w in VERBODEN.items():
            if re.search(p, o, re.I): raise SystemExit(f"Geweigerd: {o} {w}")


def driverfouten(sinds):
    """Aantal nvlddmkm-meldingen in het Windows-logboek sinds een tijdstip (seconden)."""
    s = int(time.time() - sinds) + 2; r = subprocess.run(["powershell", "-NoProfile", "-Command", f"@(Get-WinEvent -FilterHashtable @{{LogName='System';ProviderName='nvlddmkm';StartTime=(Get-Date).AddSeconds(-{s})}} -ErrorAction SilentlyContinue).Count"], capture_output=True, text=True); return int(r.stdout.strip() or 0)


def vrij_mb(): r = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True); return int(r.stdout.split()[0])


def leeft(pid): return str(pid) in subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout


class Wacht:
    def __init__(s, nodig_mb=5500): s.nodig = nodig_mb
    def __enter__(s):
        if SLOT.is_file() and leeft(SLOT.read_text().strip() or 0): raise SystemExit(f"Er draait al een zwaar proces ({SLOT.read_text().strip()}); een tegelijk")
        if (v := vrij_mb()) < s.nodig: raise SystemExit(f"Te weinig vrij videogeheugen: {v} MB, nodig {s.nodig}")
        SLOT.write_text(str(os.getpid())); s.t = time.time(); return s
    def __exit__(s, *_):
        SLOT.unlink(missing_ok=True); n = driverfouten(s.t)
        if n: sys.exit(f"STOP: {n} nieuwe drivermeldingen tijdens deze run. Niet verder renderen voordat de oorzaak bekend is.")


if __name__ == "__main__":          # python tools/unreal/gpuwacht.py PROGRAMMA ARGUMENTEN: draait een zwaar programma onder bewaking
    verbied(sys.argv[1:])
    with Wacht(): code = subprocess.run(sys.argv[1:]).returncode
    sys.exit(code)
