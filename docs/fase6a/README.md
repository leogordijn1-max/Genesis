# Fase 6A · De mammoetsteppe

Klaar voor beoordeling. Een volwassen mammoet (v014) loopt bij zonsopkomst door besneeuwd grasland. Alle geometrie en materialen zijn eigen scripts. Er is niets gedownload: geen modellen, textures, HDRI's of add-ons.

![Eindbeeld](eindbeeld.jpg)

## Beelden

| Beeld | Vacht |
|---|---|
| [Eindbeeld 1920x1080](eindbeeld.jpg) | volledig, 5,2 miljoen haren |
| [Landschap zonder mammoet](landschap.jpg) | geen |
| [Voetcontact](voetcontact.jpg) | volledig |
| [Sneeuw en begroeiing](sneeuw_begroeiing.jpg) | geen |
| [Drie lichtsituaties](licht.jpg): diffuus, lage ochtendzon, koud met gouden tegenlicht | volledig |
| Composities [A](compositie_A.jpg), [B](compositie_B.jpg), [C](compositie_C.jpg) | 10%, dikkere haren |
| [Spoor van eerdere stappen](spoor.jpg), tussenstand van voor de laatste twee rondes | 10%, dikkere haren |

De compositiebeelden zijn vroege previews. Bergen, rivier, stenen en licht zijn daarna nog veranderd.

## Keuzes

**Compositie C, 50 mm.** Het tegenlicht raakt daar de hele flank, de slagtanden steken af tegen sneeuw en nevelige bergen, en links is ruimte in de looprichting. A (35 mm) maakt de bergen klein. B (60 mm) toont de rivier en het silhouet, maar is vlakker. De camera staat 1,6 m boven de sneeuw; lager verdween de rivier achter de oever.

**Licht.** Koud hemellicht met een zon van 6,5 graden hoog, schuin achter het dier. In het eindbeeld is geen enkele pixel uitgebeten en is 0,13% vrijwel zwart.

**Houding.** De pose van fase 5.1 had de voeten te dicht bijeen voor een looppas. [stap.py](../../tools/mammoet/stap.py) voegt een vormsleutel `stap` toe; `rust` en `houding` blijven gelijk. De voetafstanden passen alleen bij een paslengte van 1,32 m: een trage, grazende gang. De achtervoet landt dan bijna in de afdruk van de voorvoet.

## Voetcontact

Gemeten met [controle.py](../../tools/wereld/controle.py), zie [contact.json](contact.json).

- De zolen liggen gemiddeld precies op de bodem van de afdruk. Door de oneffen bodem zit er plaatselijk tot 12 mm lucht onder, diep in de afdruk en niet zichtbaar.
- De sneeuwrand ligt rond de voorvoeten 10 tot 14 cm boven de zool. Bij de achtervoeten zakt hij plaatselijk tot 1 à 2 cm, waar eerdere stappen de sneeuw al hebben platgedrukt.
- De slurf blijft 8 cm boven de sneeuw.

## Geheugen

| Render | Tijd | Piek RAM van Blender | Videogeheugen | Laagste vrije RAM |
|---|---|---|---|---|
| Fase 5.1, F12, alleen mammoet | 162 s | 24,5 GB | 10,7 GB | 0,1 GB |
| Eindbeeld, achtergrond | 54 s | 22,3 GB | 10,2 GB | 2,6 GB |
| Eindbeeld, F12 in venster | 136 s | 18,9 GB | 11,7 GB | 8,6 GB |
| Landschap | 25 s | 8,1 GB | 5,1 GB | 16,8 GB |
| Preview met lichte vacht, 1280 breed | 12 tot 14 s | 8 tot 9 GB | 6,2 tot 6,4 GB | 16 GB |

Videogeheugen is van de hele pc. Alle waarden staan in [meting.json](meting.json).

De winst komt van [bak.py](../../tools/vacht/bak.py). Dat rekent de vacht een keer uit, laag voor laag, en bewaart kale haren. Blender hoeft ze bij het renderen niet meer op te bouwen. Aantal en dikte van de haren zijn die van v014. Gras, struiken en keien zijn instances. Het terrein is alleen rond de mammoet fijn (12 mm) en wordt verder weg grover.

Landschap en mammoet passen samen in een render. Afzonderlijke lagen en EXR-compositing waren dus niet nodig. Een noodrem in de scripts stopt de render onder 1,5 GB vrij werkgeheugen; bij F12 in het venster werkt die niet.

## Zelf renderen

Open `models/local/steppe-v001.blend` en druk op F12. Het werkvenster toont 10% van de vacht, de render alles. Zonder venster, met noodrem:

```
blender -b models/local/steppe-v001.blend --python-exit-code 1 -P tools/wereld/render.py -- renders/fase6a/eind/steppe.png
```

Alles opnieuw opbouwen vanaf v014:

