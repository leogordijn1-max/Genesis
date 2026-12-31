# Genesis-bibliotheek

Startpunt voor elke nieuwe creature of omgeving. Lees dit bestand, zoek daarna gericht. De hele repository lezen is niet nodig.

```
python tools/genesis/zoek.py                     alle technieken, een regel per stuk
python tools/genesis/zoek.py vacht               wanneer geschikt, knoppen, combinaties, fouten, bewijs
python tools/genesis/zoek.py --fouten            alles wat eerder misging
python tools/genesis/zoek.py --profielen         welke wezens en werelden er zijn, en wat nog gebouwd moet worden
python tools/genesis/toets.py                    werkt alles nog?
```

Geen losse Python? Die van Blender werkt ook: `C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe`.

## Waar staat wat

| Vraag | Bestand |
|---|---|
| Welke techniek past, en waarom | [technieken.json](../../tools/genesis/technieken.json), via `zoek.py` |
| Hoe ziet een profiel eruit | [profielen.md](profielen.md) |
| Wat ontbreekt nog, zoals veren of schubben | [uitbreidingen.md](uitbreidingen.md) |
| Hoeveel tijd kost iets | [efficientie.md](efficientie.md) |
| Wat staat niet in Git | [bestanden.md](bestanden.md) |
| Wat is er getest in fase 7 | [verslag](../fase7/README.md) |
| Hoe draait een wezen realtime, en wat mag het kosten | [fase 7.5B](../fase7.5b/README.md) |

## Indeling

De code staat waar hij stond. `tools/genesis` is de ingang en bevat alleen wat nog niet algemeen bestond. De werkende mammoetscripts blijven de referentie waartegen getoetst wordt.

| Domein | Algemeen, zo te gebruiken | Per soort opnieuw |
|---|---|---|
| Anatomie | `genesis/keuring.py`, `genesis/houding.py` | `mammoet/maten.py` |
| Vorm | `mammoet/sdf.py`, `mammoet/plooi.py`, `genesis/vormbouw.py` | `mammoet/vorm.py` |
| Topologie en UV | `retopo/diagnose.py`, `huid.py`, delen van `net.py` | ringen en naden in `net.py`, vlekken in `herstel.py` |
| Huid, ogen, ivoor | `dier/stoffen.py`, `huidstudie/velden.py:golf`, `huidstudie/kaart.py` | `dier/lijfvelden.py`, `dier/kaarten.py`, `dier/bouw.py` |
| Vacht | `vacht/groom.py`, `gidsen.py`, `knopen.py`, `stof.py`, `bak.py`, `weergave.py` | een profiel in `vacht/profielen` |
| Verwering | `vacht/sneeuw.py` | `VERWERING` in het wezenprofiel, of `--wezen auto` |
| Landschap | `wereld/terrein.py`, `afdruk.py`, `rotsen.py`, `begroeiing.py`, `detail.py`, `gebergte.py` | een profiel in `wereld/profielen` |
| Lucht, licht, beeld | `wereld/stoffen.py`, `weer.py`, `licht.py`, `kleur.py`, `genesis/kader.py` | idem |
| Render en meting | `apparaat.py`, `genesis/meten.py`, `wereld/render.py` | |
| Realtime in Unreal | `unreal/uitvoer.py`, `invoer.py`, `bouw.py`, `meting.py`, `verslag.py`, `overgang.py` | botten in `unreal/profielen` |
| Volledig dier in Unreal | `unreal/huid_uit.py`, `vacht_uit.py`, `vacht_usd.py`, `dier_invoer.py`, `showcase.py`, `kijker.py`, `dier_meting.py` | `unreal/profielen/mammoet.json` |
| Rig en beweging | `rig/lagen.py`, `skelet.py`, `besturing.py`, `correctie.py`, `wissel.py`, `proef.py`, `toets_rig.py`, `vachtveld.py`, `uitvoer.py` | `rig/profielen/mammoet.py`, `proeven_mammoet.py`, regels in `net_en_gewicht.py` en `maak_rig.py` |
| Rig in Unreal | `unreal/rig_invoer.py`, `riglab.py`, `kijker.py` met rignaam | `unreal/profielen/mammoet.json` |
| Controle en back-up | `genesis/toets.py`, `keuring.py`, `herbouw.py`, `veilig.py` | |

In eigen scripts laad je modules met `genesis.haal("wereld/stoffen")`. Er zijn namelijk twee bestanden `stoffen.py` en twee mappen `profielen`. Met een gewone import wint stilletjes de eerste.

## Vijf soorten keuzes, vijf plekken

| Soort | Voorbeeld | Plek |
|---|---|---|
| Algoritme | hoe een rimpel vertakt | module in `tools` |
| Soort | vier poten, slurf, lange vacht | `SOORT`, `STAND`, `VERWERING` in het wezenprofiel |
| Individu | linkertand korter, littekens | `INDIVIDU` |
| Omgeving | rivier, sneeuwdikte, wind | wereldprofiel |
| Smaak | licht, camera, houding | `KUNST` |

