"""Speelt het testlevel echt in een venster: toetsen W A S D, spatie, Shift en de muis, en controleert wat de speler doet. Ongeveer een halve minuut; laat de muis even los.

python tools/unreal/toets_speler.py
Stuurt alleen invoer als het eigen spelvenster vooraan staat.
"""
import ctypes as C, json, os, subprocess, sys, time
from ctypes import wintypes as W
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import unreal as U
u = C.windll.user32; SCAN = dict(W=0x11, A=0x1E, S=0x1F, D=0x20, SPATIE=0x39, SHIFT=0x2A)


class MI(C.Structure): _fields_ = [("dx", W.LONG), ("dy", W.LONG), ("d", W.DWORD), ("f", W.DWORD), ("t", W.DWORD), ("e", C.c_size_t)]
class KI(C.Structure): _fields_ = [("v", W.WORD), ("s", W.WORD), ("f", W.DWORD), ("t", W.DWORD), ("e", C.c_size_t)]
class UN(C.Union): _fields_ = [("m", MI), ("k", KI)]
class IN(C.Structure): _fields_ = [("soort", W.DWORD), ("u", UN)]


def venster(pid):
    uit = []
    def f(h, _):
        p = W.DWORD(); u.GetWindowThreadProcessId(h, C.byref(p))
        if p.value == pid and u.IsWindowVisible(h): uit.append(h)
        return True
    u.EnumWindows(C.WINFUNCTYPE(C.c_bool, W.HWND, W.LPARAM)(f), 0); return uit[0] if uit else None


def main():
    uit = U.UIT / "speler"; uit.mkdir(parents=True, exist_ok=True); [q.unlink() for q in uit.glob("*") if q.is_file()]
    p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), "/Game/Genesis/Lab/L_testlab", "-game", "-EnablePython", "-windowed", "-ResX=1280", "-ResY=720", "-NoSound", "-nosplash", "-unattended", f"-ExecCmds=py {(H / 'speler_spel.py').as_posix()}", f"-abslog={uit / 'speler.log'}"], env={**os.environ, "GENESIS_SPELER": str(uit)}); fase = {}
    def stand(): return json.loads((uit / "speler.json").read_text(encoding="utf8"))
    def stuur(i):
        if u.GetForegroundWindow() != h: raise RuntimeError("Het spelvenster staat niet vooraan; er is geen invoer gestuurd")
        u.SendInput(1, C.byref(i), C.sizeof(IN))
    def toets(k, neer): i = IN(1); i.u.k = KI(0, SCAN[k], 8 | (0 if neer else 2), 0, 0); stuur(i)
    def druk(naam, ks, duur):
        a = time.time()
        try: [toets(k, True) for k in ks]; time.sleep(duur)
        finally: [toets(k, False) for k in ks if u.GetForegroundWindow() == h]
        time.sleep(.5); fase[naam] = (a, a + duur + .4)
    try:
        t = time.time()
        while not (uit / "speler.json").is_file():
            time.sleep(.5)
            if p.poll() is not None or time.time() - t > 60: raise RuntimeError("Spel startte niet, zie speler.log")
        time.sleep(4); h = venster(p.pid); u.SetForegroundWindow(h); time.sleep(1)
        if u.GetForegroundWindow() != h: r = W.RECT(); u.keybd_event(0x12, 0, 0, 0); u.keybd_event(0x12, 0, 2, 0); u.SetForegroundWindow(h); time.sleep(1)
        (uit / "foto-begin").touch(); time.sleep(1.5)
        for naam, ks, d in (("W", ["W"], 1.), ("S", ["S"], 1.), ("A", ["A"], 1.), ("D", ["D"], 1.), ("rennen", ["SHIFT", "W"], 1.), ("springen", ["SPATIE"], .1)): druk(naam, ks, d)
        a = time.time()
        for _ in range(40): i = IN(0); i.u.m = MI(8, 3, 0, 1, 0, 0); stuur(i); time.sleep(.015)
        time.sleep(.4); fase["muis"] = (a, time.time()); (uit / "foto-eind").touch(); time.sleep(1.5)
    finally:
        (uit / "foto-stop").touch()
        try: p.wait(15)
        except subprocess.TimeoutExpired: p.kill()
    s = stand(); goed = True; tussen = lambda n: [q for q in s["rij"] if fase[n][0] <= q[0] <= fase[n][1]]
    def eis(naam, ok, w): nonlocal goed; goed &= bool(ok); print("GOED " if ok else "FOUT ", naam, w)
    d = lambda n, i: round(tussen(n)[-1][i] - tussen(n)[0][i], 1)
    eis("ooghoogte in cm", 155 < s["rij"][20][6] < 175, s["rij"][20][6]); eis("W vooruit", 100 < d("W", 1) < 260, d("W", 1)); eis("S achteruit", -260 < d("S", 1) < -100, d("S", 1)); eis("A links", d("A", 2) < -100, d("A", 2)); eis("D rechts", d("D", 2) > 100, d("D", 2)); eis("Shift sneller", d("rennen", 1) > 1.6 * d("W", 1), d("rennen", 1)); eis("springen", max(q[3] for q in tussen("springen")) - tussen("springen")[0][3] > 20, round(max(q[3] for q in s["rij"]) - s["rij"][20][3], 1)); k = lambda i: round((d("muis", i) + 180) % 360 - 180, 1); eis("muis naar rechts draait rechts", 3 < k(5) < 170, k(5)); eis("muis omlaag kijkt omlaag", -89 < k(4) < -1, k(4)); sys.exit(not goed)


if __name__ == "__main__": main()
