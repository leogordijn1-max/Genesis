# Fase 6B · Cinematic Photorealism

Klaar voor de gezamenlijke eindbeoordeling. Dezelfde mammoet (v014) en dezelfde camera C als in [fase 6A](../fase6a/README.md), nu met winterse verfijning. Alle vormen, materialen, wolken en bergen komen uit eigen scripts. Er is niets gedownload.

![Eindbeeld](eindbeeld_4k.jpg)

Dit beeld is echt 3840x2160 gerenderd, niet vergroot. Er is ook een [versie in 1920x1080](eindbeeld_1080.jpg).

## Vergelijkingen

Per vergelijking is de camera gelijk. Links of boven staat oud, rechts of onder nieuw.

| Beeld | Wat verschilt |
|---|---|
| [6A en 6B](verg_6a_6b.jpg) | alles |
| [Bergen](verg_bergen.jpg) | oude bergen in de nieuwe wereld |
| [Belichting](verg_licht.jpg) | licht en afwerking van 6A in de nieuwe wereld |
| [Vacht zonder en met sneeuw](verg_sneeuw.jpg) | alleen de sneeuw en het vocht op de haren |
| [Adem](verg_adem.jpg) | alleen de ademcondens |
| [Voorgrond](verg_voorgrond.jpg) | kale grond, gruis, korst en kruiden |
| [Landschap zonder mammoet](landschap.jpg) | geen vergelijking |
| [Gezicht](verg_gezicht.jpg) | drie belichtingen met volle vacht; de derde is gekozen |
| [Brandpunt](verg_brandpunt.jpg) | 50 mm en 85 mm, 10% vacht, tussenstand |
| [Afwerking](verg_kleur.jpg) | drie ontwikkelingen van hetzelfde licht, 10% vacht, tussenstand |

## Keuzes

**Licht.** De zon staat nog op 6,5 graden, maar 24 graden verder opzij dan in 6A. Zo strijkt hij langs wang en slurf. Sneeuwlicht mag vaker weerkaatsen (6 in plaats van 3 keer). Buiten beeld staat een grote, zachte wolkenpartij die de schaduwkant vult en in het oog spiegelt. Er is geen losse lamp op het gezicht gezet.

**Camera.** 50 mm. Bij 85 mm drukken de bergen tegen kop en rug. Bij 50 mm steekt de kop vrij boven de bergkam uit.

**Afwerking.** AgX, iets koelere witbalans en een lichte contrastcurve. Geen gloed, lensvlekken, kleurranden of verscherping. In het eindbeeld is geen pixel uitgebeten.

## Metingen

| Render | Tijd | Piek RAM van Blender | Videogeheugen | Laagste vrije RAM |
|---|---|---|---|---|
| 6A, 1920x1080 | 54 s | 22,3 GB | 10,2 GB | 2,6 GB |
| 6B, 1920x1080, tot 512 samples | 133 s | 17,3 GB | 11,1 GB | 6,9 GB |
| 6B, 3840x2160, tot 320 samples | 319 s | 18,9 GB | 11,7 GB | 6,2 GB |

Alle 5,2 miljoen haren staan erin, met dezelfde dikte als v014. Er waren geen aparte tegels nodig. Het videogeheugen zit bij 4K bijna vol (12 GB): sluit andere zware programma's. De noodrem stopt achtergrondrenders onder 1,5 GB vrij werkgeheugen; bij F12 in het venster werkt die niet. Alle waarden staan in [meting.json](meting.json).

Voetcontact, zie [contact.json](contact.json): zolen gemiddeld 0,3 tot 0,4 mm van de bodem van de afdruk, plaatselijk tot 12 mm lucht. De slurf blijft 8 cm boven de sneeuw.

Het profiel van fase 6A geeft met de nieuwe code hetzelfde beeld (gemiddeld verschil 0,02 van 255). Voorwaarde is de bewaarde bergkaart `berg_a57a1a5c21.npy`. Die is gemaakt vóór de laatste wijziging in `bergen.py`. Wie 6A helemaal opnieuw uitrekent, krijgt een andere verre bergketen. De kaart zit in de lokale back-up; `steppe-v001.blend` bevat de goede bergen al.

Bouwen en renderen in één stap is met de volle vacht te zwaar: de noodrem stopte dat drie keer, met nog 0,4 tot 1,4 GB vrij. Bewaar daarom eerst een `.blend` met `--kijkdier` en render dat bestand.

## Onderdelen

De techniek staat los van de getallen. Alle keuzes voor deze winter staan in [mammoetsteppe_winter.py](../../tools/wereld/profielen/mammoetsteppe_winter.py).

