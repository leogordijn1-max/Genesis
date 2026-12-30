# Fase 8A.5: een slurf die voelt, grijpt en meegeeft

De slurf wordt niet meer alleen gestuurd, hij wordt per beeld uitgerekend. Hij heeft gewicht en spierkracht, vindt zelf een weg naar een doel, ligt echt op de grond en pakt iets pas vast als vinger en duim het raken. Dezelfde rekenregels draaien in Blender en in Unreal. Fase 8A is niet gewijzigd; alles staat in een eigen dier `MammoetSlurf` en een eigen level `L_MammothTrunkLab`.

![Links fase 8A, rechts fase 8A.5, dezelfde stuurwaarden](vergelijking.jpg)

## Zelf proberen

```
python tools/unreal/slurflab.py speel
```

Dubbelklikken op [speel_slurf.cmd](../../tools/unreal/speel_slurf.cmd) doet hetzelfde.

| Toets | Doet |
|---|---|
| N / B | volgende of vorige proef |
| Enter, K, T | opnieuw, pauze, vertraagd |
| X | zelf sturen aan of uit |
| pijltjes, PageUp, PageDown | doel van de slurfpunt verplaatsen |
| O / I | vinger en duim open of dicht |
| U / J / Y | oprollen, punt draaien, ontspannen of strak |
| C / G | camera van de proef of zelf rondlopen, vacht aan of uit |

De stenen onder tak en stam zijn decor: de slurf botst er niet tegen. De eerste seconden zijn voorwerpen grijs, omdat Unreal dan nog stoffen laadt. De speelstand is gestart en in beeld bekeken met nagebootste invoer. Met een echt toetsenbord is hij nog niet geprobeerd.

## Wat er mis was in 8A

| Klacht | Oorzaak | Soort |
|---|---|---|
| Vinger en duim konden niets vastpakken | het hele grijppunt hing aan een bot | rig |
| Huid bij de vinger rekte tot 2,8 keer | harde grens tussen vinger- en handgewichten | gewichten |
| Slurf vouwde door zichzelf bij oprollen | de krul kende geen dikte | besturing |
| Punt 64 mm door de vloer als het hoofd zakt | geen contact | besturing |
| Beweging voelde als een animatiecurve | geen gewicht, geen vertraging | besturing |

Vorm, net, UV en overdracht naar Unreal waren goed en zijn gebleven. Er zijn alleen vijf botten bij gekomen: drie voor de vinger, twee voor de duim.

## Waar het op rust

