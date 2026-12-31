# Fase 8C: de mammoet leeft

De mammoet loopt rustiger, zijn poten raken elkaar niet meer en hij kiest zelf wat hij doet: rondkijken, ergens heen lopen, takjes zoeken, oppakken en eten, sneeuw happen, dingen betasten, schrikken en rusten. Er ligt geen vaste volgorde en geen opgenomen animatie onder.

![Hetzelfde moment in drie varianten: links bij 1,3 m/s, rechts bij draaien op de plaats](beelden/abc.jpg)

## Zelf proberen

Dubbelklik op [speel_genesis.cmd](../../tools/unreal/speel_genesis.cmd). Hij begint in de zelfstandige stand. Druk op H en alle tekst is weg.

| Toets | Doet |
|---|---|
| B | zelfstandig of handmatig |
| F | demonstratie: loopt de belangrijkste gedragingen langs |
| W A S D, Q / E | lopen en draaien, opzij; hiermee neemt u het over |
| Shift / Ctrl / spatie | sneller, langzaam, stoppen |
| muis, wiel, C | camera, afstand, andere camera |
| G / V / T / H | vacht, debugbeeld, vertraagd, tekst |
| 1 tot 8 | gedrag voorstellen: eten, onderzoeken, tasten, ruiken, drinken, rusten, oprollen, wandelen |
| K / N / M | wind, geluid maken, meer mammoeten (1, 2, 4, 8) |
| R | terug naar het begin |

De speelstand is gestart en bekeken met nagebootste invoer. Met een echt toetsenbord en een echte muis is hij nog niet geprobeerd. De oude startbestanden doen het nog.

## Rustiger lopen

De klacht was: de voet staat te lang, en schiet dan naar voren. Dat klopte. De voet was te vroeg klaar met afrollen, de enkel hing 0,3 seconde stil en moest daarna de achterstand inhalen.

| Bij 1,3 m/s | A (8B) | B | **C, gekozen** |
|---|---|---|---|
| Hoogste snelheid van de enkel | 8,1 m/s | 6,0 m/s | **5,1 m/s** |
| Hoogste gedeeld door gemiddelde snelheid | 2,03 | | **1,56** |
| Achtervoet in de lucht | 0,64 s | | **0,74 s** |
| Voorvoet in de lucht | 0,57 s | | **0,68 s** |
| Deel van de tijd aan de grond, achter / voor | 68 / 71% | | **63 / 66%** |

C is de standaard omdat de voet daar het rustigst gaat en het langst onderweg is, bij dezelfde loopsnelheid. A en B staan nog in [mammoet_leeft.py](../../tools/rig/profielen/mammoet_leeft.py). A rekent hetzelfde als fase 8B.

Voor de eerste stap verschuift het gewicht nu eerst naar de poten die blijven staan.

## Poten die elkaar niet raken

| Op de vervormde huid, beelden met rakende poten | A (8B) | C |
|---|---|---|
| Draaien op de plaats | 28% | 0% |
| Opzij stappen | 23% achter, 7% voor | 0% |
| Ontspannen lopen | 0,7% | 0% |
| Kleinste ruimte in tien proeven | in elkaar | 6 cm |

Daarnaast 116 ritten met vaste zaden op capsules om de botten. Daar komen zeven ritten een halve centimeter te dicht bij elkaar. De capsules zijn iets dikker dan nodig; op de huid is dat niet als raken teruggevonden, maar niet elke rit is op de huid gemeten. `toets.py leven` bewaakt dit.

## Wat hij uit zichzelf doet

24 toestanden: stilstaan, omgeving bekijken, rondwandelen, bestemming kiezen, plek onderzoeken, grond aftasten, voedsel zoeken, erheen lopen, pakken, naar de mond brengen, kauwen, slurf ontspannen, kijken naar beweging, kijken naar geluid, obstakel ontwijken, keren, waakzaam zijn, tot rust komen, naar een andere plek gaan, rusten, geuren opvangen, sneeuw happen, slurf oprollen en loskomen als hij vastzit.

Honger, dorst, vermoeidheid en nieuwsgierigheid lopen op. Elk gedrag krijgt daaruit een score, min een aftrek als het net gedaan is. Het hoogste wint. Een schrikmoment gaat voor. Hij onthoudt welke plekken hij bekeken heeft en wat niet lukte.

| Aanpak | Oordeel | Waarom |
|---|---|---|
| Toestandsmachine, gedragsboom | niet gebruikt | elk nieuw gedrag vraagt nieuwe verbindingen |
| Zelf ketens zoeken (GOAP) | niet gebruikt | lastig te sturen, en er zijn maar vier of vijf ketens |
| **Behoeften met reeksen stappen** | gekozen | een gedrag is een functie en een regel, en de volgende stap wacht tot de vorige echt klaar is |

De andere vormen zijn afgewogen, niet nagebouwd.

Een takje hecht pas als vinger en duim het allebei raken. Bij de open bek gaat het over naar de kaak.

### Duurproef

