"""Speelt het showcaselevel echt in een venster en controleert elke toets van de kijker. Ongeveer een minuut; laat toetsenbord en muis even los.

python tools/unreal/toets_kijker.py [rig [alleen_rig]]     met rig: L_MammothRigLab en ook de toetsen voor tests, houding, tempo, vacht en skelet
      Stuurt alleen invoer als het eigen spelvenster vooraan staat.
"""
import ctypes as C, json, os, subprocess, sys, time
from ctypes import wintypes as W
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import unreal as U; from toets_speler import IN, KI, MI, u, venster
SCAN = dict(W=0x11, A=0x1E, S=0x1F, D=0x20, E=0x12, Q=0x10, V=0x2F, L=0x26, H=0x23, F=0x21, P=0x19, R=0x13, SPATIE=0x39, SHIFT=0x2A, EEN=2, TWEE=3, DRIE=4, N=0x31, B=0x30, K=0x25, M=0x32, T=0x14, G=0x22, J=0x24); RIG = "rig" in sys.argv[1:]; LEVEL = "L_MammothRigLab" if RIG else "L_MammothShowcase"; FOUT = 0


def eis(naam, ok, w=""):
    global FOUT; FOUT += not ok; print("GOED " if ok else "FOUT ", naam, w, flush=True)


PROFIEL = json.loads((H / "profielen/mammoet.json").read_text(encoding="utf8"))



def lees(p):
    """Het spel vervangt dit bestand een paar keer per seconde; valt het lezen daar net samen mee, dan even opnieuw."""
    for k in range(40):
        try: return json.loads(p.read_text(encoding="utf8"))
        except (PermissionError, FileNotFoundError, json.JSONDecodeError): time.sleep(.025)
    raise RuntimeError(f"{p.name} blijft onleesbaar")


