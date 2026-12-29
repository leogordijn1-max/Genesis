# Fase 3A · huidstudie van kop en slurf

**Status: klaar voor gezamenlijke beoordeling.** Alle 30 eindbeelden zijn gemaakt en bekeken: 11 op de laptop en 19 op de vaste pc met videokaart. Voorstel: variant C als basis. Een eerlijke snelheidsvergelijking ontbreekt nog. De eerdere stappen staan in de [overdracht](overdracht.md).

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

Ja, in de meting. Bij het buigen van de slurf verplaatst de huid tot 2.036 mm en bij het sluiten van het oog tot 25 mm. Het patroon verschuift daarbij 0,0 mm over de huid, in alle drie de varianten. De huid rekt in de slurfbocht voor 98% van de punten tussen 0,79 en 1,53 keer. De beelden bevestigen dat: zie de houdingen onder Vergelijking. Zie ook [beweging.json](beweging.json).

## Verbeterrondes

Beide toegestane rondes zijn gebruikt. Kolommen A, B, C; rijen kop, oog, slurf, macro.

- [Eerste versie](ronde0.jpg): A leek op reptiel of steen, B en C op een te regelmatige vingerafdruk.
- [Na ronde 1](ronde1.jpg): oog en macro beter, slurf te chaotisch met een ruitpatroon.
- Ronde 2: lange vertakkende slurfringen, natuurlijker ooggebied, gladde strook bij de slagtandkas hersteld.

## Metingen

960 px breed, pixelmaat 1,25, Blender 5.3.1. Alle waarden staan in [meting.json](meting.json).

**Een eerlijke snelheidsvergelijking ontbreekt nog.** Elf materiaalbeelden komen van de processor in de laptop en één (C macro) van de videokaart. De twaalf extra beelden van `--tijdmeting` zijn bewust overgeslagen. Vergelijk de tijden uit de eerste tabel dus niet met die uit de tweede, en trek geen conclusie over hoeveel sneller de vaste pc is.

### Materiaal, 40 samples

Intel Core 7 150U, 32 GB, alleen processor. Tijd en piek van het werkgeheugen.

| Beeld | A | B | C |
|---|---|---|---|
| Slurf | 238 s*, 3,1 GB | 183 s, 4,8 GB | 383 s, 4,9 GB |
| Oog en wang | 300 s, 3,5 GB | 221 s, 5,5 GB | 304 s, 5,6 GB |
| Hele kop | 181 s, 1,7 GB | 154 s, 2,7 GB | 283 s, 2,7 GB |
| Macro | 294 s, 7,7 GB | 215 s, 11,9 GB | videokaart: 14,8 s, 9,6 GB |

\* Verstoord door andere controles tegelijk.

### Houdingen en klei, 24 samples

NVIDIA RTX 4070 SUPER 12 GB via OptiX, driver 610.88. Rendertijd en piek van het videogeheugen. Eén meting per beeld.

| Beeld | A | B | C |
|---|---|---|---|
| Gebogen slurf | 3,5 s, 1,9 GB | 4,6 s, 2,5 GB | 4,8 s, 3,3 GB |
| Gesloten oog | 4,7 s, 2,9 GB | 6,9 s, 4,2 GB | 7,5 s, 4,9 GB |
| Kop, klei | 3,8 s, 2,8 GB | 4,8 s, 3,3 GB | 4,9 s, 3,5 GB |
| Oog en wang, klei | 4,6 s, 3,1 GB | 7,0 s, 3,8 GB | 6,9 s, 4,7 GB |
| Slurf, klei | 4,5 s, 3,4 GB | 6,2 s, 4,4 GB | 6,4 s, 4,4 GB |
| Macro, klei | 7,1 s, 4,6 GB | 11,7 s, 7,5 GB | 11,8 s, 7,5 GB |

Het videogeheugen is van de hele kaart, inclusief ongeveer 1,1 GB voor Windows en andere programma's. De hoogste piek was 7,9 GB van 12 GB, bij C macro. Geen enkel beeld hoefde naar de processor.

**Past C macro bij A en B?** Ja. C is in de macro gemiddeld 6% donkerder dan B. In het slurfbeeld, dat voor beide van de processor komt, is dat ook 6%. Het verschil hoort dus bij het materiaal en niet bij het apparaat.

## Vergelijking

Kolommen steeds A, B, C.

![Materiaal: kop, oog en wang, slurf, macro](materiaal.jpg)

![Klei: dezelfde vier uitsneden zonder kleur](klei.jpg)

![Gebogen slurf en gesloten oog](houdingen.jpg)

Alle 30 beelden zijn bekeken, op de bladen of los.

