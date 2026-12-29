"""Snel opzoeken wat Genesis al kan. Gewone Python, geen Blender nodig.

python tools/genesis/zoek.py                  een regel per techniek
python tools/genesis/zoek.py vacht sneeuw     alles over technieken waarin een van de woorden voorkomt
python tools/genesis/zoek.py --fouten [woord] alleen bekende fouten
python tools/genesis/zoek.py --profielen      wezens, werelden en wat nog gebouwd moet worden
"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
TECHNIEKEN = json.loads((H / "technieken.json").read_text(encoding="utf8"))["technieken"]


def zoek(woorden):
    """Een treffer in id of domein gaat voor; anders telt alle tekst."""
    w = [q.lower() for q in woorden]; r = [t for t in TECHNIEKEN if any(q in t["id"] or q in t["domein"] for q in w)]; return r or [t for t in TECHNIEKEN if any(q in json.dumps(t, ensure_ascii=False).lower() for q in w)]


def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf8")
    a = sys.argv[1:]
    if "--profielen" in a:
        import genesis; from genesis import schema
        for s, haal in (("creatures", genesis.creature), ("werelden", genesis.wereld)):
            for n in genesis.namen(s): p = haal(n); f, b = schema.controleer(p, s); print(f"{s[:-1] if s == 'creatures' else 'wereld'} {n}: {p.NAAM}, {p.STATUS}" + (f", nog bouwen: {', '.join(b)}" if b else "") + (f", FOUT: {'; '.join(f)}" if f else ""))
        for naam, d in (("bedekking", schema.BEDEKKING), ("ledematen", schema.LEDEMATEN), ("harde delen", schema.HARD)): print(f"{naam}: " + ", ".join(f"{k} ({v})" for k, v in d.items()))
        return
    fouten = "--fouten" in a; w = [q for q in a if not q.startswith("--")]; T = zoek(w) if w else TECHNIEKEN
    if not T: print("Niets gevonden. Bestaat de techniek nog niet, kijk dan in docs/genesis/uitbreidingen.md."); return
    for t in T:
        if fouten: [print(f"{t['id']}: {f}") for f in t["fouten"]]
        elif not w: print(f"{t['id']:15} {t['status']:11} {t['hergebruik']:9} {t['wat']}")
        else: print(f"\n{t['id']} · {t['domein']} · {t['status']} · hergebruik: {t['hergebruik']}\n  {t['wat']}\n  modules    {', '.join(t['modules'])}\n  wanneer    {t['wanneer']}" + (f"\n  niet voor  {t['niet']}" if t["niet"] else "") + (f"\n  knoppen    {'; '.join(t['knoppen'])}" if t["knoppen"] else "") + (f"\n  samen met  {', '.join(t['combineert'])}" if t["combineert"] else "") + "".join(f"\n  let op     {f}" for f in t["fouten"]) + f"\n  waarom     {t['waarom']}\n  bewijs     {t['bewijs']}")


if __name__ == "__main__": main()
