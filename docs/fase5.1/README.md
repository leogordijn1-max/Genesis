# Fase 5.1 · visuele verfijning

**Status: klaar voor gezamenlijke beoordeling.** Resultaat: `mammoth-v014.blend` (neutraal) en `mammoth-v014-houding.blend` (posekopie), beide lokaal. v013 is niet gewijzigd en blijft opnieuw te bouwen. Blender 5.3.1, Cycles met OptiX op de RTX 4070 SUPER.

![Studio, gemaakt met F12](cinema_studio.jpg)

*De natuurlijke houding, 1920x1080, gerenderd met F12 in het studiobestand.*

## Vergelijkingen

Links steeds v013, rechts v014. Zelfde camera, licht en instellingen: 1200 pixels breed, 160 samples.

| | |
|---|---|
| Hele lichaam | [opzij](lichaam-zij.jpg) · [driekwart](lichaam-driekwart.jpg) |
| Kop | [voorhoofd](voorhoofd.jpg) · [oog](oog.jpg) |
| Slurf en ivoor | [slurf](slurf.jpg) |
| Flank | [flank](flank.jpg) |
| Staart | [staart, neutraal licht](staart.jpg) |
| Houding | [v014 neutraal en natuurlijk](houding.jpg) · [van voren](houding-voren.jpg) |

![Flank](flank.jpg)

## Wat er is veranderd

| Onderdeel | Oorzaak in v013 | Aanpassing in v014 |
|---|---|---|
| Kruin en pony | haren liepen vanaf de kruin naar voren, opzij en achteren | alles stroomt naar voren, twee keer zo dicht, meer rechtop en warriger |
| Slurf | te weinig haar, onderwol 3–4 cm | onderwol 4,5–6 cm en twee tot drie keer zo dicht, kort haar voor, franje tot 34 cm onder |
| Huidplooien | – | meer haar op de ruggen, minder in de groeven |
| Schouder en borst | onderwol even dik als op de flank | onderwol anderhalf keer zo lang, wortels steiler |
| Flank | zwaartekracht trok alles evenwijdig | lokken drijven zijwaarts en kruisen elkaar, grote bundels van 12 cm |
| Buikrand | overal gelijk | vlekken van een kwart langer tot een derde korter |
| Voeten | lichte, bolle voet met scherpe overgang | korter en platter haar, kleur loopt door |
| Staart | mengde met de achterhand | eigen haargroep, donkerder en waaierend, achterhand korter |
| Ivoor | egaal | geelbruine vlekken, donkere lengtenerf, putjes; kronkelbarstjes juist zachter |

De eerste opzet telde niet als resultaat: die was te pluizig, doordat meer kroes ook de lokken uit elkaar trok. **Ronde 1** herstelde de bundels en versterkte ivoor en staart. **Ronde 2** gaf de staart eigen gidsen, dichtte kale plekken op slurfwortel en wreef, en draaide een te sterke nerf in het ivoor deels terug.

## Bron en interpretatie

