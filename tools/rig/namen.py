"""Zoekt namen die twee rekenkernen allebei gebruiken. In Unreal delen gang_kern.py en slurf_kern.py een geheugen: een hulpvariabele van de een die net zo heet als een invoer van de ander overschrijft die stilletjes (fase 8C: `doel`).

python tools/rig/namen.py      geeft code 1 bij een dubbele naam. loop_rig.py roept botst() aan voor het bouwen.
"""
import ast, sys
from pathlib import Path


def toegekend(pad):
    """Alle namen die een kern zelf vult: toekenningen en lussen, zonder zijn parameters."""
    U = {}
    for f in ast.parse(Path(pad).read_text(encoding="utf8")).body:
        if not isinstance(f, ast.FunctionDef): continue
        arg = {a.arg for a in f.args.args}
        for n in ast.walk(f):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id not in arg: U.setdefault(n.id, f"{f.name}:{n.lineno}")
    return U


def botst():
    H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import gang_kern as G, slurf_kern as K; uit = []
    leden = lambda M: {n for d in dir(M) if d.isupper() and isinstance(getattr(M, d), dict) for n in getattr(M, d)}
    for wie, pad, ander in (("gang_kern", H / "gang_kern.py", leden(K)), ("slurf_kern", H / "slurf_kern.py", leden(G))): uit += [f"{wie}.{waar} vult `{n}`, maar dat is een vaste naam van de andere kern" for n, waar in toegekend(pad).items() if n in ander]
    return uit


if __name__ == "__main__": f = botst(); print("\n".join(f) or "geen dubbele namen"); sys.exit(bool(f))
