---
name: nieuwe-omgeving
description: Een nieuwe wereld opzetten met een eigen profiel, zonder de bestaande wereld te veranderen
disable-model-invocation: true
---

Lees docs/genesis/profielen.md, het deel over werelden. Zoek met `python tools/genesis/zoek.py wereld terrein licht`.

## Kiezen

1. Stel vast: plek, seizoen, tijd van de dag, welk wezen en welk gevoel. Wat heeft de wereld nodig dat er niet is? Bodem is nu sneeuw op leem en alle begroeiing is dor. Bomen, blad, zand en open water met golven bestaan niet.
2. Lijkt de wereld op een bestaande, erf dan en noem alleen verschillen, zoals `wereld/profielen/mammoetsteppe_winter.py`. Anders een nieuw bestand met de verplichte namen uit profielen.md.
3. Maak ook het bestand in `tools/genesis/profielen/werelden`, met de betekenis per laag.

## Opbouwen

Werk in kleine beelden van 640 tot 960 breed, met `--fijn .03` en `--dier geen` of een lichte vacht. Volgorde: grote vormen en horizon, licht, voorgrond, begroeiing, weer. Leg de camera vast voor je vergelijkt en verander per proef een ding.

Zet het wezen erin met `--dier BESTAND --wezen NAAM`, of `--wezen auto` als het nog geen `STAND` heeft. Laat de zichtlijn naar de voeten vrij.

## Controle

- Verandert een berekening met tussenopslag, hoog dan `VERSIE` in die module op.
- Staan de voeten in de sneeuw en niet erboven? Meet het. `wereld/controle.py` kent alleen de voeten van de mammoet; meet een ander wezen met een straal omlaag per zool.
- Eindbeeld: eerst het .blend bewaren, dan `wereld/render.py`. Volle vacht alleen samen met `--kijkdier`. Nooit twee zware taken tegelijk.
- Beoordeel licht pas met de volle vacht.
