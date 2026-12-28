# Fase 3A · huidstudie van kop en slurf

**Status: tussenstand.** De drie varianten zijn af en bewaard. 11 van de 30 eindbeelden zijn klaar; de andere 19 worden op een pc met videokaart gemaakt. De vergelijking en het oordeel volgen daarna. Zie [overdracht](overdracht.md) voor de resterende stappen.

Basis: v007, ongewijzigd. Bestanden: `mammoth-v008-huid-A.blend`, `-B.blend`, `-C.blend` en `huidkaart-v008.exr`. Die blijven lokaal. Alle vormen en texturen zijn zelf gemaakt. Blender 5.3.1, Cycles.

## Drie varianten

| Variant | Aanpak |
|---|---|
| A procedureel | v007-vorm met ruis en Voronoi op meerdere schalen, richting en domeinvervorming, bump en ruwheid in het materiaal |
| B anatomisch | oude slurfgolven gladgestreken (hooguit 5,6 mm verplaatst), daarna een rimpelveld dat per plek richting, breedte en diepte volgt; echte verplaatsing plus bump |
| C hybride | vorm van B, fijne structuur van A, met maskers per gebied voor kleur, ruwheid, holten, stof, slijtage en lichte doorschijning |

**Het rimpelveld.** Elk huidpunt krijgt een golf met een eigen richting en breedte. Buren stemmen hun golf op elkaar af. Waar dat niet precies past, ontstaat vanzelf een vertakking, zoals bij echte plooien. Het resultaat staat in een 8K-kaart met hoogte, plooidiepte en bolling (0,43 mm per pixel). Alles wat kleiner is, zoals papillen, rekent het materiaal uit in rustcoördinaten in millimeters.

## Schaal

| Plek | Rimpelbreedte | Diepte |
|---|---|---|
| Slurf | 8–27 mm, mediaan 12,9 | mediaan 1,9, tot 4,5 mm |
| Rond het oog | 5,8–8,9 mm | tot 1,9 mm |
| Wang | 13–22 mm | tot 2,9 mm |
| Voorhoofd | 11–18 mm | 0,4–1,1 mm |
| Slagtandkas | 12,5–23 mm | tot 2,5 mm |
| Ooraanzet | 10–15 mm | 0,2–0,6 mm |
| Papillen | 0,8–1,5 mm | 0,1–0,2 mm |

De rug van de slurf heeft 114 rimpels over 2,10 m.

## Onderbouwing

**Analogie met levende dieren**
- Afrikaanse olifanten hebben plooien op centimeterschaal en daarnaast een fijn netwerk van scheurtjes van ongeveer 0,1 mm. Bij Aziatische olifanten zijn op het voorhoofd wel papillen gevonden, maar niet dat netwerk ([Martins e.a. 2018](https://doi.org/10.1038/s41467-018-06257-3); alleen samenvatting en figuurbijschrift gelezen).
- Slurfrimpels op de rug: Aziatisch ongeveer 126 ± 25, Afrikaans 83 ± 13 ([Schulz e.a. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11461087/); via een zoeksamenvatting, niet zelf in het artikel nagelezen).
- De rug van de slurf rekt meer dan de onderkant, met grovere plooien boven en fijnere rimpels onder (Schulz e.a. 2022, PNAS, "Skin wrinkles and folds enable asymmetric stretch in the elephant trunk").
- De hoornlaag is aan de basis van de slurf het dikst, ongeveer 2 mm (bioRxiv 2023.08.11.553031).
- Waargenomen op foto's van levende olifanten op Wikimedia Commons, bekeken en niet gebruikt als textuur: ringen rond het oog, evenwijdige plooien bij de slurfbasis, staande plooien bij de slaap, een gladder voorhoofd en lensvormige kussentjes met Y-splitsingen.

**Fossiel bewijs**: museumopgaven noemen voor mammoethuid ongeveer 27–30 mm dikte (via een zoeksamenvatting). Rimpelpatronen van de levende kop zijn hiermee niet bewezen.

**Eigen ontwerpkeuzes**: de mammoet staat dichter bij de Aziatische olifant, dus geen scheurnetwerk dat op droge modder lijkt. Dieptes per gebied, kleur, stof en slijtage zijn gekozen, niet gemeten.

## Beweegt het detail mee?

Ja, in de meting. Bij het buigen van de slurf verplaatst de huid tot 2.036 mm en bij het sluiten van het oog tot 25 mm. Het patroon verschuift daarbij 0,0 mm over de huid, in alle drie de varianten. De huid rekt in de slurfbocht voor 98% van de punten tussen 0,79 en 1,53 keer. De beelden van deze houdingen zijn nog niet gemaakt. Zie [beweging.json](beweging.json).

## Verbeterrondes

Beide toegestane rondes zijn gebruikt. Kolommen A, B, C; rijen kop, oog, slurf, macro.

- [Eerste versie](ronde0.jpg): A leek op reptiel of steen, B en C op een te regelmatige vingerafdruk.
- [Na ronde 1](ronde1.jpg): oog en macro beter, slurf te chaotisch met een ruitpatroon.
- Ronde 2: lange vertakkende slurfringen, natuurlijker ooggebied, gladde strook bij de slagtandkas hersteld.

## Bekende beperkingen

Het oor is vrij glad, de poriën hebben nog geen borstelharen, het oog is een eenvoudige bol zonder hoornvlies en het lijf buiten kop en slurf heeft alleen een simpel materiaal. A volgt de anatomie niet.

## Metingen tot nu toe

Intel Core 7 150U, 32 GB, alleen processor, 960 px breed, 40 samples, pixelmaat 1,25.

| Beeld | A | B | C |
|---|---|---|---|
| Slurf | 238 s*, 3.1 GB | 183 s, 4.8 GB | 383 s, 4.9 GB |
| Oog en wang | 300 s, 3.5 GB | 221 s, 5.5 GB | 304 s, 5.6 GB |
| Hele kop | 181 s, 1.7 GB | 154 s, 2.7 GB | 283 s, 2.7 GB |
| Macro | 294 s, 7.7 GB | 215 s, 11.9 GB | nog te doen |

\* Verstoord door andere controles tegelijk. Tijden van processor en videokaart zijn niet onderling te vergelijken.

## Opnieuw opbouwen

Vanuit de projectmap, met v007 in `models/local`. `cache/` staat niet op GitHub.

```
blender -b models/local/mammoth-v007-vervormtest.blend --python-exit-code 1 -P tools/huidstudie/basis.py -- cache/basis.npz
blender -b --factory-startup --python-exit-code 1 -P tools/huidstudie/velden.py -- cache/basis.npz cache/velden.npz
blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/huidstudie/kaart.py -- cache/velden.npz cache/huidkaart.exr
blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/huidstudie/studie.py -- C UIT.blend cache/velden.npz cache/huidkaart.exr
```