| Bewijs | Gebruikt voor |
|---|---|
| **Mammoet** | de slurfpunt van Yuka, ongeveer 102 cm slurf bewaard, met twee vingervormige uitsteeksels en een huidverbreding boven de punt (Plotnikov 2015, gelezen via een artikel van National Geographic). Maten van de vingers staan daar niet bij |
| **Olifant, gemeten** | rek begint bij de punt en blijft meestal onder 25%, rugzijde rekt meer ([Schulz e.a. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9351381/)); de basis volgt ongeveer 0,2 s later dan de punt ([Schulz e.a., SICB](https://sicb.org/?p=38568)); de slurf maakt een tijdelijk gewricht en drukt van boven op kleine dingen ([Wu e.a. 2018](https://par.nsf.gov/servlets/purl/10105018)); hoe zwaarder de last, hoe verder de slurf eromheen gaat ([Schulz e.a. 2023](https://par.nsf.gov/servlets/purl/10459087)) |
| **Olifant, alleen samenvatting gelezen** | bewegen in bouwstenen die samen een kromme maken (Dagenais e.a. 2021) |
| **Eigen keuze** | lengte en dikte van vinger en duim, stijfheid en demping, hoeveel de slurf naslingert |

Een Afrikaanse olifant heeft twee vingers, een Aziatische een. De mammoet had er twee, met een andere vorm. Of hij ermee kneep zoals een Afrikaanse olifant is niet bekend. Dat is hier een aanname.

## Welke techniek

Dezelfde keten, hetzelfde doelpad, dezelfde slagtanden en grond. "Bocht" 1,0 betekent dat de binnenkant van de slurf zichzelf raakt; daarboven is de stand onmogelijk. Proef 17 volgt een reeks doelen, ook langs de slagtanden.

| Aanpak | Scherpste bocht | Diepst door iets heen | Afstand tot doel |
|---|---|---|---|
| FABRIK | 3,97 | 0 mm | 0 mm |
| Touw met gewicht (PBD) | 2,41 | 246 mm | 0 mm |
| Spline met vaste lengte | 3,75 | 38 mm | 0 mm |
| **Eigen kern** | **0,71** | **0 mm** | 18 mm terwijl het doel beweegt |

De eerste drie halen het doel altijd, ook als dat een geknakte slurf kost. FK in 8A geeft wel mooie krommen, maar kent geen doel en geen contact. De eerste drie zijn hier eenvoudig nagebouwd en niet verder afgeregeld; het zijn dus geen cijfers van de Unreal-versies.

De gekozen kern combineert vijf dingen: een spierstand per stuk (FK, S-vorm, oprollen), een virtuele slurf zonder traagheid die de weg naar het doel zoekt, een draaivrij assenstelsel met torsie als aparte knop, een PBD-stap met gewicht en demping, en contact met de gemeten dikte van de huid. Volume blijft behouden doordat elk stuk dunner wordt als het rekt en dikker als het krimpt.

## De achttien proeven

![Een beeld uit elke proef, 01 linksboven tot 18 rechtsonder](proeven.jpg)

Gemeten op de vervormde huid over de hele proef: grond en voorwerpen in elk beeld, slagtanden, lijf en de slurf zelf in elk derde beeld. Nergens gaat de slurf door een slagtand. "Paren" zijn huidvlakken die elkaar raken of kruisen.

| Proef | Door grond, tand of voorwerp | Slurf tegen zichzelf |
|---|---|---|
| 01 ontspannen, 03 hoofd omhoog, 04 S-vorm, 05 zijwaarts met torsie | niets | niets |
| 02 hoofd omlaag, slurf op de grond | vloer 12,7 mm, 0,6 s bij het neerkomen | niets |
| 06 oprollen | niets | 55 paren |
| 07 alleen de punt | niets | 90 paren |
| 08 vinger en duim apart | niets | 99 paren: vinger raakt duim |
| 09 zoeken over de grond | niets | 31 paren |
| 10 takje pakken | takje 6,0 mm in de huid | 44 paren |
| 11 loslaten | vrucht 7,9 mm in de huid | 44 paren |
| 12 om een tak wikkelen | tak 2,6 mm in de huid | 34 paren |
| 13 naar de mond | takje 6,0 mm in de huid | 44 paren |
| 14 over een stam reiken | niets | 34 paren |
| 15 punt stil bij bewegend hoofd | niets; punt wijkt meestal 0,7 mm af | 31 paren |
| 16 helling | niets | 31 paren |
| 17 reeks doelen | 4 paren tegen het lijf, rond 3,8 s, ongeveer 0,8 s lang | 31 paren |
| 18 alles samen | takje 4,0 mm in de huid | 44 paren |

- Een vast voorwerp zit 3 tot 8 mm in de huid. Dat is indrukken: de vingertop is zacht, maar de huid deukt in het model niet in.
- Volume van de slurf blijft tussen 93 en 120%. In proef 13 loopt het in de strakste krul op tot 131%.
- De vingers rekken in deze proeven tot 1,81 keer. In dezelfde beweging als in 8A is het 2,19, was 2,93. Plaatselijk rekt slurfhuid tot 3,3 keer waar een plooi van de ruststand wordt gladgetrokken.
- Een voorwerp hecht pas als twee kanten het raken. Het wordt daarna nergens naartoe getrokken.
- Unreal en Python geven gemiddeld 0,02 tot 0,23 mm verschil, hooguit 6,3 mm, en pakken op hetzelfde beeld.

## Prestaties

RTX 4070 SUPER, Ryzen 5 7600X, venster 1920×1080, ULTRA met 400.000 haren, proef 18. Gemiddelde fps / 1% laagste.

| | 8A | 8A.5 dichtbij | midden | ver |
|---|---|---|---|---|
| Slurf van dichtbij, met vacht | 128 / 105 | 128 / 103 | | |
| Hele dier, met vacht | 106 / 88 | 106 / 90 | 106 | 106 |
| Slurf van dichtbij, kaal | 218 | 163 | | |
| Rekentijd op de processor | 1,5 ms | 8,0 ms | 6,8 ms | 5,4 ms |
| 4 dieren, kaal | 216 | | 128 | 148 |
| 8 dieren, kaal | 202 | | 81 | 98 |

Met vacht is de videokaart de rem en merk je de slurf niet. Zonder vacht of met meer dieren wel: rekenwerk van de rig en het contact kost dichtbij ongeveer 6,5 ms. Videogeheugen 3,2 tot 3,9 GB, werkgeheugen 6,3 tot 7,2 GB, geen haperingen. Ruwe cijfers: [prestatie.json](prestatie.json). Metingen op de huid: [metingen.json](metingen.json).

De standen midden en ver rekenen minder rondes. Alle standen pakken alles op, maar in "ver" schokt de slurf zichtbaar en kan hij tot 15 mm in een slagtand komen. Hij wisselt daarom pas op 9 en 20 meter.

## Wat niet werkte

| Poging | Waarom niet |
|---|---|
| Doel trekt aan een opgerolde punt | de slurf vouwt dubbel; eerst uitrollen vanaf de punt, dan reiken |
| Uitrollen met een vaste boog | de punt zwiept 1,1 m door de lucht of duwt tegen het obstakel |
| Terugkoppeling op de echte, trage slurf | slingert; een virtuele slurf zonder traagheid lost dat op |
| Torsie automatisch laten meezoeken | punt- en richtingsdoel draaien elkaar eindeloos rond |
| Punt optillen met een traag gemiddelde | toppen zakten 27 mm door de vloer; nu exact per beeld |
| Voorwerp naar het midden van de greep trekken | het springt zichtbaar vast |
| Tak tegelijk als obstakel en als last | de slurf duwt zijn eigen houvast weg |
| Loslaten met ingedrukte slurf | hij schiet weg |
| Afstand meten met de rekenvormen | zei "raakt" terwijl de huid nog 45 mm weg was; meten op de huid zelf |
| Losse haren boven de kale vinger | hingen aan een lok 30 cm hoger en bleven zweven; nu teruggezet |
| Blender-actie met alleen de eigen kanalen | na wisselen bleef het hoofd in de vorige stand staan en brak de slurfbasis; zat al in 8A, nu krijgt elke actie alle kanalen |
| Tak en stam zonder steun | de slurf klopte, maar het voorwerp hing in de lucht; nu liggen ze op stenen |

## Wat blijft liggen

1. **Recht de borst in gestuurd.** Het oude 8A-commando "naar de mond" draait de slurf blind 235 graden naar achteren. Contact houdt dat maar deels tegen: 239 paren tegen het lijf, in 8A 273. Via een doel, zoals in proef 13, gaat het goed. Hetzelfde geldt voor een krul recht de vloer in: op een dunne staart gaat die tot een halve seconde door de grond.
2. **Neerkomen op de grond** gaat 13 mm door de vloer als het hoofd snel zakt.
3. **Strak oprollen** laat huidplooien elkaar raken. Onder vacht zie je het niet, kaal van dichtbij wel.
4. **De huid deukt niet in** waar een voorwerp of de grond drukt. De slurf wordt als geheel platter, meer niet.
5. **De slurf voelt niet dat het dier loopt.** Vertraging komt van beweging binnen het lichaam. Voor de loopcyclus moet snelheid van het dier erbij.
6. **Vacht op een sterk gebogen slurf** wordt aan de buitenkant dun en vlekkerig.
7. **Rekentijd.** Meer dan ongeveer vier dieren tegelijk vraagt om C++ in plaats van een Control Rig. Daarvoor is een compiler nodig die hier niet staat.

## In Blender

`models/local/mammoet-rig-v002.blend` bevat de rig met vingerbotten, de proeven van 8A en de achttien nieuwe. Een proef afspelen: kies op `skelet` de actie `12_wikkelen` en op `slurf_opname` de actie `slurf_12_wikkelen`. De eigenschap `slurf_opname` op het skelet schakelt tussen de berekende slurf (1) en de gewone besturing (0). Voorwerpen staan niet in dit bestand. Versie v001 is niet gewijzigd.

## Opnieuw maken

De volgorde en de losse onderdelen staan in [docs/genesis/README.md](../genesis/README.md#slurf-of-grijpstaart). De kern weet niets van mammoeten: `slurf_keten.py` maakt een staart of tentakel uit alleen punten en stralen. De getallen van dit dier staan in `tools/rig/profielen/mammoet.py`. Films staan lokaal in `renders/fase8a5`.
