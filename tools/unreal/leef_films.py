"""De vijftien films van fase 8C: per film de scenes, en een opdracht om ze te maken.

python tools/unreal/leef_films.py [01 02 ...] [proef]        zonder nummers alles; proef = 640 beeldpunten en 6 beelden per seconde, om eerst te bekijken
Uit: renders/fase8c/NN_naam.mp4, 1920x1080, 30 beelden per seconde. Vaste tijdstap, dus te herhalen. traag=2 laat een scene op halve snelheid zien. Losse beelden gaan na een geslaagde film weg.
"""
import json, shutil, subprocess, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; W = H.parents[1]; UIT = W / "renders/fase8c"
P = lambda proef, van, tot, beeld, tekst, **k: dict(proef=proef, van=van, tot=tot, beeld=beeld, tekst=tekst, vacht=k.pop("vacht", True), **k)
def abc(proef, van, tot, tekst, beeld="zij"): return [P(proef, van, tot, beeld, f"{tekst}   linksboven A (fase 8B)   rechtsboven B   linksonder C (gekozen)   rechtsonder C dichterbij", variant=v, vak=1) for v in "ABC"]
def S(tekst, van, tot, beeld, **k): return dict(tekst=tekst, van=van, tot=tot, **(dict(beeld=beeld) if isinstance(beeld, str) else dict(beelden=beeld)), **k)
STIL = [[0, {}]]