def main():
    uit = U.UIT / ("rigtoets" if RIG else "kijkertoets"); uit.mkdir(parents=True, exist_ok=True); [q.unlink() for q in uit.glob("*") if q.is_file()]
    p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), f"/Game/Genesis/Lab/{LEVEL}", "-game", "-EnablePython", "-windowed", "-ResX=1280", "-ResY=720", "-NoSound", "-nosplash", "-unattended", f"-ExecCmds=py {(H / 'kijker_spel.py').as_posix()}", f"-abslog={uit / 'kijker.log'}"], env={**os.environ, "GENESIS_KIJKER": str(uit), "GENESIS_LEVEL": LEVEL}); rij = lambda: lees(uit / "kijker.json"); nu = lambda: rij()[-1]
    def stuur(i):
        if u.GetForegroundWindow() != h: raise RuntimeError("Het spelvenster staat niet vooraan; er is geen invoer gestuurd")
        u.SendInput(1, C.byref(i), C.sizeof(IN))
    def toets(k, neer): i = IN(1); i.u.k = KI(0, SCAN[k], 8 | (0 if neer else 2), 0, 0); stuur(i)
    def druk(*ks, duur=.12, na=.5):
        a = nu(); t = time.time()
        try: [toets(k, True) for k in ks]; time.sleep(duur)
        finally: [toets(k, False) for k in ks if u.GetForegroundWindow() == h]
        time.sleep(na); r = [q for q in rij() if q["t"] >= t]; return a, r[-1], r
    def foto(n): (uit / ("foto-" + n)).touch(); time.sleep(1.2)
    weg = lambda a, b: ((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2) ** .5
    try:
        t = time.time()
        while not (uit / "kijker.json").is_file():
            time.sleep(.5)
            fout = [q for q in (uit / "kijker.log").read_text(encoding="utf8", errors="ignore").splitlines() if "LogPython: Error" in q and "Error: " in q.split("LogPython: Error: ")[-1]] if (uit / "kijker.log").is_file() else []
            if fout: raise RuntimeError(fout[0][-200:])          # meteen stoppen in plaats van de volle wachttijd
            if p.poll() is not None or time.time() - t > 75: raise RuntimeError("Spel startte niet, zie kijker.log")
        time.sleep(6); h = venster(p.pid); u.SetForegroundWindow(h); time.sleep(.8)
        if u.GetForegroundWindow() != h: u.keybd_event(0x12, 0, 0, 0); u.keybd_event(0x12, 0, 2, 0); u.SetForegroundWindow(h); time.sleep(.8)
        s = nu(); eis("ooghoogte in cm", 155 < s["oog"] < 178, round(s["oog"])); eis("start in ULTRA en daglicht", s["stand"] == 1 and s["licht"] == 0 and s["groom"] == "GR_400000", s["groom"]); foto("start")
        if "alleen_rig" not in sys.argv[1:]:
            a, b, _ = druk("W", duur=.8); w1 = weg(a, b); eis("W loopt", 60 < w1 < 260, round(w1)); a, b, _ = druk("S", duur=.8); eis("S loopt terug", weg(a, b) > 60, round(weg(a, b))); a, b, _ = druk("A", duur=.6); eis("A", weg(a, b) > 40, round(weg(a, b))); a, b, _ = druk("D", duur=.6); eis("D", weg(a, b) > 40, round(weg(a, b))); a, b, _ = druk("SHIFT", "W", duur=.8); eis("Shift rent", weg(a, b) > 1.6 * w1, round(weg(a, b))); druk("S", duur=.8)
            a, _, r = druk("SPATIE", na=.8); eis("spatie springt", max(q["z"] for q in r) - a["z"] > 20, round(max(q["z"] for q in r) - a["z"]))
            a = nu()
            for _ in range(20): i = IN(0); i.u.m = MI(8, 3, 0, 1, 0, 0); stuur(i); time.sleep(.015)
            time.sleep(.4); b = nu(); eis("muis kijkt", abs(b["yaw"] - a["yaw"]) > 2 and b["pitch"] != a["pitch"], round(b["yaw"] - a["yaw"], 1))
            for n in range(3): i = IN(0); i.u.m = MI(0, 0, 120, 0x800, 0, 0); stuur(i); time.sleep(.15)
            time.sleep(.3); eis("muiswiel maakt sneller", nu()["snelheid"] > 1.5 * s["snelheid"], round(nu()["snelheid"]))
            a, b, _ = druk("V"); eis("V vliegt", b["vlieg"]); a, b, _ = druk("E", duur=.8); hoog = b["z"]; eis("E omhoog", hoog - a["z"] > 50, round(hoog - a["z"])); time.sleep(.8); eis("blijft hangen", abs(nu()["z"] - hoog) < 60, round(nu()["z"] - hoog)); foto("vliegen"); a, b, _ = druk("Q", duur=.4); eis("Q omlaag", b["z"] < a["z"] - 15, round(b["z"] - a["z"])); a, b, _ = druk("V", na=1.8); eis("V landt", not b["vlieg"] and abs(b["z"] - s["z"]) < 8, round(b["z"] - s["z"]))
            a, b, _ = druk("R"); eis("R terug naar start", weg(b, s) < 5, round(weg(b, s)))
            if A := PROFIEL["vacht"].get("lod_afstand"):
                druk("SHIFT", "W", duur=2.5); druk("R"); druk("SHIFT", "S", duur=2.); druk("R"); r = rij(); goed = [q["lod"] == sum(q["afstand"] > a for a in A) for q in r if min(abs(q["afstand"] - a) for a in A) > .15]; eis("vacht volgt de afstand", sum(goed) > .97 * len(goed) and len({q["lod"] for q in r}) > 1, f"{sum(goed)}/{len(goed)} beelden, stappen {sorted({q['lod'] for q in r})}, afstand {min(q['afstand'] for q in r):.1f}-{max(q['afstand'] for q in r):.1f} m")
            eis("dier uit het juiste profiel", ("MammoetRig" if RIG else PROFIEL["stofmap"].split("/")[3]) in s["pad"], s["pad"]); Q = list(PROFIEL["kwaliteit"].values())
            for k, n, g in (("EEN", 0, f"GR_{Q[0]['vacht']}"), ("DRIE", 2, f"GR_{Q[2]['vacht']}"), ("TWEE", 1, f"GR_{Q[1]['vacht']}")): a, b, _ = druk(k, na=1.5); eis("kwaliteit " + b["standnaam"], b["stand"] == n and b["groom"] == g, b["groom"])
            for n, pp in ((1, "weergave_laag"), (2, "weergave_wolk"), (0, "weergave_dag")): a, b, _ = druk("L", na=1.5); eis("licht " + b["lichtnaam"], b["licht"] == n and b["pp"] == [pp], (b["zon"], b["pp"])); foto(f"licht{n}")
            a, b, _ = druk("F"); eis("F meetgegevens", b["meten"]); foto("meten"); druk("F"); a, b, _ = druk("H"); eis("H tekst weg", not b["tekst"]); foto("zonder"); druk("H")
        if RIG:
            a, b, _ = druk("N", na=1.); eis("N volgende test", b["proef"] == 1 and "02_" in b["beweging"] and b["speelt"], b["proefnaam"]); a, b, _ = druk("B", na=1.); eis("B vorige test", b["proef"] == 0 and "01_" in b["beweging"], b["proefnaam"]); a, b, _ = druk("B", na=1.); eis("B loopt rond", b["proef"] == 15 and "16_" in b["beweging"], b["proefnaam"]); foto("test16")
            a, b, _ = druk("K"); t1 = nu()["tijd"]; time.sleep(.5); eis("K pauze", not b["loopt"] and nu()["tijd"] == t1, t1); druk("K"); time.sleep(.5); eis("K verder", nu()["tijd"] != t1, nu()["tijd"]); druk("T"); r = rij(); time.sleep(1.); r = [q for q in rij() if q["t"] > r[-1]["t"]]; v = (r[-1]["tijd"] - r[0]["tijd"]) / (r[-1]["t"] - r[0]["t"]); eis("T slow motion", .2 < v < .3 or v < 0, round(v, 2)); druk("T"); druk("T")
            for _ in range(3): druk("B", na=.8)
            a, b, _ = druk("M", na=.8); eis("M zet houding stil", not b["speelt"] and not b["loopt"] and b["houding"] == 0, (b["proefnaam"], b["tijd"])); foto("knipper"); a, b2, _ = druk("M", na=.8); eis("M volgende houding", b2["houding"] == 1 and b2["tijd"] != b["tijd"], b2["tijd"])
            a, b, _ = druk("G"); eis("G vacht uit", b["kaal"] and not b["vacht_aan"]); a, b, _ = druk("J", na=.8); eis("J skelet", b["skelet"]); foto("skelet"); druk("J"); a, b, _ = druk("G"); eis("G vacht aan", b["vacht_aan"]); eis("binding hoort bij de vacht", b["binding"] == b["groom"] + "_binding", b["binding"])
        S = U.PROJECT.parent / "Saved/Screenshots/WindowsEditor"; er = set(S.glob("*")) if S.is_dir() else set(); druk("P", na=4); nieuw = (set(S.glob("*")) if S.is_dir() else set()) - er; eis("P bewaart foto", bool(nieuw), [q.name for q in nieuw]); eis("speler nog in leven", p.poll() is None)
    finally:
        (uit / "stop").touch()
        try: p.wait(15)
        except subprocess.TimeoutExpired: p.kill()
    print("alles goed" if not FOUT else f"{FOUT} fout"); sys.exit(bool(FOUT))


if __name__ == "__main__":
    import gpuwacht
    with gpuwacht.Wacht(): main()