```
blender -b models/local/mammoth-v014-houding.blend --python-exit-code 1 -P tools/mammoet/stap.py -- models/local/mammoth-v014-stap.blend
blender -b models/local/mammoth-v014-stap.blend --python-exit-code 1 -P tools/vacht/bak.py -- models/local/mammoet-bak-vol.blend
blender -b models/local/mammoth-v014-stap.blend --python-exit-code 1 -P tools/vacht/bak.py -- models/local/mammoet-bak-licht.blend .10 2.8
blender -b --factory-startup --python-exit-code 1 -P tools/wereld/scene.py -- models/local/steppe-v001.blend --camera C --dier models/local/mammoet-bak-vol.blend --kijkdier models/local/mammoet-bak-licht.blend --breed 1920 --samples 256 --fijn .012 --ruw .2 --grens .012
```

De `.blend`-bestanden staan niet op GitHub. Houd zelf een back-up bij.

## Onderdelen voor andere werelden

De techniek staat in `tools/wereld/`, de getallen van deze steppe alleen in [mammoetsteppe.py](../../tools/wereld/profielen/mammoetsteppe.py).

| Onderdeel | Bestand | Belangrijkste knoppen |
|---|---|---|
| Terrein | `terrein.py` | zaad, heuvels, geulen, wind, `--fijn` |
| Sneeuwophoping | `terrein.py`, `sneeuwtop` | dikte, duinen, kale plekken, sastrugi, ribbels |
| Voetafdrukken | `afdruk.py` | omtrek, diepte, rand, ouderdom, paslengte |
| Sneeuw, ijs, rots | `stoffen.py` | kleuren, doorschijnen, glinstering, helder ijs |
| Rotsen | `rotsen.py` | zaad, aantal vlakken, platheid |
| Begroeiing | `begroeiing.py` | hoogte, dichtheid, knikken, wind |
| Rivier | `terrein.py` en `ijs` in `stoffen.py` | ligging, breedte, bochten, oever |
| Bergen | `bergen.py` | hoogte, afstand, erosie, zaad |
| Luchtdiepte en nevel | `lucht` in `stoffen.py` | zicht, nevellaag, kleuren |
| Winterlicht | `licht.py` | zonnestand, hemel, wolken |

Voor een nieuwe wereld kopieer je het profiel, verander je de getallen en geef je `--profiel naam` mee. `scene.py` gaat nu nog uit van een dier dat naar -x loopt, met vier voeten en de zolen op z = 0. Voetafdrukken weten zelf niets van een mammoet. Een landschap zonder rivier of sneeuw vraagt nog aanpassing.

A.N.T. Landscape vermeldt op de [extensiepagina](https://extensions.blender.org/add-ons/antlandscape/) Blender 4.2 en nieuwer. Ik heb de add-on niet gedownload of getest: het eigen terrein heeft bodem en sneeuw apart nodig en volgt de camera, en daar hangt nu niets van de add-on af.

## Bewijs, analogie en ontwerp

- **Bewijs.** DNA uit bodemmonsters laat voor het laatste glaciale maximum een vrij gelijkmatige steppetoendra zien, koud en droog, met meer kruiden dan grassen ([Wang e.a. 2021](https://www.nature.com/articles/s41586-021-04016-x)). Houtige struiken namen in Yukon pas later sterk toe ([PMC8654998](https://pmc.ncbi.nlm.nih.gov/articles/PMC8654998)). Daarom geen bomen en weinig struiken. Ik las hiervan samenvattingen, niet de volledige artikelen.
- **Analogie.** Vorm van sastrugi en opgewaaide sneeuw volgt foto's op Wikimedia Commons, alleen als observatie. Voor winters gras en rivierijs leverde dezelfde zoektocht geen bruikbare foto's op; die vormen komen uit algemene kennis.
- **Ontwerp.** Dikte van de sneeuw, ligging van rivier en bergen, kleur van het gras en de zonnestand. Verdorde kruiden ontbreken nog, terwijl ze volgens het DNA talrijk waren.

## Beoordeling

Twee verbeterrondes na de eerste volledige render. Ronde 1: meer licht op kop en oog, lichtere wolken, donkerder ijs, scherpere korst, geen stippelruis. Ronde 2: rustiger belichting, grotere ijsvlakken, meer kale plekken en voorgrondgras.

Wat nog niet goed is:

- De linker bergen zijn te rond, met een korrelige overgang tussen rots en sneeuw.
- De rivier is een smalle strook. Scheuren in het ijs zijn vanaf deze camera niet te zien.
- De nevel is nauwelijks zichtbaar en de lucht is vrij leeg.
- Kop en oog liggen in de schaduw. Het oog is klein, met een zwakke reflectie.
- Bevroren bodem is vooral ver weg te zien, niet dichtbij.
- De stenen in de voorgrond hebben weinig scherp detail.
