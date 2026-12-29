"""Genesis-bibliotheek: herbruikbare onderdelen voor creatures en omgevingen. Begin bij docs/genesis/README.md.

    import genesis
    G = genesis.haal("vacht/groom")                 # bestaande module uit tools/, zonder naambotsingen
    dier = genesis.creature("mammoet")              # profiel met gegevens
    wereld = genesis.wereld("mammoetsteppe_winter")

Waarom haal(): tools/wereld en tools/dier hebben allebei een stoffen.py, en tools/wereld en tools/vacht allebei een map profielen.
Met gewone imports wint stilletjes de eerste op het zoekpad. haal() houdt elke map apart.
"""
import importlib, sys
from contextlib import contextmanager
from pathlib import Path

T = Path(__file__).resolve().parents[1]; R = T.parent
if str(T) not in sys.path: sys.path.insert(0, str(T))
# mappen die een groep zelf op het zoekpad verwacht, eigen map eerst
NODIG = {"wereld": ("dier", "huidstudie"), "vacht": ("dier", "huidstudie"), "dier": ("huidstudie", "vacht"), "retopo": ("mammoet",), "huidstudie": ("retopo",), "mammoet": ()}
_groepen = {}


def _uit_tools(m):
    f = getattr(m, "__file__", None) or next(iter(getattr(m, "__path__", [])), None)
    try: p = Path(f).resolve().relative_to(T).parts
    except (TypeError, ValueError): return False
    return len(p) > 1 and p[0] != "genesis"


@contextmanager
def groep(naam):
    """Binnen dit blok gelden de imports van tools/<naam>. Nodig als een functie zelf nog iets importeert."""
    if naam not in NODIG: raise KeyError(f"onbekende groep {naam}; kies uit {', '.join(NODIG)}")
    pad = list(sys.path); buiten = {k: m for k, m in sys.modules.items() if _uit_tools(m)}
    for k in buiten: del sys.modules[k]
    sys.modules.update(_groepen.get(naam, {})); sys.path[:0] = [str(T / q) for q in (naam, *NODIG[naam])]
    try: yield
    finally:
        _groepen[naam] = {k: m for k, m in sys.modules.items() if _uit_tools(m)}
        for k in _groepen[naam]: del sys.modules[k]
        sys.modules.update(buiten); sys.path[:] = pad


def haal(naam):
    """'wereld/stoffen' of 'vacht/profielen.wolf' -> module."""
    g, _, m = naam.partition("/")
    with groep(g): return importlib.import_module(m)


def creature(naam): return importlib.import_module("genesis.profielen.creatures." + naam)


def wereld(naam): return importlib.import_module("genesis.profielen.werelden." + naam)


def namen(soort): return sorted(p.stem for p in (Path(__file__).parent / "profielen" / soort).glob("*.py") if not p.stem.startswith("_"))