F = {
 "01_locomotie_ABC": ("proeven", abc("05_ontspannen", 2, 6, "ontspannen 0,85 m/s") + abc("06_normaal", 2, 6, "normaal 1,3 m/s") + abc("08_snel", 2, 5, "snel 3,4 m/s") + abc("15_achteruit", 3, 7, "achteruit 0,5 m/s") + abc("14_op_de_plaats", 2, 8, "draaien op de plaats", "schuin")),
 "02_lopen_zijaanzicht": ("proeven", [P("04_zeer_langzaam", 3, 7, "zij", "zeer langzaam 0,4 m/s"), P("05_ontspannen", 2, 6, "zij", "ontspannen 0,85 m/s"), P("06_normaal", 2, 6, "zij", "normaal 1,3 m/s"), P("06_normaal", 2, 5, "zij", "normaal 1,3 m/s, halve snelheid", traag=2), P("07_stevig", 2, 5, "zij", "stevig 2,1 m/s"), P("08_snel", 2, 5, "zij", "snel 3,4 m/s"), P("03_beginnen", .5, 5, "zij", "beginnen: eerst gewicht verplaatsen, dan de eerste stap"), P("11_snel_stoppen", 1, 6, "zij", "noodstop uit 3,4 m/s")]),
 "03_lopen_voor_achter": ("proeven", [P("06_normaal", 2, 6, "voor", "normaal 1,3 m/s, voor"), P("06_normaal", 2, 6, "achter", "normaal 1,3 m/s, achter"), P("06_normaal", 2, 4.5, "achter", "achter, halve snelheid", traag=2), P("08_snel", 2, 4.5, "voor", "snel 3,4 m/s, voor"), P("08_snel", 2, 4.5, "achter", "snel 3,4 m/s, achter")]),
 "04_draaien_en_achterpoten": ("proeven", [P("14_op_de_plaats", 1, 9, "vast:achter", "draaien op de plaats, vaste camera"), P("14_op_de_plaats", 3, 8, "hiel", "achterpoten bij draaien, zonder vacht", vacht=False), P("12_afbuigen", 1, 8, "schuinachter", "links en rechts afbuigen"), P("16_opzij", 1, 6, "achter", "opzij stappen"), P("15_achteruit", 2, 7, "schuinachter", "achteruit")]),
 "05_voetcontact": ("proeven", [P("06_normaal", 2, 5, "voet", "voorvoet, zonder vacht", vacht=False), P("06_normaal", 2, 4.5, "hiel", "achtervoet, zonder vacht, halve snelheid", vacht=False, traag=2), P("19b_stenen", 5.5, 9.5, "laag", "over stenen", vacht=False), P("20_boomstam", 3, 8, "laag", "over een boomstam", vacht=False), P("17b_bergop_15", 4, 7, "laag", "bergop 15 graden"), P("22_sneeuw", 3, 6, "hiel", "sneeuw")]),
 "06_spieren_zonder_vacht": ("proeven", [P("06_normaal", 2, 6, "schouder", "schouder bij 1,3 m/s", vacht=False), P("06_normaal", 2, 4.5, "schouder", "schouder, halve snelheid", vacht=False, traag=2), P("07_stevig", 2, 5, "schuinachter", "bekken en dij bij 2,1 m/s", vacht=False), P("08_snel", 2, 5, "zij", "hele dier bij 3,4 m/s", vacht=False), P("17b_bergop_15", 4, 8, "schouder", "bergop 15 graden", vacht=False), P("14_op_de_plaats", 2, 7, "schuin", "draaien", vacht=False)]),
 "07_slurf_interactie": ("leef", [S("hangen en licht zwaaien", 2, 6, "slurf", hand=STIL, stil=1), S("oppakken: aanraken, sluiten, optillen", 7, 25, [[0, "slurf"]], start=[-3.27, 1.23, -.9], nood=dict(honger=1.), plan=["eten"]), S("grond aftasten", 1.5, 11, "slurf", hand=[[0, {}], [1, dict(slurf="tasten")]], stil=1), S("geuren opvangen", 1.5, 10, "kop", hand=[[0, {}], [1, dict(slurf="ruiken", alert=.5)]], stil=1), S("oprollen en loslaten", 1.5, 10, "slurf", hand=[[0, {}], [1, dict(slurf="oprollen")]], stil=1), S("dezelfde beweging zonder vacht", 1.5, 10, "slurf", hand=[[0, {}], [1, dict(slurf="oprollen")]], stil=1, vacht=None)]),
 "08_gezicht_en_ogen": ("leef", [S("ogen, zonder vacht: blik wisselt, oogleden volgen", 1, 12, "oog", vacht=None, stil=1, hand=[[0, {}], [3, dict(blik=[.5, 0.])], [6, dict(blik=[-.5, 0.])], [9, dict(blik=[0., .3])]]), S("zelfde bewegingen met vacht", 1, 10, "gezicht", stil=1, hand=[[0, {}], [3, dict(blik=[.5, 0.])], [6, dict(blik=[-.5, 0.])]]), S("kauwen, zonder vacht", 1, 8, "gezicht", vacht=None, stil=1, hand=[[0, dict(kauwt=1.)]]), S("alert", 1, 8, "kop", stil=1, hand=[[0, {}], [2.5, dict(alert=1., blik=[.4, 0.])]])]),
 "09_ademhaling_en_rust": ("leef", [S("rust, flank zonder vacht: ongeveer 6 ademhalingen per minuut", 2, 24, "flank", vacht=None, stil=1, hand=STIL), S("na inspanning", 26, 38, "flank", vacht=None, stil=1, start=[30, 6, .0], hand=[[0, dict(wens=dict(v=3.4))], [24, {}]]), S("rustig stilstaan met vacht en lichte wind", 2, 24, "schuin", stil=1, hand=[[0, dict(moe=.6)]], wind="licht")]),
 "10_autonoom_gedrag": ("leef", [S("zelfstandig: niemand stuurt, geen vaste volgorde", 1, 91, [[0, "wijd"], [16, "schuin"], [32, "zij"], [46, "kop"], [60, "wijd"], [76, "schuin"]], zaad=2, start=[6, 2, .4], wind="licht")]),
 "11_voedsel_pakken_en_eten": ("leef", [S("zien, erheen lopen, afremmen, pakken, naar de mond, kauwen", 9, 53, [[0, "schuin"], [22, "slurf"], [30.5, "mond"], [38, "gezicht"], [46, "schuin"]], start=[0, 0, 0], nood=dict(honger=1.), plan=["eten"]), S("van opzij, zonder vacht", 24, 37, "mond", start=[0, 0, 0], nood=dict(honger=1.), plan=["eten"], vacht=None)]),
 "12_obstakels_en_navigatie": ("leef", [S("om de rotsen heen naar een takje", 2, 40, [[0, "wijd"], [20, "bovenop"]], start=[-1, -5, .85], nood=dict(honger=1.), plan=["eten"], zaad=1), S("struik, paal en stam ontwijken", 2, 32, "wijd", start=[21, 9.5, .1], plan=["wandelen", "elders"], zaad=3)]),
 "13_vacht_in_beweging": ("leef", [S("windstil", 3, 7, "flank", stil=1, hand=STIL), S("lichte wind", 3, 8, "flank", stil=1, hand=STIL, wind="licht"), S("stevige wind", 3, 9, "flank", stil=1, hand=STIL, wind="stevig"), S("lopen 1,3 m/s", 4, 9, "schuin", stil=1, hand=[[0, dict(wens=dict(v=1.3))]], start=[10, 0, 0]), S("snel en stoppen", 8, 14, "zij", stil=1, hand=[[0, dict(wens=dict(v=3.4))], [10, {}]], start=[30, 6, 0])]),
 "14_meerdere_mammoeten": ("leef", [S("vier mammoeten met eigen maat, gang en karakter; de achterste drie met lichtere vacht", 4, 34, [[0, [[-15, -13, 5.], [2, 1, 1], 30]], [16, "wijd"]], dieren=4, plekken=[[0, 0, 0], [5, 8, .5], [11, -4, -.2], [14, 7, .3]], vacht_ver="200000", wind="licht")]),
 "15_final_showcase": ("leef", [S("", 2, 22, [[0, "wijd"], [10, "schuin"]], start=[8, 6, .35], zaad=0, nood=dict(honger=.3, nieuws=1.), plan=["onderzoeken"], wind="licht"), S("", 14, 50, [[0, "schuin"], [22, "slurf"], [30.5, "mond"], [38, "gezicht"], [45, "wijd"]], start=[0, 0, 0], nood=dict(honger=1.), plan=["eten"], wind="licht"), S("", 2, 14, "voor", start=[14, 6, .1], zaad=0, plan=["wandelen"], wind="licht"), S("", 3, 16, "zij", start=[0, 0, 0], plan=["rusten"], nood=dict(rust=1.), wind="matig")]),
}


