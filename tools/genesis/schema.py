"""Vaste vorm van profielen, zodat elk nieuw wezen en elke nieuwe wereld dezelfde vragen beantwoordt. Alleen gegevens en controle, geen bpy."""

# wat er bestaat en wat later nodig is; een profiel mag een open systeem noemen, dan meldt de controle dat het nog gebouwd moet worden
BEDEKKING = dict(huid="getest", vacht="getest", schubben="open", veren="open", exoskelet="open", slijm="open", kristal="open")
LEDEMATEN = dict(poot="getest", slurf="getest", staart="getest", klauw="open", hand="open", vleugel="open", vin="open", tentakel="open", gelede_poot="open")
HARD = dict(slagtand="getest", nagel="getest", oog="getest", tand="aanpassen", hoorn="aanpassen", gewei="open", snavel="open", schild="open")
BRONNEN = ("F", "A", "O")
WEZEN = ("NAAM", "STATUS", "SOORT", "INDIVIDU", "KUNST", "TECHNIEK", "STAND", "VERWERING", "KEUR", "BESTANDEN", "VERSLAGEN")
WERELD = ("NAAM", "STATUS", "BRON", "GEOGRAFIE", "SEIZOEN", "KUNST", "LAGEN", "WEZENS", "BESTANDEN", "VERSLAGEN")
STATUS = ("getest", "concept")


def controleer(p, soort):
    """Geeft (fouten, nog te bouwen)."""
    fout = [f"{k} ontbreekt" for k in (WEZEN if soort == "creatures" else WERELD) if not hasattr(p, k)]; bouw = []
    if fout: return fout, bouw
    if p.STATUS not in STATUS: fout.append("STATUS moet zijn: " + " of ".join(STATUS))
    if soort == "creatures":
        for groep, namen in ((BEDEKKING, p.SOORT["bedekking"]), (LEDEMATEN, [q["soort"] for q in p.SOORT["ledematen"]]), (HARD, p.SOORT["harde_delen"])):
            for n in namen:
                if n not in groep: fout.append(f"onbekend onderdeel {n}")
                elif groep[n] != "getest": bouw.append(f"{n}: {groep[n]}")
        fout += [f"bron ontbreekt bij '{t}'" for t, b in p.SOORT["kenmerken"] if b not in BRONNEN]
        if "vacht" in p.SOORT["bedekking"] and not p.SOORT.get("vacht"): fout.append("vacht genoemd zonder vachtprofiel")
        if p.STATUS == "getest" and bouw: fout.append("status getest kan niet met onderdelen die nog gebouwd moeten worden")
    return fout, bouw


def verwijzingen(p):
    """Alle teksten van de vorm 'groep/module' of 'groep/module:NAAM' in een profiel."""
    import re
    uit = []
    def loop(w):
        if isinstance(w, str) and re.fullmatch(r"(wereld|vacht|dier|retopo|huidstudie|mammoet)/[a-z0-9_.]+(:\w+)?", w): uit.append(w)
        elif isinstance(w, dict): [loop(q) for q in w.values()]
        elif isinstance(w, (tuple, list)): [loop(q) for q in w]
    [loop(v) for k, v in vars(p).items() if k.isupper()]; return uit
