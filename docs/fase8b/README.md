# Fase 8B: de mammoet loopt

De mammoet loopt zelf. Er is geen vaste animatie: elk beeld rekent een kern uit waar elke voet heen moet, hoe het lijf daarboven hangt en wat er daarna nog nabeweegt. Voeten staan vast in de wereld en zoeken een plek tussen stenen, op hellingen en achter een boomstam. Dezelfde rekenregels draaien in Python, Blender en Unreal.

![Beelden uit de presentatie](presentatie.jpg)

## Zelf proberen

Dubbelklik op [speel_mammoet.cmd](../../tools/unreal/speel_mammoet.cmd), of:

```
python tools/unreal/looplab.py speel
```

| Toets | Doet |
|---|---|
| W A S D | lopen en draaien |
| Q / E | opzij stappen |
| Shift / Ctrl / spatie | snel, langzaam, noodstop |
| muis, wiel, C | camera draaien, afstand, andere camera of vrij rondvliegen |
| F | automatisch testtraject |
| G / V / T / H | vacht, debugbeeld, vertraagd, tekst |
| 0 tot 3 | kwaliteit van de slurf: 0 kiest zelf op afstand |
| R | terug naar het begin |
| pijltjes, PageUp, PageDown, O I U Y | de slurf, los van het lopen |

De speelstand is gestart en in beeld bekeken met nagebootste invoer. Met een echt toetsenbord en een echte muis is hij nog niet geprobeerd.

![Debugbeeld: zwaartepunt, steunvlak, belasting per poot, geplande voetplek](debug.jpg)

Geel is het zwaartepunt met zijn plek op de grond en de looprichting. Groen staat, grijs is in de lucht, blauw is waar die voet heen gaat. De oranje balk is het deel van het gewicht op die poot. Dat is een schatting uit de stand van de voeten, geen krachtmeting.

## Waar het op rust

Er is geen gemeten gang van een wolharige mammoet. De gang is die van olifanten, omgerekend naar dit dier.

