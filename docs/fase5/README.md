# Fase 5 · wintervacht

**Status: klaar voor gezamenlijke beoordeling.** Resultaat: `mammoth-v013.blend`, lokaal. Gebouwd op v012, die ongewijzigd is. Blender 5.3.1, Cycles met OptiX op de RTX 4070 SUPER. Geen sneeuw, simulatie of animatie.

![Studio](cinema_studio.jpg)

| Eindbeeld | |
|---|---|
| Hele dier | [opzij](zij.jpg) · [driekwart](driekwart.jpg) · [studio 1920x1080](cinema_studio.jpg) |
| Kop | [frontaal](frontaal.jpg) · [portret](portret.jpg) · [oog](oog.jpg) |
| Vacht | [macro](haarmacro.jpg) · [opbouw in vier lagen](haarlagen.jpg) · [tegenlicht](tegenlicht.jpg) · [buik en poten](buikpoten.jpg) |
| Vergelijking | [v012 naast v013, zelfde camera en licht](vergelijking-v012-v013.jpg) |

Meer lezen: [onderzoek en bronnen](onderzoek.md) · [generator hergebruiken voor andere dieren](hergebruik.md)

## Wat er is gebouwd

Een algemene generator in `tools/vacht/`, los van het mammoetprofiel. Python laat per laag 26.000 tot 34.000 gidsharen groeien langs de anatomie, met zwaartekracht en botsing tegen huid, tanden, ogen en grond. Geometry Nodes maakt daar tijdens het renderen de echte vacht van. In het bestand staan alleen de gidsen, dus er is niets naar mesh omgezet.

| Laag | Haren | Lengte: middelste / langste 5% / langste | Dikte |
|---|---|---|---|
| Onderwol | 1,88 miljoen | 4 / 7 / 8 cm | 0,13 mm |
| Overgangshaar | 1,18 miljoen | 9 / 15 / 20 cm | 0,20 mm |
| Dekhaar | 1,13 miljoen | 13 / 27 / 41 cm | 0,27 mm |
| Lange lokken | 0,25 miljoen | 28 / 59 / 89 cm | 0,38 mm |

Samen 4,4 miljoen haren. Een echte mammoet had er veel meer, en dunnere onderwol (0,015–0,07 mm). De dikkere haren vangen dat op.

De lengtes gelden voor het hele dier, dus inclusief kop, slurf en voeten. Lokken zijn in drie niveaus gebundeld. Pigment verschilt per gebied, lok, bundel en haar, en loopt van een donkere basis naar een verweerde punt.

## Schouderproef

![Drie stappen](schouder-rondes.jpg)

*Links de eerste opzet, midden ronde 1, rechts ronde 2.*

1. **Opzet:** te goudblond en te glad.
2. **Ronde 1:** ongeveer twee keer zoveel pigment en sterkere lokken. Zonder ontruising leek het nog op mensenhaar.
3. **Ronde 2:** meer kroes, losse haren en ongelijke lengtes. Goed genoeg om door te gaan.

[Chiang naast Huang](haarmodellen.jpg) onder hetzelfde licht: Chiang is warmer en toont meer verschil tussen haren, bij gelijke rendertijd. Chiang is gekozen. De schouder is ook bekeken tegen een [donkere achtergrond](schouder-donker.jpg).

## Dichtheid en geheugen

![Kwart, half, vol en 1,6 keer](dichtheid.jpg)

Uitsnede op 1920 pixels breed, 96 samples. Verschil is gemiddeld per kleurkanaal op een schaal van 255.

| Dichtheid | Tijd | VRAM | Werkgeheugen | Verschil met de volgende stap | Oordeel |
|---|---|---|---|---|---|
| 0,25 | 32 s | 5,2 GB | 11,5 GB | 11,5 | huid schijnt door |
| 0,5 | 63 s | 5,9 GB | 17 GB | 9,8 | huid nog zichtbaar op de schouder |
| **1,0** | 87 s | 7,2 GB | 23 GB | 10,5 | gesloten vacht, gemiddelde kleur stabiel |
| 1,6, alleen in beeld | 50 s | 6,0 GB | 19 GB | – | zelfde kleur, andere haren |

