# Fase 2 · retopologie en voorbereiding van de huid

Resultaat: `mammoth-v006-retopo.blend`, een vervormbare mammoet van 8.256 vierkanten met 3 Multires-lagen. v005 is niet aangepast en zit als verborgen referentie in hetzelfde bestand. De vervormingstests staan in een kopie, `mammoth-v006-vervormtest.blend`. Beide .blend-bestanden blijven lokaal.

Blender 5.3.1, Cycles op de CPU, Intel Core 7 150U met 32 GB. Klei- en draadbeelden komen uit Workbench.

![v005 links, retopologie rechts](vergelijking.jpg)

## Welke methode en waarom

| Methode | Oordeel |
|---|---|
| Voxel Remesh | Goed voor boetseren, geen ringen. Niet geschikt om te buigen |
| QuadriFlow (in Blender) | Getest, zie hieronder. Snel en gesloten, maar de lijnen lopen als een spiraal om poot en slurf |
| [AutoRemesher](https://www.cgchannel.com/2026/07/get-free-retopology-tool-autoremesher-and-its-blender-bridge/), [QRemeshify](https://80.lv/articles/this-free-blender-tool-converts-tris-to-quads) | Gratis en veelbelovend, maar ook automatisch. Niet gedownload en niet getest |
| Met de hand (Shrinkwrap, snapping) | Beste controle, vele uren werk en niet herhaalbaar |
| **Eigen ringennet met script** | Gekozen. Ik bepaal zelf waar ringen en polen liggen, en het is te herhalen |

De [handleiding van Blender](https://docs.blender.org/manual/en/4.4/modeling/meshes/retopology.html) waarschuwt zelf dat automatisch remeshen meestal geen topologie geeft die goed vervormt. De proef bevestigt dat:

| Ligt op een ring die netjes rond het lichaamsdeel sluit | QuadriFlow, 11.646 punten | Ringennet, 8.258 punten |
|---|---|---|
| Slurf | 0% | 88,6% |
| Onderbeen voor | 0% | 100% |
| Onderbeen achter | 0% | 100% |

![Boven QuadriFlow, onder het eigen net](quadriflow.jpg)

Bij QuadriFlow klimt een lijn rond de voorpoot ongeveer 5 cm per rondje. Zo'n lijn sluit nooit, dus je kunt geen ring op de knie leggen. Het oog wordt een deuk zonder opening. Meetscript: `tools/retopo/lussen.py`.

## Hoe het net in elkaar zit

![Basisnet](draad.jpg)

Het lijf is één buis van bil tot slurfpunt. Een poot, oor, oog of slagtandkas is een **aftakking**: haal een rechthoek uit de buis en laat nieuwe ringen beginnen op de rand. Polen (punten met drie of vijf ribben) ontstaan dan alleen op de vier hoeken van die rechthoek. Je kiest dus zelf waar ze liggen: buiten het gewricht.

- **Ogen**: ringen evenwijdig aan de ooglidspleet, daarna naar binnen om de oogbol.
- **Mond**: ringen om de lippen, met een echte mondholte erachter.
- **Slurf**: 48 punten rond, ringen steeds dichter opeen naar de punt. Vinger, duim en neusgaten hebben eigen ringen.
- **Oren**: ringen rond de aanhechting en een aparte omgekrulde rand.
- **Poten**: 28 punten rond, met extra ringen aan beide kanten van elleboog, pols, knie en enkel.
- **Huidrand om het ivoor**: ringen lopen dun uit en gaan daarna als koker om de tand naar binnen. Er is geen open rand.
- **Los gehouden**: slagtanden, ogen en 18 nagelplaten. Die moeten hard blijven of apart draaien.

## Hoeveel detail gaat er verloren

![Verlieskaart: blauw is minder dan 1 mm, rood 5 mm of meer](verlies.jpg)

Afstand van 60.000 punten op v005 tot het nieuwe oppervlak, in millimeter. De plekken die ik bewust heb hersteld, tellen niet mee in de eerste tabel. Op de kaart zijn ze rood, zoals de onderkaak.

| Laag | Vlakken | Mediaan | 95% binnen | 99% binnen |
|---|---|---|---|---|
| 0 | 8.256 | 2,04 | 13,18 | 27,09 |
| 1 | 33.024 | 0,47 | 3,71 | 8,30 |
| 2 | 132.096 | 0,12 | 1,34 | 5,99 |
| 3 | 528.384 | 0,03 | 0,45 | 5,39 |

Per streek, 95% binnen (mm):

| Streek | Laag 2 | Laag 3 |
|---|---|---|
| hersteld | 53,10 | 52,04 |
| kop | 1,81 | 1,56 |
| oog | 8,64 | 8,70 |
| oor | 1,14 | 0,33 |
| poten | 0,67 | 0,16 |
| romp | 0,83 | 0,20 |
| slagtandrand | 11,67 | 11,44 |
| slurf | 1,45 | 0,77 |
| staart | 0,51 | 0,18 |
| voeten | 7,25 | 7,02 |

De grootste losse afwijking is 80 mm.

Lees dit zo: het basisnet bewaart de vorm, de lagen bewaren de plooien. De resterende afwijking zit vooral bij de ooglidrand, de huidrand om het ivoor, de voeten en de aanhechting van het oor. Bij de eerste drie helpt een extra laag niet: daar is de vorm zelf anders. De huidrand is met opzet dunner gemaakt en de zool vlakker. Het ooglid is opnieuw opgebouwd uit ringen die kunnen sluiten. Boven- en onderaan het oor is een klein richeltje te zien dat v005 niet had.

### Vier fouten van v005 die hier hersteld zijn

Tijdens het projecteren bleek dat v005 op vier plekken niet klopte. Dat had ik in fase 1.5 niet gezien. v005 blijft zoals het is; de correctie zit alleen in v006.

1. De onderkaak bestond uit twee losse takken met een gat ertussen. De kaakbodem is nu gesloten.
2. Er was geen mondholte.
3. De nagelgroeven liepen door over de voetzool.
4. De gekrulde slurfpunt was versmolten met de slurf erachter.

De vorm van kaakbodem en mondholte is mijn ontwerpkeuze naar analogie van levende olifanten. Er is geen fossiel voor nagemeten.

## Vervormingstests op een kopie

![Rust en houding](vervorming.jpg)

De houdingen staan op de tijdlijn van de testkopie: 1 rust, 10 slurf, 20 knipperen, 30 oor, 40 voorpoot, 50 achterpoot.

| Houding | Volume hele dier | Rek, 99% onder | Grootste rek | Nieuwe doorsnijdingen |
|---|---|---|---|---|
| slurf | 0,01% | 1,67× | 1,93× | 284 |
| knipperen | 0,00% | 1,92× | 1,98× | 156 |
| oor | 0,01% | 1,18× | 1,28× | 34 |
| voorpoot | 0,25% | 1,76× | 1,89× | 2 |
| achterpoot | -1,97% | 1,43× | 1,93× | 10 |

Rek 1 betekent even lang als in rust. Een doorsnijding is een paar vlakken dat door elkaar steekt, geteld op laag 1.

- **Slurf, oor en knipperen** houden hun volume. Het oog sluit helemaal, zonder dat de oogbol door het ooglid steekt.
- **Knie en elleboog** plooien zonder in te klappen.
- **Heup**: dit is het zwakste punt. Zwaait de dij naar voren, dan verliest het lijf ongeveer 2% volume. De knie zelf verliest niets. Het komt doordat de flank niet vanzelf opbolt. Dat los je op in de rig, met een correctievorm of spier, niet in het net.
- **Doorsnijdingen**: 848 paren in rust op meetlaag 1. Ze zitten in de contactplooien: de binnenbocht van de slurfpunt, de oorvoet, de staartwortel en de smalle strook tussen slurf en kas. Die strook is de lastigste plek van het net. Bij een sterke slurfbocht schuift de huid daar over elkaar. Onder de vacht verwacht ik dat dit wegvalt, kaal van dichtbij niet. Op laag 3 zijn daardoor ook 737 van de 528.384 vlakken omgeklapt, vooral in de slurfplooi en die strook.

Het testskelet is bedoeld om het net te beproeven. Het is geen definitieve rig.

## UV's, materialen en haar

![UV-blad en gebakken normal map](uv.jpg)

24 eilanden vullen 66% van het blad. Geen omgeklapte vlakken en 0,27% overlap in de pixeltelling. 90% van de huid heeft een schaal tussen 0,84 en 1,33. Een paar kleine vlakken rekken tot 11× op (rood op het blad). Eén kaart van 8K geeft 0,89 mm per pixel. Voor extreme close-ups van oog of slurfpunt zijn later extra UDIM-tegels nodig.

- De naden liggen op de buiklijn, de binnenkant van de poten, de onderkant van de slurf, de hals en de randen van de holten.
- Drie materiaalslots op de huid: `huid`, `slijmvlies` en `zool`. Slagtand, oog en nagel hebben een eigen materiaal en eigen UV's. Er zit nog geen echte huidkleur op.
- Materialen staan op *Displacement and Bump*. De proefbak van v005 naar de nieuwe UV's werkt (`baktest.py`).
- `rest_position` staat aan, zodat patronen en haren meebewegen met de huid.
- Vertexgroepen `vacht_dichtheid` en `vacht_lengte` zijn startwaarden. Ogen, ivoorrand, slurfpunt, mond en zolen zijn kaal. De lengtes zijn ontwerpkeuzes; je kunt ze bijschilderen in Weight Paint.

![Zesduizend proefharen op de gebogen poot](haarproef.jpg)

De haarproef met 6.000 losse haren volgt elke houding. De wortels liggen mediaan 0,2 mm van de huid, in rust en gebogen gelijk. Dit is een technische test en geen vacht.

**Valkuil die je tijd bespaart:** zet haren op de *basisvorm* en niet op de Multires-huid. Blender verschuift elk haar met het verschil tussen de huid nu en `rest_position`. Met wortels op de Multires-huid stond 1% al in rust 2,5 cm verkeerd.

## Zo doe je dit bij je eigen dier

1. **Teken eerst de ringen, dan pas vlakken.** Zet op een schermafdruk een ring om elk gewricht, elke opening en elke uitstulping.
2. **Leg drie ringen op elk gewricht**: één op de buiglijn en één aan elke kant.
3. **Takt iets af, haal dan een rechthoek weg** met evenveel randpunten als de nieuwe ring. Vleugels, hoorns en extra poten werken precies zo.
4. **Schuif de vier polen** naar een plek die weinig buigt. Nooit in de knieholte of mondhoek.
5. **Projecteer in stappen**: Shrinkwrap op het basisnet, dan Multires met één laag, opnieuw projecteren, dan de volgende laag.
6. **Test lelijk en vroeg.** Buig een kopie met een paar botten voordat je UV's of haar maakt.
7. **Houd harde delen los**: hoorns, nagels, tanden, ogen.

Eerste oefening: open de testkopie, zet de tijdlijn op 40 en Multires op 0. Zoek de drie ringen bij de elleboog. Schuif er één weg met Edge Slide en kijk wat de plooi doet.

## Handwerk

Niets hoeft met de hand voordat je verder kunt. Eén plek kan wel mooier als er ooit een kale close-up komt: de strook tussen slurf en slagtandkas, links en rechts.

1. Zet Multires op laag 0 en ga in Edit Mode, met Snap op Face Project.
2. Selecteer de lus die van het oog naar de ivoorrand loopt, aan de slurfkant.
3. Schuif hem met Edge Slide ongeveer 1 cm van de slurf af.
4. Ga naar Sculpt Mode op laag 2 en strijk de strook glad met Smooth, met X-symmetrie aan.

## Geheugen en snelheid

- Werk in de viewport met Multires op laag 0 of 1. Laag 3 is alleen voor renders.
- Zet de collectie `REFERENTIE_V005` uit. Die bevat 737.000 punten. In de testkopie is ze weggelaten.
- Opnieuw bouwen duurt ongeveer 9 minuten: 7 voor het net met drie lagen, de rest voor UV en vervormingstest

## Opnieuw bouwen

```powershell
$b = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $b -b --factory-startup --python-exit-code 1 -P tools/retopo/retopo.py -- models/local/mammoth-v005.blend models/local/basis.blend --lagen 3
& $b -b models/local/basis.blend --python-exit-code 1 -P tools/retopo/huid.py -- models/local/mammoth-v006-retopo.blend
& $b -b models/local/mammoth-v006-retopo.blend --python-exit-code 1 -P tools/retopo/controle_retopo.py
& $b -b models/local/mammoth-v006-retopo.blend --python-exit-code 1 -P tools/retopo/vervorm.py -- models/local/mammoth-v006-vervormtest.blend
```

De scripts overschrijven nooit een bestaand bestand. Kies een nieuwe naam als je opnieuw bouwt.

| Script | Taak |
|---|---|
| `doel.py` | v005 als projectiedoel, met de vier herstelde plekken |
| `net.py` | het ringennet, de verdeling van de punten en de naden |
| `keur.py` | zoekt omgeklapte en afwijkende vlakken |
| `retopo.py` | projecteert de lagen en meet het verlies |
| `huid.py` | UV's, materiaalslots en haarmaskers |
| `vervorm.py` | testskelet, houdingen en metingen |
| `haartest.py`, `baktest.py` | proeven voor haar en displacement |
| `lussen.py`, `proef_quadriflow.py` | vergelijking met automatische retopologie |
| `kijk.py`, `controle_retopo.py` | controlebeelden en eindcontrole |

Meetgegevens: [verlies.json](verlies.json), [vervorming.json](vervorming.json), [uv.json](uv.json), [haar.json](haar.json) en [controle.json](controle.json).
