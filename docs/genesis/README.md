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

Een verbeterde versie krijgt een eigen naam, zoals `MammoetV2`. Zo blijft de goedgekeurde versie heel en kun je beide in hetzelfde level vergelijken. De scripts die een spel starten zijn beveiligd met `gpuwacht.py`.

Alles wat bij een dier hoort staat in het profiel. Een nieuw dier krijgt een nieuw profiel, geen nieuwe scripts.