| | Wat | Gebruikt voor |
|---|---|---|
| **Mammoet** | gewicht en schofthoogte van Europese stieren ([Larramendi 2016](https://doi.org/10.4202/app.00136.2014)) | 3,20 m en 6200 kg |
| **Olifant, gemeten** | ruim 2400 passen van 0,4 tot 6,8 m/s ([Hutchinson e.a. 2006](https://doi.org/10.1242/jeb.02443)) | staplengte, tempo, steunduur, volgorde van de voeten |
| **Olifant, gemeten** | hoeken van elleboog, pols, knie en enkel ([Ren e.a. 2008](https://doi.org/10.1242/jeb.018820)) | hoe de poten buigen en afrollen |
| **Olifant, gemeten** | krachtplaten, 0,4 tot 5,0 m/s ([Genin e.a. 2010](https://doi.org/10.1242/jeb.035436)) | hoe ver het lijf op en neer gaat, lengte van de steun |
| **Olifant, alleen samenvatting gelezen** | kracht per poot ([Ren e.a. 2010](https://doi.org/10.1073/pnas.0911396107)), voetkussen ([Weissengruber e.a. 2006](https://pmc.ncbi.nlm.nih.gov/articles/PMC2048995/)) | 58% van het gewicht voor, zacht kussen |
| **Reconstructie** | tempo 9% hoger en pas 8% korter dan de formule voor olifanten | deze poten zouden anders overstrekken |
| **Eigen keuze** | achteruit, opzij, op de plaats draaien, hellingen, sneeuw, optrekken en remmen, dikte van de spierbolling, hoeveel buik, oren en staart naslingeren | daar vond ik geen metingen van |

| Stand | Snelheid | Pas | Tijd per pas | Voet aan de grond | Olifantformule |
|---|---|---|---|---|---|
| zeer langzaam | 0,40 m/s | 1,23 m | 3,07 s | 79% | 1,89 m, 4,74 s, 86% |
| ontspannen | 0,85 m/s | 2,26 m | 2,65 s | 76% | 2,44 m, 2,88 s, 75% |
| normaal | 1,30 m/s | 2,60 m | 2,00 s | 70% | 2,81 m, 2,18 s, 69% |
| stevig | 2,10 m/s | 3,06 m | 1,46 s | 63% | 3,31 m, 1,59 s, 63% |
| snel | 3,40 m/s | 3,61 m | 1,06 s | 57% | 3,90 m, 1,15 s, 56% |

Bij zeer langzaam lopen wijkt hij af: kortere, vlottere passen dan de formule. De kern laat het tempo daar niet verder zakken. Ook bij 3,4 m/s blijft er altijd een voet aan de grond en galoppeert hij niet; dat past bij olifanten.

## Welke techniek

| Techniek | Oordeel | Waarom |
|---|---|---|
| Vaste animatie of cyclus | niet gebruikt | kent het terrein niet, zie de tabel hieronder |
| Motion Warping, Stride Warping, Distance Matching | niet gebruikt | rekken een bestaande animatie op; die is er niet, en generieke viervoeters wilden we niet |
| Full Body IK | niet gebruikt | twee gewrichten per poot zijn exact uit te rekenen; een zoekende oplosser voegt rekentijd en trillen toe |
| ML Deformer | niet gebruikt | vraagt een grote trainingsset van een spiersimulatie die er niet is |
| **Fasegestuurde gang met vooruitkijkende voetplaatsing** | gekozen | elke voet beslist zelf, op een gedeelde klok uit olifantmetingen |
| **Control Rig uit de rekenkern** | gekozen | dezelfde code als in Python, dus te meten zonder Unreal |
| **Vormsleutels voor spieren, veren voor zachte delen, gidsharen voor vacht** | gekozen | goedkoop en per dier in te stellen |

Alleen de vaste cyclus is echt nagebouwd en gemeten. De andere zijn afgewogen op wat ze nodig hebben, niet uitgeprobeerd.

| Ondergrond | Cyclus zonder terreinkennis: diepst in de grond / zwevend | Deze kern: diepst |
|---|---|---|
| Bergop 15 graden | 475 mm / 591 mm | 0,2 mm |
| Ongelijke grond | 109 mm / 120 mm | 0,6 mm |
| Stenen | 130 mm in een steen | 2,4 mm |

Dit is gemeten in het contactpunt van de voet, met het lijf op de juiste hoogte.

## Hoe een stap werkt

1. De snelheid bepaalt tempo en steunduur. Een voet mag pas los als de andere poten hem kunnen missen.
2. In de lucht zoekt de voet elf plekken af en voelt per plek elf punten van de zool. Vlak, dichtbij en niet te hoog wint. Ligt er iets op de route, dan gaat de voet eroverheen.
3. Op de grond ligt hij vast in de wereld. Hij rolt af over bal en tenen; het kussen drukt in als er gewicht op komt.
4. Bekken en borst volgen uit de voeten en leunen naar de poten die dragen. De schouderbladen draaien mee.
5. Zestien spiervormen bollen op bij belasting en ontspannen in de zwaai.
6. Buik, oren, staart, slurf en vacht voelen snelheid, remmen en draaien.

Per stap zit er een kleine, herhaalbare variatie in: de paslengte verschilt 2 cm, de plek opzij ook.

![Voeten van dichtbij, zonder vacht, op vlakke grond en tussen stenen](voeten.jpg)

## Gemeten op de huid

Van alle 24 proeven, op de vervormde zool en het echte terrein. De voetschuif van het contactpunt is overal 0,0 mm.

| | Meeste proeven | Slechtste |
|---|---|---|
| Zool in de grond, dieper dan | 8 tot 9 mm tijdens het afrollen, onder 1 mm als hij plat staat | 29 mm: een voet midden op een bolle steen |
| Laagste zoolpunt boven de grond (99% van de tijd minder dan) | 11 mm | 33 mm, op stenen; daar heel even 63 mm |
| Huid die onder de voet verschuift | 1 tot 13 mm | 18 mm, bergop 15 graden |
| Volume van het dier | 92 tot 103% | 89%, over heuvels |
| Voeten tegelijk los | hooguit 2 | hooguit 2 |

De huid schuift iets terwijl het contactpunt vast ligt, omdat de poot boven de voet draait en het kussen vervormt.

Unreal tegen Python: op vlakke grond, bij gewoon vooruit lopen, zijn de voeten tot op 0,1 mm gelijk. Op stenen, stam en ongelijke grond kiest Unreal soms een plek een paar centimeter verderop, omdat het net een fractie anders is dan de formule. Bij remmen, bochten en sneeuw komt dat ook voor, tot 12 cm. Het contactpunt schuift ook in Unreal niet.

Bij 30 en 120 beelden per seconde loopt hij dezelfde weg. Het bekken verschilt 1 tot 6 cm van 60 beelden, de slurfpunt meestal evenveel, met een uitschieter van 13 cm bij de boomstam. Bij 30 beelden rekt een poot bij hard remmen tot 5% te ver.

Alle cijfers: [metingen.json](metingen.json).

## Vacht in beweging

Vierduizend gidsharen rekenen mee, de andere 396.000 volgen. Zwaartekracht staat uit, omdat de vacht al hangend is gemaakt; alleen traagheid en luchtweerstand tellen. De haren botsen niet met het lijf.

| Poging | Uitkomst |
|---|---|
| Unreals staafjesmodel (Cosserat) | te slap, ook duizend keer stijver; kale kruin en heup |
| Hoekveren, acht punten per haar | beter, heup nog kaal bij snel lopen |
| **Hoekveren, vier punten, tien rondes** | vacht blijft vol en zwaait na bij remmen |

De simulatie kost 0,1 tot 0,2 ms per beeld; dat valt bijna binnen de meetruis.

## Prestaties

RTX 4070 SUPER, Ryzen 5 7600X, 1920×1080, ULTRA met 400.000 haren. Kwaliteit dichtbij is niet verlaagd.

| | fps | 1% laagste |
|---|---|---|
| Stil | 107 | 74 |
| Normaal lopen, alles aan | 106 | 86 |
| Snel lopen, alles aan | 107 | 85 |
| Schouder van dichtbij | 75 | 65 |
| Zonder vacht | 123 | 103 |
| Van ver, 200.000 haren | 179 | 133 |
| 3 dieren met vacht, van ver | 129 | 96 |
| 4 kale dieren | 127 tot 149 | 95 tot 106 |
| 8 kale dieren | 80 tot 95 | 68 tot 77 |

De videokaart is per beeld 8,7 ms bezig, het rekenwerk van de processor 8,7 ms. Die laatste is de volgende rem. Videogeheugen 3,3 GB, met acht dieren 4,3 GB; werkgeheugen 6,7 tot 8,0 GB. Een hapering in de stilstandproef, verder geen. Ruwe cijfers: [prestatie.json](prestatie.json).

## Wat niet werkte

| Poging | Waarom niet |
|---|---|
| Voet voelt zeven punten | miste een steen onder de schuine rand: 135 mm in de huid. Meten in het contactpunt zag dat niet, meten op de huid wel |
| Verre voetplek zonder straf | poten rekten 11% te ver |
| Een grote Control Rig in een graaf | bouwen duurde meer dan zes minuten en was niet klaar; Unreal controleert bij elke draad de hele graaf. In 49 delen kost het 98 seconden |
| Haarinstellingen zetten via de editorroute | bouwt het dier tijdens het spel opnieuw op; de code stuurde daarna een dood onderdeel aan en het dier schoof stil vooruit. De film stopt nu met een foutmelding |
| Slurfpunt 0,05 s laten vooruitkijken naar de vloer | nog steeds 12,6 mm en de punt trilde; teruggedraaid |
| Het dier verplaatsen met de vlag "teleporteren" | Unreal denkt dan dat de huid stilstaat en smeert hem uit zodra het dier loopt; het oog werd een donkere vlek. Zonder die vlag is hij scherp |
| Sneeuwhelling afleiden uit het net | elk driehoekje zichtbaar; komt nu uit het spoorbeeld |

![Oog tijdens het lopen, voor en na het weghalen van de teleporteervlag](oog.jpg)

## Wat blijft liggen

1. **Slurf door de vloer als het hoofd plots zakt:** nog steeds 13 mm. Twee pogingen hielpen niet. De slurf is verder bit voor bit gelijk aan fase 8A.5; hij voelt nu wel hoe het dier loopt.
2. **Plaatselijke huidrek** bij oksels, elleboog en knie loopt op tot 2,4 keer, en op de slurf tot ruim 4 bij een plots zakkend hoofd. Dat is niet verbeterd. Onder de vacht zie je het niet.
3. **Vacht op een sterk gebogen slurf** is niet verbeterd.
4. **De voetzool vouwt niet om een steen.** Hij blijft een vlak dat kantelt en indrukt.
5. **Spieren zijn vormen, geen simulatie.** Ze bollen hooguit 2 tot 3 cm. Zonder vacht zie je het subtiel, met vacht nauwelijks.
6. **Sneeuw** is beeld: de voet drukt een spoor, maar loopt er niet zwaarder door.
7. **Slurf tegen voorpoten:** bij de boomstam beweegt de punt even snel weg, waarschijnlijk door de knie. Dat is niet verder uitgezocht.
8. **Meer dan ongeveer acht dieren** vraagt C++ in plaats van een Control Rig. Daarvoor is een compiler nodig die hier niet staat.

## In Blender

`models/local/mammoet-rig-v003.blend` heeft zes loopproeven als actie op het object `gang_opname`: zeer langzaam, normaal, snel, afremmen, afbuigen en op de plaats draaien. De spieren lopen in dezelfde actie mee. Zet de eigenschap `gang_opname` op het skelet op 0 voor de gewone besturing. Terrein staat er niet in. v001 en v002 zijn niet gewijzigd.

## Voor een ander dier

De volgorde staat in [docs/genesis/README.md](../genesis/README.md#lopen). Wat herbruikbaar is en wat niet, staat daar ook.