| | A procedureel | B anatomisch | C hybride |
|---|---|---|---|
| Fotorealisme | Zwak. Van dichtbij lijkt het op gekreukt doek of steen. | Goed van vorm, maar egaal van kleur; doet aan leer of klei denken. | Het best. Kleur, donkere holten en fijne lijntjes maken het huid. |
| Anatomie | Ontbreekt. Dezelfde golfjes lopen door over wang, slurf en ooglid. | Ringen op de slurf, kringen om het oog, staande plooien op de wang. | Gelijk aan B, met een roziger slurfpunt. |
| Detail in de macro | Alleen korrel en kreukels | Plooien en papillen | Plooien, papillen, fijne lijnen en poriën |
| Houdingen | Detail beweegt mee | Detail beweegt mee, leesbare ringen in de bocht | Gelijk aan B |
| Ander dier | Direct bruikbaar, geen kaart nodig | Rimpelveld opnieuw instellen en berekenen | Als B; de materiaallaag kan mee |
| Rekenkosten | Laagste geheugen | Meer geheugen door echte verplaatsing | Als B; op de laptop de langzaamste van de drie |

Het kleiblad laat zien waar het verschil zit: B en C hebben bijna dezelfde vorm. De winst van C op B komt dus vrijwel helemaal uit het materiaal.

## Aanbeveling

**C als productiebasis**, onder voorbehoud van de gezamenlijke beoordeling. C heeft de anatomie van B en ziet er van dichtbij het minst als kunststof uit. B is handig om vorm te beoordelen zonder kleur. A is geschikt voor huid die ver weg of onder vacht zit, maar niet voor een close-up van de kop.

## Resterende fouten

Niet aangepast, want beide verbeterrondes zijn gebruikt. Geldt voor B en C, tenzij anders vermeld.

1. **Harde overgang op het voorhoofd.** De slurfrimpels beginnen op één vrijwel rechte lijn. In de hele kop is dat de opvallendste fout.
2. **Ruitjes naast het oog en op de wang.** Twee rimpelrichtingen kruisen daar te regelmatig, als arcering.
3. **Gladde kraag om de slagtand.** De rimpels stoppen abrupt en de rand oogt als een rubberen ring.
4. **Kartelrand langs plooien in de macro.** Kleine tandjes op de scherpste randen. Vermoedelijk de resolutie van de kaart of de verplaatsing; de oorzaak is niet onderzocht.
5. **Knoop van plooien halverwege de slurf.** Rimpels lopen daar in elkaar vast, ook zichtbaar in de hele kop.
6. **Bocht zonder samendrukking.** De rimpels schuiven netjes mee, maar worden aan de binnenkant niet dieper en aan de buitenkant niet vlakker.
7. **Vlekken op het lijf** (alle varianten) zijn te groot en wolkig. In C heeft het oor roze vlekken die toevallig ogen.
8. **De macro in klei** is zo licht dat klein reliëf wegvalt. Dat is een zwakte van het testbeeld, niet van het model.

Verder: het oor is vrij glad, de poriën hebben nog geen borstelharen, het oog is een eenvoudige bol zonder hoornvlies en het lijf buiten kop en slurf heeft alleen een simpel materiaal.

## Oefening: huid voor je eigen fantasiedier

1. Teken je dier van opzij. Zet pijlen op de plekken die buigen: nek, elleboog, ooglid, staart.
2. Trek rimpels **dwars op** elke buigrichting. Een slurf buigt in de lengte, dus de ringen lopen eromheen.
3. Schrijf per plek een breedte en diepte in millimeters op. Begin met de tabel onder Schaal en pas die aan op de grootte van jouw dier.
4. Kies één plek van ongeveer 30 cm. Maak daar eerst alleen de grote plooien, in grijze klei en met laag zijlicht.
5. Voeg pas daarna korrel toe, en als laatste kleur: donkerder in de holten, lichter op de randen.

**Zo beoordeel je het zelf:** zet de kleur uit. Kun je nog zien waar het dier buigt? Dan klopt de anatomie. Zo niet, dan verstopt kleur een vormprobleem. Kijk ook op postzegelformaat: zie je daar een rechte rand of een herhalend patroon, dan ziet een ander dat ook.

## Opnieuw opbouwen

Vanuit de projectmap, met v007 in `models/local`. `cache/` staat niet op GitHub.

```
blender -b models/local/mammoth-v007-vervormtest.blend --python-exit-code 1 -P tools/huidstudie/basis.py -- cache/basis.npz
blender -b --factory-startup --python-exit-code 1 -P tools/huidstudie/velden.py -- cache/basis.npz cache/velden.npz
blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/huidstudie/kaart.py -- cache/velden.npz cache/huidkaart.exr
blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/huidstudie/studie.py -- C UIT.blend cache/velden.npz cache/huidkaart.exr
```
