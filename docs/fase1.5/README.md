# Fase 1.5 · v005

Verfijning van het basismodel op het niveau van primaire en secundaire vormen. Geen poriën, vacht, materialen, rig of omgeving. Romp, rug en hoogte zijn gelijk aan [v004](../fase1/README.md).

![Volledig lichaam](lichaam.jpg)

Op elk blad staat **links v004 en rechts v005**, met dezelfde camera, belichting, resolutie en samples. Uitzondering: in [alle aanzichten](aanzichten.jpg) staan de bovenste twee rijen voor v004 en de onderste twee voor v005.

| Onderdeel | Vergelijking |
|---|---|
| Kop en oor | [kop.jpg](kop.jpg) |
| Oog | [oog.jpg](oog.jpg) |
| Slurf en slurfpunt | [slurf.jpg](slurf.jpg) |
| Slagtandbasis en bovenaanzicht | [slagtand.jpg](slagtand.jpg) |
| Poten en voeten | [voeten.jpg](voeten.jpg) |
| Staart en achterhand | [staart.jpg](staart.jpg) |

## Wat bronnen zeggen, en wat ik ermee deed

De AI-studies in references/mammoet zijn richtlijn, geen bewijs. Waar ze botsten met een bron, is de bron gevolgd.

| Vraag | Gevonden | Keuze in v005 | Zekerheid |
|---|---|---|---|
| Slurfpunt | Bovenste vinger circa 10 cm, onderste duim circa 5 cm en breder, Midden-Kolyma-dier ([Wikipedia](https://en.wikipedia.org/wiki/Woolly_mammoth)). Twee uitsteeksels, langer dan bij olifanten ([National Geographic](https://www.nationalgeographic.com/science/article/a-mammoth-mitten) over Plotnikov e.a. 2015). | Lange vinger, brede duim, twee neusgaten met tussenschot | Goed |
| Verbreding van de slurf | Op een derde boven de punt, tot tweemaal zo breed. Bekend van drie dieren. | Matig: op die plek circa 1,3 keer zo breed als in v004. De studies laten hem niet zien. | Vorm goed, mate is een keuze |
| Slurfplooien | Meer aan de rugzijde dan aan de keelzijde, en dichter opeen naar de punt ([Schulz e.a. 2024](https://doi.org/10.1098/rsos.240851), olifanten) | Zelfde verdeling, elke plooi met eigen plaats, lengte, helling en diepte | Analogie met olifanten |
| Slagtanden | Kassen bijna evenwijdig en dicht opeen, tegengestelde spiraal, punten naar elkaar toe ([Wikipedia](https://en.wikipedia.org/wiki/Woolly_mammoth)). Kromming in twee vlakken ([NHM](https://www.nhm.ac.uk/discover/were-all-mammoths-woolly.html)). | Punten circa 1,35 m uit elkaar in plaats van 2,2 m. Grootste breedte halverwege. | Goed voor de richting, exacte maat is een keuze |
| Nagels | Geen telling voor de mammoet gevonden. Bij 689 savanneolifanten was vijf voor en vier achter het gewoonst ([Parker en Graham 2017](https://bioone.org/journals/journal-of-east-african-natural-history/volume-106/issue-1/028.106.0101/The-African-Elephants-Toe-Nails/10.2982/028.106.0101.full)). | Vijf voor, vier achter | Onzeker, analogie |
| Voetvorm | Voorvoet rond, achtervoet smaller. Het kussen zet onder last opzij en naar achteren uit ([Weissengruber e.a. 2006](https://pmc.ncbi.nlm.nih.gov/articles/PMC2048995)). | Zo gemodelleerd | Goed, op basis van olifanten |
| Voetmaat | Vuistregel uit algemene kennis over olifanten: schouderhoogte is ongeveer tweemaal de omtrek van de voorvoet. Niet apart nagezocht. | Voorvoet van circa 70 naar circa 62 cm lang | Redelijk. Nog aan de ruime kant. |
| Oor | Circa 38 cm lang en 18 tot 28 cm breed ([Wikipedia](https://en.wikipedia.org/wiki/Woolly_mammoth)) | Circa 45 cm lang voor dit grote dier | Redelijk |
| Staart | 21 staartwervels tegen 28 tot 33 bij olifanten, brede huidflap eronder. Berezovka-dier: 36 cm. | Ingekort van circa 1,2 m naar circa 0,85 m, gemeten langs de as, brede wortel en flap | Goed voor kort, maat is een compromis |

Wikipedia is een secundaire bron. De vakartikelen over Yuka en het Zhenya-dier waren niet te openen. Controleer die bij twijfel.

## Technieken om te bestuderen

- **Losse plooien** ([plooi.py](../../tools/mammoet/plooi.py)). Een golfpatroon geeft altijd ringen. Nu is elke plooi een lijn met eigen kenmerken en een vast toevalsgetal. Door hun helling komen ze vanzelf samen, en ze doven uit aan de uiteinden.
- **Oogleden** volgen de afstand tot één amandelvormige spleet. Lidrand, plooi en wal liggen daardoor vanzelf evenwijdig aan het oog.
- **Nagels** worden in het voetoppervlak gedrukt in plaats van erop geplakt: een vlak plateau, een smalle groef en een teenkussen eronder.
- **Huidrand op het ivoor** loopt schuin en golvend uit en wordt dun, met plooien erachter.
- **Asymmetrie** is één zachte vervorming aan het eind, dus alles schuift samen mee: kop 1,7° gedraaid, slurf 5 cm uit het midden, linkeroor en linkerslagtand iets kleiner. `--symmetrisch` zet het uit voor retopologie.
- **Raster met wisselende dichtheid**: fijn bij kop en slurf, grover op de flank.
- **Snelheid**: threads hielpen niet, omdat veel kleine numpy-stappen op elkaar wachten. Losse processen brachten een kopproef van 111 naar 31 seconden.

## Zelf afgekeurd en hersteld

Oor half in de nek begraven, korrelige ooglidplooien, te veel spierknobbels, een klomp onder de staart, een zoolrand als van een schoen, een slurfvinger als een krabbenschaar, ringen op de staart (de as bestond uit te weinig rechte stukjes, elke knik werd een ring), en een kopdraaiing die ook de voorvoeten 3 mm verschoof.

## Metingen

| Meting | v004 | v005 |
|---|---|---|
| Schofthoogte | 3,197 m | 3,197 m |
| Bekken ten opzichte van schoft | 0,836 | 0,837 |
| Buik ten opzichte van schoft | 0,298 | 0,297 |
| Breedte romp | 1,821 m | 1,827 m |
| Punten in de huid | 609.960 | 736.876 |
| Open of dubbele randen | 0 | 0 |
| Kleinste afstand slagtand tot huid, voorbij de kas | 6,8 cm | 7,3 cm |
| Overlap met studie 01, zijkant | 92,3% | 91,5% |
| Overlap met studie 01, voorkant | 87,6% | 82,2% |

Alle vier de voeten raken de grond en de slagtanden gaan nergens door de huid. De overlap met de AI-studie daalt vooral doordat slagtanden, voeten en staart bewust de bronnen volgen. Volledige gegevens: [maten.json](maten.json).

## Wat nog niet af is

- De huidrand rond het ivoor is onregelmatig, maar van dichtbij nog steeds een duidelijke rand.
- De voeten blijven aan de ruime kant voor deze schouderhoogte.
- De plooien rond het oog zijn bewust rustig. Fijnere huid hoort in een latere fase.
- Het mesh is een dicht beeldhouwmodel. Voor animatie is nog retopologie nodig.

## Opnieuw maken

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P tools/mammoet/bouw.py -- models/local/nieuw.blend --voxel 0.009
& $blender -b --factory-startup --python-exit-code 1 -P tools/mammoet/bouw.py -- models/local/oog.blend --voxel 0.009 --venster 285,440,20,232
```

De tweede regel bouwt alleen een uitsnede, handig om aan één onderdeel te werken. De scripts maken nu v005. Voor v004: `git checkout 0186466`.