Het verschilgetal blijft hoog omdat elke dichtheid andere haren neerzet. De gemiddelde kleur zegt meer: die verandert van 0,5 naar 1,0 duidelijk en van 1,0 naar 1,6 vrijwel niet. Daarom 1,0. Dichtheid 1,6 over het hele dier is afgebroken, omdat het werkgeheugen van 32 GB dan volloopt. Die stap is gemeten met alleen het beeldvlak op 1,6.

**Werkgeheugen is nu de grens, niet de videokaart.** Een totaalbeeld gebruikt ongeveer 26 GB werkgeheugen en 7 tot 8,5 GB VRAM. Sluit andere zware programma's. Een eindbeeld op 1920 duurt ongeveer 2 minuten.

De ontruiser maakte de vacht [schilderachtig](ontruisen.jpg). De eindbeelden mengen daarom 55% ruw met 45% ontruist beeld. Dat geeft lichte korrel.

## Controle

Gemeten op 3% van de haren, zie [controle.json](controle.json).

- **Wortels bij beweging.** Slurf, oogleden, een proefdraai van de schouder en een open oor: de afstand tussen wortel en huid neemt hoogstens 0,7 mm toe.
- **Kruisingen.** Geen haar in de oogbollen of onder de grond. In de slagtanden 0,02% van de gemeten punten. In de huid ligt 0,7 tot 1,7% dieper dan 5 mm, vooral in plooien en onder andere haren.
- **Alleen de wortels zijn gemeten.** Bij grote bewegingen draaien lange haren mee met hun stukje huid. Ze hangen dan niet opnieuw recht.

## Restanten van fase 4

- **Slagtandpunt.** Het knobbeltje was een sluitdopje met verkeerde gegevens, waardoor het de grijze kleur en het reliëf van de tandbasis kreeg. Hersteld, en de punt loopt nu rond toe.
- **Ivoor.** De houtnerf is met ruim de helft teruggebracht.
- **Wimpers.** De knik kwam door haren die op zichzelf terugbogen. Dat is eruit. Bij de voorste ooghoek staan ze nog wat stijf.

## Eerlijk over wat nog niet af is

1. **Onderwol is te dun.** Alleen, zonder de andere lagen, laat hij de huidplooien zien. In de volledige vacht zie je dat niet, bij een kale of ruiende plek wel.
2. **Staartpluim** gaat van achteren op in de haren van de achterhand. Van opzij is hij herkenbaar.
3. **Kruin.** Bovenop de kop ligt een plek waar de haren uit elkaar vallen en de huid iets doorschijnt.
4. **Frontaal** zijn de ogen bijna helemaal bedekt. Dat past bij een ruige winterkop, maar het kost expressie.
5. **Ivoor** oogt van dichtbij nu wat schoon.
6. **Losse plukken** die door sneeuw, wind of modder aan elkaar plakken ontbreken nog. Die horen bij het landschap.

## Opnieuw maken

```powershell
$b = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $b -b models/local/mammoth-v012.blend --python-exit-code 1 -P tools/vacht/bouw_mammoet.py -- models/local/mammoth-v014.blend
& $b -b models/local/mammoth-v014.blend --python-exit-code 1 -P tools/dier/beeld.py -- renders/proef --hoeken driekwart --haar .25 --pixel 3
```

De bouw duurt een halve minuut en gebruikt `cache/3b/lijf.npz` uit fase 3B. Snelle opties: `--haar .25` voor silhouet, `--aandacht x,y,z,straal,binnen,buiten` voor een close-up, `--lagen wol,dek` voor losse lagen. Alle tijden staan in [meting.json](meting.json).

`mammoth-v013.blend` en `cache/` staan niet op GitHub. Zet ze zelf op een externe schijf.