def maak(naam, proef=False):
    wereld, L = F[naam]; (map_ := W / "cache/8c/films").mkdir(parents=True, exist_ok=True); j = map_ / f"{naam}.json"; j.write_text(json.dumps(L), encoding="utf8"); uit = (map_ if proef else UIT) / f"{naam}.mp4"; t = time.time()
    r = subprocess.run([sys.executable, str(H / "looplab.py"), "film", str(uit), str(j), f"wereld={wereld}", *(["soort=leef"] if wereld == "leef" else []), *(["breed=640", "fps=6"] if proef else ["breed=1920", "fps=30"])], capture_output=True, text=True, errors="replace"); goed = r.returncode == 0 and uit.is_file()
    print(f"{naam}: {'goed' if goed else 'MISLUKT'}, {time.time() - t:.0f} s, {uit.stat().st_size // 1024 if uit.is_file() else 0} kB", flush=True); goed or print(r.stdout[-1200:] + r.stderr[-1200:], flush=True)
    if goed and not proef: import unreal as U; shutil.rmtree(U.UIT / f"loop_film_{naam}", ignore_errors=True)
    return goed


if __name__ == "__main__":
    a = sys.argv[1:]; proef = "proef" in a; n = [x for x in a if x != "proef"]; UIT.mkdir(parents=True, exist_ok=True); fout = 0
    for naam in F:
        if n and not any(naam.startswith(x) for x in n): continue
        if shutil.disk_usage(W).free < 12e9: raise SystemExit("minder dan 12 GB vrij; gestopt")
        fout += not maak(naam, proef)
        if fout > 2: raise SystemExit("drie films mislukt; gestopt")
