# Fase 1 · organisch basismodel van de mammoet

Kleimodel zonder vacht, huidtextuur of definitieve materialen. Alle geometrie komt uit de scripts in [tools/mammoet](../../tools/mammoet), zonder basemesh of download. De .blend-bestanden staan lokaal in models/local.

![Overzicht](overzicht.jpg)

## Vergelijking met de referentie

![Referentie en model](vergelijking.jpg)

Boven blad 01, daaronder hetzelfde aanzicht van het model in de loopstand van de referentie, en het verschil: grijs is gelijk, oranje alleen referentie, blauw alleen model.

| Meting (v004) | Waarde | Doel |
|---|---|---|
| Schouderhoogte | 3,197 m | 3,20 m |
| Bekken / schouder | 0,84 | circa 0,85 |
| Buik / schouder | 0,30 | circa 0,30 |
| Grootste rompbreedte met oren | 1,82 m | blad 01: circa 1,84 m |
| Open of dubbele randen | 0 | 0 |
| Voeten op de grond | 4 van 4 | 4 |
| Kleinste vrije ruimte slagtand tot huid, voorbij de kas | 6,8 cm | meer dan 3 cm |
| Overlap silhouet zijkant | 92,3% | geen vaste grens |
| Overlap silhouet voorkant | 87,6% | geen vaste grens |

Alle meetwaarden staan in [maten.json](maten.json). Meer beelden: [details](details.jpg), [silhouetten](silhouetten.jpg), [losse volumes van 1A](fase1a.jpg), [versies naast elkaar](versies.jpg) en de [vormcheck](vormcheck.jpg) (boven v001, onder v004).

De overlap is een hulpmiddel en geen anatomiescore. Het masker mist lichte delen van de slagtanden en telt de grondschaduw mee, en blad 01 is zelf niet precies symmetrisch.

## Werkwijze

| Stap | Techniek | Waarom |
|---|---|---|
| Meten | Coördinaten aflezen uit blad 01, 450 beeldpunten = 3,20 m. Alles staat in [maten.py](../../tools/mammoet/maten.py). | Eén plek voor alle verhoudingen. Je past een getal aan en bouwt opnieuw. |
| 1A Constructie | 22 gewrichtspunten (links en rechts apart als empties), staven ertussen en losse volumes per lichaamsdeel. | Eerst massa en scharnierpunten. Een fout in verhouding is hier goedkoop. |
| 1B Romp en poten | *Loft*: doorsneden langs een as, zoals spanten van een schip. Boven iets puntiger (wervelkam), onder voller (buik). | Volgt de gemeten rug- en buiklijn precies en blijft toch rond. |
| 1B Spieren en bot | Ellipsoïden voor schouderblad, triceps, delta, bil, knieschijf, elleboog, jukboog en kauwspier. | Geven gewicht en leesbare herkenningspunten onder de huid. |
| 1B Overgangen | Afstandsvelden met een *smooth minimum*. De breedte k verschilt per aansluiting. | Dit voorkomt het effect van samengevoegde bollen. De oksel krijgt k = 8, het bekken bij de rug k = 35 (beeldpunten). |
| 1B Mesh | OpenVDB maakt vierhoeken, daarna worden de punten verdeeld en exact op de vorm teruggelegd. | Gelijkmatig oppervlak, vergelijkbaar met Voxel Remesh. |
| 1B Plooien | Verplaatsing langs de normaal: slurfringen, pols, enkel, nek, oksel en lies. | Alleen grote plooien. Fijne huid hoort bij een latere fase. |
| Slagtanden en ogen | Aparte objecten. De slagtand is een geveegde ring zonder verdraaiing, met een kas in de bovenkaak. | Ivoor en oog krijgen later eigen materiaal en bewegen los. |

## Wat elke ronde verbeterde

| Versie | Gezien | Aanpassing |
|---|---|---|
| v001 | Losse volumes, verhoudingen kloppen | Basis voor 1B |
| v002 | Platte schijven op de bil, zak aan de borst, hoekige schouders, overbelicht | Fout in de afstandsberekening aan het romp-uiteinde hersteld, borstspier naar achter, lampen lager |
| v003 | Dij en schouder lopen weg in de flank, knoopoog, parelnagels, richel op het bekken | Smallere overgang bij oksel en lies, amandelvormig oog, vlakke nagels, uiteinden van de poten afgerond |
| v004 | Gewrichten slecht leesbaar, eerste poging te dik, wangkussen stak uit | Elleboog, pols, knie en hiel subtiel toegevoegd, wangkussen verwijderd, groef tussen delta en triceps |

## Keuzes en onzekerheden

- **Stand.** v004 staat neutraal en vrijwel symmetrisch, geschikt voor retopologie en rig. De loopstand van blad 01 is een aparte variant voor de vergelijking.
- **Breedte.** Blad 01 en 03 spreken elkaar tegen (circa 1,84 en 1,62 m). Blad 01 is gevolgd, zoals de bouwgids zegt.
- **Nagels.** Vier per voet is een ontwerpkeuze. De studies zijn hiervoor geen bewijs.
- **Voeten en slagtanden** volgen de studies en zijn fors. Spiervolumes zijn afgeleid van olifanten, niet gemeten aan mammoeten.
- **Topologie.** Dit is een sculptmesh. Voor animatie is retopologie nodig.

## Zelf opnieuw maken

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P tools/mammoet/bouw.py -- models/local/proef.blend --voxel 0.02
& $blender -b models/local/proef.blend --python-exit-code 1 -P tools/mammoet/beeld.py -- reviews/proef --breed 640 --samples 12
& $blender -b models/local/proef.blend --python-exit-code 1 -P tools/mammoet/controle_mesh.py -- reviews/proef/maten.json
```

De huidige scripts maken v001 en v004. De tussenversies v002 en v003 komen van eerdere scriptstanden en zijn alleen als .blend bewaard.

`--fase 1a` maakt de losse volumes, `--stand referentie` de loopstand, `--voxel 0.009` de eindkwaliteit. Een bestaand bestand wordt nooit overschreven.

**Oefening:** open maten.py, maak de schoft in ROMP 10 punten lager, bouw met `--voxel 0.02` en vergelijk het silhouet. Eén getal verandert het hele karakter van het dier.

## Hardware

Intel Core 7 150U, geïntegreerde graphics, 32 GB. De bouw rekent alleen blokken rond het oppervlak uit en slaat volumes over die te ver weg liggen. Dat bracht een proef met maaswijdte 0,016 m van 41 naar 13 seconden. Het eindmodel (0,009 m, 610.000 punten) kostte 44 seconden terwijl er nog een tweede bouw liep. Een render van 1200 beeldpunten breed met 24 samples kostte 9 tot 16 seconden terwijl andere controles meeliepen. Dit zijn losse metingen.