Komt een getal van een dier in een algemene module terecht, dan valt dat op bij `toets.py keten`: de proefvorm daar heeft drie poten, een andere maat en een andere kijkrichting.

## Volgorde voor een nieuw wezen

Maten, vorm, keuring, net, UV, huid en ogen, bedekking, houding, bakken, wereld, eindbeeld. Sla je het ringennet over, dan heb je een stilstaand beeld dat nooit goed kan bewegen. De opdracht `/nieuw-creature` loopt deze stappen langs.

Moet het wezen speelbaar worden, dan volgt daarna de overdracht naar Unreal met `zoek.py realtime`. Houd het aan het [prestatiebudget](../fase7.5b/README.md#prestatiebudget).

## Volledig dier naar Unreal

Elk script beschrijft bovenin zijn eigen aanroep. Volgorde:

1. In Blender: `huid_uit.py` (net en kaarten), `vacht_uit.py` (alle haren), `vacht_usd.py` per dichtheid.
2. `unreal.py dier ...` met `kaarten`, `stoffen`, `net` en `groom=AANTAL`.
3. `kijker.py` schrijft de viewer; voer het resultaat uit via de Unreal-verbinding. Daarna `unreal.py showcase`.
4. Toetsen: `toets_kijker.py`. Vergelijken: `ijkbeeld.py`, `beelden.py`, `kleurmaat.py`. Meten: `dier_meting.py`, `beweging.py`.

## Rig naar Unreal

1. In Blender: `rig/lagen.py`, `net_en_gewicht.py`, `maak_rig.py`, `correctie.py`. Daarna `toets_rig.py` en `proef.py meet`.
2. `rig/vachtveld.py` en opnieuw `vacht_usd.py` met dat bestand als vijfde argument.
3. `rig/uitvoer.py` met `net=...` en `beweging`, daarna `rig/bak_normaal.py`.
4. `unreal.py rig ...` met `kaarten`, `stoffen`, `net`, `beweging`, `groom=AANTAL`, `binding=AANTAL`.
5. `kijker.py` met de rignaam en proefmodule, uitvoeren via de Unreal-verbinding, dan `unreal.py riglab ... level`.
6. Toetsen: `toets_kijker.py rig`. Meten: `dier_meting.py ... rig=stil,beweegt`.

## Slurf of grijpstaart

Voor een keten die zelf zijn vorm houdt, iets bereikt, ergens op ligt of iets vastpakt. Zie [fase 8A.5](../fase8a5/README.md).

| Laag | Bestand | Weet van het dier |
|---|---|---|
| Rekenkern | `rig/slurf_kern.py` | niets; krijgt punten, stralen, stijfheid en botsvormen |
| Gegevens | `rig/slurf_gegevens.py` uit een rig, of `rig/slurf_keten.py` uit alleen punten en stralen | leest `SLURFSPIER`, `BOTSING` en `GRIJPPUNT` uit het profiel |
| Tijdlijn en vastpakken | `rig/slurf_regie.py` | niets |
| Proeven | `rig/proeven_slurf.py` | alles: doelen, camera's, voorwerpen |

1. Een dier met botten: `rig/slurf_gegevens.py`, daarna `rig/slurf_lijf.py` met een eigen proefmodule. Een losse staart of tentakel: `slurf_keten.maak(...)`.
2. `rig/slurf_reeks.py` rekent alle proeven in seconden door, zonder Blender. Regel hier af.
3. `rig/slurf_huid.py meet` meet doorsnijding, rek en volume op de echte huid. Geloof stap 2 pas als deze stap het bevestigt.
4. `unreal.py script unreal/slurf_rig.py` bouwt de Control Rig uit dezelfde kern, `slurf_lab.py` het testlevel.
5. `slurflab.py gelijk` vergelijkt Unreal met Python, `film` neemt op, `meet` meet de prestaties, `speel` start de speelbare versie.
6. `rig/slurf_opname.py` zet de uitkomst als acties terug in Blender. Films naast elkaar: `unreal/naast_film.py`.

Alleen een staart die naslingert heeft dit niet nodig. De kern zelf is getoetst met een losse keten (`toets.py slurf`), maar nog niet op een ander dier.

## Lopen

Voor een dier op vier poten dat zelf over een wereld loopt. Zie [fase 8B](../fase8b/README.md).

| Laag | Bestand | Weet van het dier |
|---|---|---|
| Rekenkern: klok, voetplaatsing, romp, poten, naveren | `rig/gang_kern.py` | niets; krijgt maten, gewrichten en tempo |
| Rijgedrag: optrekken, remmen, draaien | `rig/gang_regie.py` | leest grenzen uit het profiel |
| Gegevens uit de rig | `rig/gang_gegevens.py` | leest botten en `GANG`, `SPIEREN`, `VEREN` |
| Spiervormen | `rig/spieren.py` | leest `SPIEREN` |
| Terrein als formule en als net | `rig/terrein.py`, `rig/terrein_mesh.py` | niets |
| Proeven | `rig/profielen/proeven_gang.py` | snelheden en startplekken |
| Unreal: rig, level, spel, meting | `unreal/loop_rig.py`, `loop_lab.py`, `loop_spel.py`, `loop_speel.py`, `loop_meet.py` | camera's en testtraject |
| Traagheid van de vacht | `unreal/loop_vacht.py` | stijfheid en demping |

1. Zoek metingen van het dier of een levende verwant. Schrijf een profiel zoals `rig/profielen/mammoet_gang.py` en zet bij elk getal of het gemeten, omgerekend of verzonnen is.
2. `gang_gegevens.py`, dan `gang_reeks.py`: alle proeven in een halve minuut, zonder Blender. Regel hier af.
3. `gang_huid.py meet` op de echte huid. Geloof stap 2 pas als deze stap het bevestigt.
4. `unreal.py script unreal/loop_rig.py`, dan `loop_lab.py`. Niet tegelijk: het level laadt de rig.
5. `looplab.py gelijk` vergelijkt met Python, `film` neemt op, `meet` meet, `speel` start.

**Per dier opnieuw onderzoeken:** volgorde en tempo van de voeten, of er een zweeffase is, gewrichtsbereik, hoe de voet landt en afrolt, gewicht voor en achter, wat naslingert.

**Verwachting, niet getest:** olifant en neushoorn liggen dichtbij, omdat ze zwaar zijn en vlak neerkomen. Nijlpaard en beer vragen een andere voet. Wolf en katachtigen lopen op hun tenen en draven of galopperen; de kern kent alleen een stap waarbij er altijd een voet staat. Tweevoeters passen niet: de kern gaat uit van vier poten.

## Zelfstandig leven

Voor een dier dat zelf kiest wat het doet. Zie [fase 8C](../fase8c/RESULTATEN.md). Alles is gewone Python zonder Unreal: dezelfde klasse draait in de proef en in het spel.

| Laag | Bestand | Weet van het dier |
|---|---|---|
| Behoeften, keuze en reeksen | `rig/gedrag.py` | leest `NOOD`, `ETEN`, `REIK`, `TANDEN` uit `profielen/mammoet_geest.py`; de slurfreeksen horen bij een dier met een slurf |
| Route | `rig/route.py` | halve breedte en steilste helling |
| Adem, blik, knipperen, oren, kauwen | `rig/leven.py` | leest `ADEM`, `BLIK`, `LEVEN` |
| Handelingen met de slurf | `rig/slurf_doen.py` | maten van slurf en mond |
| Alles samen, met voorwerpen | `rig/leefdier.py` | maat van takje en bek |
| Verschil per dier | `rig/individu.py` | grenzen waarbinnen alles getest is |
| Wereld en wind | `rig/leefwereld.py`, `rig/wind.py` | niets |
| Proef zonder beeld | `rig/leef_sim.py` | dikte van de poten |
| Unreal | `unreal/leef_spel.py`, `leef_speel.py`, `leef_films.py` | camera's |

1. Laat het dier eerst lopen en grijpen. Gedrag maakt fouten daarin zichtbaar, het lost ze niet op.
2. Schrijf een geestprofiel. Zet bij elk getal of het gemeten is; voor uitgestorven dieren is bijna alles een keuze.
3. `leef_sim.py` met acht zaden van vijf minuten. Elke fout heeft een zaad, tijd en plek en is te herhalen.
4. Pas daarna Unreal: rig bouwen, `looplab.py film`, bekijken, meten.

**Kosten:** Python 0,7 ms per beeld voor een dier, 2,8 ms voor acht.

**Per dier opnieuw onderzoeken:** wat het eet en hoe, hoe breed het is met horens of slagtanden, waar het van schrikt, hoe het rust.

**Verwachting, niet getest:** route, levenstekens en de keuze op behoeften passen bij neushoorn, beer, wolf, tijger en paard. De eetreeks niet: die is voor een slurf en moet per bek of klauw opnieuw. Jagen, een roedel, vliegen en zwemmen bestaan niet.

Een verbeterde versie krijgt een eigen naam, zoals `MammoetV2`. Zo blijft de goedgekeurde versie heel en kun je beide in hetzelfde level vergelijken. De scripts die een spel starten zijn beveiligd met `gpuwacht.py`.

Alles wat bij een dier hoort staat in het profiel. Een nieuw dier krijgt een nieuw profiel, geen nieuwe scripts.