| Onderdeel | Bestand | Wat het doet |
|---|---|---|
| Snow accumulation en fur weathering | [sneeuw.py](../../tools/vacht/sneeuw.py) | zes maskers, sneeuw langs een deel van elke haar, korrels in plukjes, natte haren bij de voeten. Verandert geen haar en duurt 51 s |
| Breath condensation | `adem` in [weer.py](../../tools/wereld/weer.py) | deeltjes uit de neusgaten, vertraging, wind, wervels, oplossen; klein volumebestand |
| Spindrift | `stuif` en `kristallen` in [weer.py](../../tools/wereld/weer.py) | slierten vlak boven de sneeuw, springende korrels, zwevende ijskristallen |
| Atmospheric depth | `lucht` in [stoffen.py](../../tools/wereld/stoffen.py), `luchten` in [scene.py](../../tools/wereld/scene.py) | eigen zicht en dalnevel per bergketen |
| Procedural cloud generation | `wolken` in [licht.py](../../tools/wereld/licht.py) | sluierlagen met een zonkant en een schaduwkant |
| Terrain weathering | [gebergte.py](../../tools/wereld/gebergte.py), `kaal` en `korst` in [terrein.py](../../tools/wereld/terrein.py), [detail.py](../../tools/wereld/detail.py) | hoekige toppen, geulen, puin, sneeuwmaskers; vrijgeblazen grond, gebroken korst, gruis en kruiden |
| Cinematic color management | [kleur.py](../../tools/wereld/kleur.py) | belichting, witbalans, AgX en curve |

Weer en voorgrond zijn uit te zetten: `--zonder ADEM,STUIFSNEEUW,KRISTALLEN`, `--detail oud`, `--bergen oud`.

## Wat werkte en wat niet

| Poging | Uitkomst | Waarom |
|---|---|---|
| Bergen door optillen en insnijden | mislukt | gaf tafelbergen: elke wand kreeg dezelfde maximale helling |
| Bergen uit schuine vlakken, daarna water | werkt | graten en ongelijke flanken zitten al in de vorm, water voegt alleen geulen toe |
| Rotsbanken en fijne ribbels op grote afstand | mislukt | werden horizontale schubben |
| Waas met dezelfde kleur als de lage nevel | mislukt | was donkerder dan de lucht, waardoor de bergen zwaar bleven |
| Kale plekken door sneeuw weg te halen | mislukt | leken kuilen; wind blaast verhogingen vrij, dus de grond komt nu mee omhoog |
| Sneeuw als eigenschap van elke haar | werkt | de vacht blijft zichtbaar en hoeft niet opnieuw gekamd of berekend |
| Volumes zonder volumestuitering | mislukt | adem werd zwart |
| Licht beoordelen met 10% vacht | misleidend | met de volle vacht viel het gezicht veel donkerder uit |

Lessen uit de bronnen: sneeuwresten die vastzitten in de vacht ([War for the Planet of the Apes](https://www.artofvfx.com/war-for-the-planet-of-the-apes-erik-winquist-vfx-supervisor-weta-digital/)), kleine heldere ijsdeeltjes en meerdere lagen stuifsneeuw ([Everest](https://www.artofvfx.com/everest-dadi-einarsson-vfx-supervisor-rvx/)), en maskers uit helling, hoogte, kromming en richting ([SideFX](https://www.sidefx.com/docs/houdini/nodes/cop/heightfield_maskbyfeature.html)).

## Bewijs, analogie en ontwerp

- **Bewijs.** De steppetoendra had volgens bodem-DNA veel kruiden, zie de bronnen bij fase 6A. Daarom staan er nu verdorde kruiden.
- **Analogie.** Sneeuw op de vacht, smeltend rond het warme oog, en ademcondens volgen wat je bij levende dieren in de kou ziet.
- **Ontwerp.** Hoeveelheid sneeuw, vorm van de bergen, wolken, wind en zonnestand.

## Wat nog niet goed is

- De adem is als wolkje te zien vóór het voorbeen, maar valt vlak bij de slurfpunt weg tegen de witte sneeuw.
- Stuifsneeuw legt een egale waas over de voorgrond. Losse slierten zijn nauwelijks te herkennen en de donkere grond verliest contrast.
- De voorgrondstenen zijn van dichtbij nog vrij glad.
- Gebroken sneeuwkorst is vanaf deze camera nauwelijks zichtbaar.
- De verre derde bergketen gaat schuil achter de tweede.
- De sneeuw op de voorgrond is lichter en vlakker dan in 6A: minder blauwe schaduw, minder windribbels. Dat is de prijs van het beter belichte gezicht.
- Op de flank vormen enkele besneeuwde lokken gladde witte strepen.

## Zelf renderen

Open `models/local/kijk-steppe-v002.blend`. Het werkvenster toont 10% van de vacht, F12 rendert alles. Met noodrem, zonder venster:

```
blender -b models/local/steppe-v002.blend --python-exit-code 1 -P tools/wereld/render.py -- renders/fase6b/eind_4k.png --breed 3840 --samples 320 --exr
```

Opnieuw opbouwen:

```
blender -b --factory-startup --python-exit-code 1 -P tools/vacht/sneeuw.py -- models/local/mammoet-bak-vol.blend models/local/mammoet-winter-vol.blend --sneeuw .85 --warm=-1.93,-.53,2.5,.10
blender -b --factory-startup --python-exit-code 1 -P tools/vacht/sneeuw.py -- models/local/mammoet-bak-licht.blend models/local/mammoet-winter-licht.blend --sneeuw .85 --warm=-1.93,-.53,2.5,.10
blender -b --factory-startup --python-exit-code 1 -P tools/wereld/scene.py -- models/local/steppe-v002.blend --profiel mammoetsteppe_winter --licht gezicht_zon --camera C --dier models/local/mammoet-winter-vol.blend --kijkdier models/local/mammoet-winter-licht.blend --fijn .012 --breed 1920 --samples 512 --grens .009 --ruw .2
```

De `.blend`-, EXR- en volumebestanden staan niet op GitHub.
