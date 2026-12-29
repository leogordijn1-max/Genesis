"""Tijd, werkgeheugen en videogeheugen meten, met noodrem. Buiten Windows of zonder NVIDIA blijven die waarden 0 en werkt de noodrem niet."""
import ctypes, os, subprocess, sys, threading, time


def geheugen():
    """Werkgeheugen van dit proces in MB."""
    if sys.platform != "win32": return 0
    import ctypes.wintypes as w
    class M(ctypes.Structure): _fields_ = [("cb", w.DWORD), ("fout", w.DWORD)] + [(f"s{i}", ctypes.c_size_t) for i in range(9)]
    try: m = M(); m.cb = ctypes.sizeof(M); K = ctypes.windll.kernel32; K.GetCurrentProcess.restype = w.HANDLE; f = K.K32GetProcessMemoryInfo; f.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD]; f(K.GetCurrentProcess(), ctypes.byref(m), m.cb); return int(m.s0 / 1e6)
    except (AttributeError, OSError): return 0


def vrij():
    """Vrij werkgeheugen van de pc in MB, of None als dat niet te meten is."""
    if sys.platform != "win32": return None
    class S(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("p", ctypes.c_ulong)] + [(f"q{i}", ctypes.c_ulonglong) for i in range(7)]
    s = S(); s.l = ctypes.sizeof(S); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)); return int(s.q1 / 1e6)


def videogeheugen():
    try: return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout.split()[0])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired): return 0


def meet(fn, noodrem=1500):
    """Voert fn uit en meet tijd en geheugen. Stopt het hele proces (code 3) als er minder dan noodrem MB vrij is."""
    uit = dict(ram_mb=0, vram_mb=0, vrij_min_mb=10 ** 9); stop = threading.Event()
    def kijk():
        while not stop.is_set():
            v = vrij(); uit["ram_mb"] = max(uit["ram_mb"], geheugen())
            if v is not None:
                uit["vrij_min_mb"] = min(uit["vrij_min_mb"], v)
                if v < noodrem: print("NOODREM: nog", v, "MB vrij, render gestopt", flush=True); os._exit(3)
            uit["vram_mb"] = max(uit["vram_mb"], videogeheugen()); stop.wait(.5)
    d = threading.Thread(target=kijk, daemon=True); d.start(); t = time.time()
    try: fn()
    finally: stop.set(); d.join()
    uit["seconden"] = round(time.time() - t, 1); return uit