Zes dieren met zaden die ik niet bij het afregelen gebruikte, elk 25 minuten, zonder beeld maar met lijf, slurf en gedrag volledig doorgerekend. Samen 150 minuten.

| | Uitkomst |
|---|---|
| Vastgelopen | 2 keer, beide keren kwam hij zelf los |
| Takjes gepakt / daarna gevallen | 54 / 5 |
| Kleinste ruimte tussen de poten | 17,8 cm (capsules zonder vacht) |
| Voet onder de grond | hooguit 8 mm |
| Slurf in de grond, meer dan 3,5 cm | 9 keer, vaak bij boomstammen; ergste 9 cm |
| Slurfpunt sneller dan 3,4 m/s | 13 keer, hooguit 4,8 m/s |
| Slagtand in rots of paal, meer dan 2 cm | 2 keer, ergste 9 cm |
| Verschillende toestanden per dier | 21 of 22 van de 24 |

Vóór de laatste verbeteringen waren het 97 meldingen in 120 minuten, nu 24 in 150 minuten.

## Lijf, kop en huid

![Voet van achteren en over een steen, spieren bergop, oog, takje oppakken en kaak](beelden/details.jpg)

- **Adem:** 6 keer per minuut in rust, 9 bij wandelen, 21 na hard lopen. Dat ritme (in, uit, lange pauze) komt van [een rustende olifant](https://sicb.org/?p=36984).
- **Ogen:** kijken, knipperen (7 tot 9 keer per minuut) en leden die de blik volgen. Knippertempo is een eigen keuze.
- **Kauwen:** 9 tot 15 seconden per takje, naar [metingen aan Aziatische olifanten](https://pmc.ncbi.nlm.nih.gov/articles/PMC5036105/).
- **Spieren** bollen 1,45 keer zo ver op als in 8B.
- **Slurf:** springt niet meer als zijn vorm omklapt. De punt optrekken is begrensd.
- **Wind** in vier sterktes, op het voorste dier.
- **Verschil per dier** uit een zaad: grootte, gang, ritme en karakter. Kleurverschil is berekend maar nog niet zichtbaar.

## Prestaties

RTX 4070 SUPER, Ryzen 5 7600X, 1920×1080, 400.000 haren op het eerste dier, zelfstandig gedrag aan.

| | fps | 1% laagste | Videogeheugen | Werkgeheugen |
|---|---|---|---|---|
| 1 mammoet | 117 | 89 | 3,1 GB | 6,6 GB |
| 1, van dichtbij | 102 | 86 | 3,7 GB | 7,1 GB |
| 1, alleen de kop in beeld | 87 | 74 | 3,9 GB | 7,5 GB |
| 2 mammoeten | 95 | 83 | 3,4 GB | 6,9 GB |
| 4 mammoeten | 80 | 70 | 3,7 GB | 7,2 GB |
| 8 mammoeten | **59** | 51 | 4,4 GB | 7,9 GB |

Een meting duurt 12 seconden en had geen haperingen. Een kortere meting eerder die nacht was 2 tot 10% trager en had er drie, bij vier dieren. Acht dieren haalt de grens van 60 net niet. Fase 8B haalde met een dier 107 fps. Het gedrag kost 0,7 ms per beeld, met acht dieren 2,8 ms. In de metingen met vier en acht hebben de verdere dieren 200.000 haren in plaats van 400.000. Cijfers: [prestatie.json](prestatie.json).

30, 60 en 120 beelden per seconde geven vrijwel dezelfde weg: het bekken verschilt 1 tot 2 cm, bij een noodstop op 30 beelden 6 cm.

## Wat niet werkte

| Poging | Waarom niet |
|---|---|
| Huid tussen de poten laten ontspannen | de meting werd beter, het beeld slechter: kreukels en kartels. Teruggedraaid |
| Wrijving veranderen tegen een zwiepende slurf | maakte geen verschil; de vorm zelf klapte om |
| Alleen de snelheid van de slurfpunt begrenzen | de punt bleef in de vloer steken als hij twee dingen tegelijk raakte. Een bestaande toets ving dat |
| Slurf die in Unreal naast het takje greep | twee rekenkernen gebruikten dezelfde naam voor een variabele. Nu bewaakt voor het bouwen |
| Takje loslaten zodra een vinger even geen contact heeft | viel vlak voor de mond; vasthouden zolang een van de twee klemt |

## Films

Vijftien films op 1920×1080 staan lokaal in `renders/fase8c`: 01 de drie gangvarianten naast elkaar, 02 tot en met 05 lopen, draaien en voetcontact, 06 spieren zonder vacht, 07 slurf, 08 gezicht, 09 adem, 10 zelfstandig, 11 eten, 12 obstakels, 13 vacht en wind, 14 vier mammoeten, 15 presentatie. Van elke film zijn 10 tot 30 losse beelden bekeken, niet elk beeld.

Wat open blijft staat in [OPEN_PUNTEN.md](OPEN_PUNTEN.md).