- **Bewijs.** Vereshchagin & Tikhonov (1999) beschrijven de slurf: voorkant 7–10 cm, onderwol 5–6 cm, zijkant en onderkant 12–14 cm, punt vrijwel kaal. Onze voorkant is 9–13 cm. De franje onder is met 26–34 cm ongeveer twee keer zo lang als beschreven. Dat is een keuze voor de wintervacht en voor zichtbaarheid.
- **Artistieke interpretatie.** Het [museummodel in Victoria](https://upload.wikimedia.org/wikipedia/commons/b/ba/Victoria.Mammut.P1033804.jpg) inspireerde de bolle kap, de dichte slurf en de verkleuring van het ivoor. De roodbruine kleur, de zeer gladde rok en de volledig bedekte slurf zijn niet overgenomen.
- **Eigen keuze.** De plaats van lokken, de ongelijke buikrand en de houding.

## Houding

De houding is een extra vorm (`houding`) op alle onderdelen. Waarde 0 is exact de neutrale vorm, waarde 1 de pose. Gewicht 7,5 cm naar links voor, rechtervoorpoot 21 cm naar voren, linkerachterpoot 17 cm naar achteren, kop 13° gedraaid en iets omlaag, slurf in een losse bocht. Geen rig en geen animatie.

## Controle

Gemeten op een deel van de haren, zie [controle.json](controle.json).

- **Wortels.** Bij houding, slurf, schouder, oor en oogleden neemt de afstand tot de huid hoogstens 0,7 mm toe.
- **Neutrale stand.** Geen haar in de ogen, in de slagtanden of onder de grond.
- **In de houding.** Van de ruim 140.000 gemeten punten zakken er 10 tot 9 mm onder de grond, bij de voeten. Vrijwel niets in de slagtanden.
- **In de huid.** 1,7 tot 2,4% ligt dieper dan 5 mm, in v013 was dat 0,7 tot 1,7%. Dat komt door de dichtere, warrige lagen en is in de renders niet te zien.
- **Kleur.** Gemiddelde van de flank in dezelfde render: 42/34/28 in v013, 40/32/26 in v014 (schaal 255). Vrijwel gelijk.
- **v013 blijft herbouwbaar.** Opnieuw gebouwd met de vernieuwde generator: alle haarpunten en diktes in het werkvenster exact gelijk.
- **Oude fout.** Het bindvlies heeft sinds v012 per oog 120 punten zonder geldige positie. Niet zichtbaar en niet gewijzigd.

## Previewprofielen

Kies in het kijkvenster zijbalk (toets N) > **Vacht**. Zonder script kan het ook: Scene Properties > Custom Properties > `Vachtweergave`.

![Balanced in het werkvenster](weergave.jpg)

| Profiel | Haren in werkvenster | Opbouw | Draaien | VRAM | Oordeel |
|---|---|---|---|---|---|
| Performance | 157.000 (3%) | 4 s | 33 beelden/s | 4,1 GB | soepel |
| **Balanced** | 523.000 (10%) | 7 s | 20 beelden/s | 6,8 GB | goed werkbaar, standaard |
| Quality | 1,3 miljoen (25%) | 15 s | 5 beelden/s | 11,7 GB | schokt, videogeheugen vol. Alleen voor stilstaand kijken |
| Final Render | 157.000 | 4 s | als Performance | 4,1 GB | F12 op 100% |

Gemeten in materiaalweergave, venster van 1574 bij 888 pixels, met `tools/vacht/meet_weergave.py`.

**Final Render toont geen 100% in het werkvenster.** 5,2 miljoen haren zouden daar naar schatting 35 GB videogeheugen vragen en de pc kunnen laten vastlopen. Dat is berekend, niet geprobeerd. De render zelf gebruikt in elk profiel 100%.

De oude weergave was zo donker omdat Eevee de haarstof van Cycles niet goed kan tonen. Vacht en huid hebben nu een aparte, lichte Eevee-stof. In het werkvenster zijn haren dikker getekend. De Cycles-render gebruikt die aanpassingen niet.

## Zelf renderen met F12

1. Sluit andere zware programma's, ook andere Blender-vensters.
2. Open `studio-v014-houding.blend` of `studio-v014.blend` (neutraal).
3. Druk op F12 en wacht ongeveer drie minuten.
4. Bewaar via Image > Save As.

Camera en vijf softboxen staan in de collectie `STUDIO`. Gemeten: 162 seconden, 10,7 GB VRAM en 24,5 GB werkgeheugen. **Het vrije werkgeheugen zakte daarbij tot 0,1 GB.** Lukt het niet, zet dan bij de vier `vacht_`-objecten `Wortels: Render` op 0,7.

## Wat nog niet af is

1. **Geheugen.** v014 heeft 5,2 miljoen haren, 18% meer dan v013. Een sneeuwlandschap past daar op 32 GB niet zomaar bij. Eerst zal de vacht buiten beeld dunner moeten.
2. **Ogen van voren** zijn zichtbaar maar klein en donker. Ze liggen bij een mammoet opzij van de kop.
3. **Staart** is opzij en in neutraal licht herkenbaar. In diepe schaduw recht van achteren valt hij nog weg.
4. **Oren** verdwijnen bijna in de vollere vacht. Vermoedelijk geloofwaardig, wel een keuze.
5. **Lange haren** draaien in de pose mee met hun huid en hangen niet opnieuw recht. Bij deze kleine draaiingen valt dat niet op.

## Opnieuw maken

```powershell
$b = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $b -b models/local/mammoth-v012.blend --python-exit-code 1 -P tools/vacht/bouw_mammoet.py -- models/local/mammoth-v015.blend mammoet_v014
& $b -b models/local/mammoth-v015.blend --python-exit-code 1 -P tools/mammoet/houding.py -- models/local/mammoth-v015-houding.blend
& $b -b models/local/mammoth-v015-houding.blend --python-exit-code 1 -P tools/dier/studio.py -- models/local/studio-v015.blend
```

Alle verschillen met v013 staan in `tools/vacht/profielen/mammoet_v014.py`. Alle tijden staan in [meting.json](meting.json). De `.blend`-bestanden staan niet op GitHub; zet ze zelf op een externe schijf.
