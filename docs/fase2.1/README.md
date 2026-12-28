# Fase 2.1 · gerichte correcties aan huid en UV's

Resultaat: `mammoth-v007-retopo.blend` en de testkopie `mammoth-v007-vervormtest.blend`. v006 is niet aangepast. Het net is hetzelfde: 8.256 vierkanten, dezelfde nummering, 3 Multires-lagen. 8,2% van de punten op laag 3 is verplaatst en 89,2% van de UV-vlakken is ongewijzigd. De .blend-bestanden blijven lokaal.

Blender 5.3.1, Cycles op de CPU, 8 tot 12 samples, Intel Core 7 150U met 32 GB. Gemeten op 28 december 2026.

## Wat waren die 848 en 737?

De 848 paren zijn **echt**. Alle 848 bestaan ook op laag 3, dus het zijn geen meetfouten van de grove laag.

| Plek | Paren op laag 1, v006 | v007 |
|---|---|---|
| Slurfpunt | 512 | 0 |
| Slurf en slagtandkas | 190 | 0 |
| Ooraanzet | 98 | 0 |
| Staartwortel | 48 | 0 |
| Oogleden | 0 | 0 |

De 737 omgeklapte vlakken waren **deels een meetfout**. De oude methode vergeleek de huid met het projectiedoel, en alleen op de rechterhelft. Dat doel klopt zelf niet in smalle holten. Ik kon het getal 737 niet precies namaken: mijn hertelling geeft er 1.029, waarvan 405 echt fout zijn (slurf en kas 238, oor 97, staart 70). De rest is meetfout, vooral bij oor en slurfpunt. Gebruik de oude telling niet meer: op v007 geeft ze 1.299, waarvan er 9 echt fout zijn.

De nieuwe maat heeft geen doel nodig. Ga vanaf elk vlak een haar naar buiten en tel hoe vaak je in het lijf zit. Dat hoort nul keer te zijn.

## Probleemkaart

![Per paar v006 links en v007 rechts. Rood is een echte fout, geel is contact, blauw is verborgen](probleemkaart.jpg)

- **Rood, echte fout**: zichtbaar en omgeklapt, scherp gevouwen of door andere huid heen.
- **Geel, contact**: twee plooien die elkaar raken, minder dan 2,5 mm diep.
- **Blauw, verborgen**: van buiten niet te zien.

De kaart mist één soort schade: de kam van tandjes naast de slagtandkas en onder het oor. Die doorsnijdt niets, maar is in strijklicht goed te zien. Kijk dus altijd ook naar beelden.

## Voor en na, in rust

![Per paar v006 links en v007 rechts](voor-na-rust.jpg)

Geteld op laag 3. Een paar op laag 1 valt daar uiteen in veel kleine paren, vandaar de hogere aantallen.

| Plek | Doorsnijdende paren | Echte fout (vlakken) | Contact | Verborgen |
|---|---|---|---|---|
| Slurfpunt | 12.981 → 14 | 845 → 7 | 531 → 9 | 819 → 1 |
| Slurf en slagtandkas | 3.526 → 0 | 403 → 40 | 517 → 0 | 1.317 → 0 |
| Ooraanzet | 2.788 → 0 | 202 → 0 | 288 → 0 | 269 → 0 |
| Staartwortel | 1.972 → 0 | 123 → 0 | 203 → 0 | 215 → 0 |
| Oogleden | 0 → 0 | 20 → 0 | 0 → 0 | 0 → 0 |
| Elders | 9 → 9 | 0 → 0 | 0 → 0 | 39 → 39 |
| **Totaal** | **21.276 → 23** | **1.593 → 47** | **1.539 → 9** | **2.659 → 40** |

## Voor en na, in beweging

![Slurf, kas opzij en van voren, knipperen, oor en achterpoot. Per paar v006 links en v007 rechts](voor-na-beweging.jpg)

| Houding en plek | Doorsnijdende paren | Echte fout (vlakken) |
|---|---|---|
| Slurf: slurfpunt | 6.430 → 2 | 619 → 5 |
| Slurf: slagtandkas | 2.025 → 134 | 585 → 247 |
| Slurf: ooraanzet | 2.967 → 0 | 242 → 0 |
| Oor: ooraanzet | 703 → 47 | 324 → 27 |
| Knipperen: oogleden | 657 → 654 | **322 → 437** |
| Achterpoot: staartwortel | 1.688 → 0 | 112 → 0 |
| Voorpoot: elleboog en romp | 55 → 55 | 55 → 55 |
| Achterpoot: knie en romp | 43 → 43 | 33 → 33 |

Bij het knipperen drukken de oogleden op elkaar. Het aantal vlakken dat als fout telt, is daar gestegen. Op het beeld zie ik geen verschil met v006, maar volgens de meting is het geen verbetering.

De gladde plooien houden hun volume: de slurfhouding verandert het hele dier 0,01%. De heup verliest nog steeds 1,97%. Dat wacht op de rig.

## UV's

![UV-blad van v006 links en v007 rechts. Rood is overlap, oranje is uitrekking of krimp](uv.jpg)

| | v006 | v007 |
|---|---|---|
| Overlap in de pixeltelling van fase 2 | 0,271% | 0,0025% |
| Overlappende paren vlakken, exact | 132 | 15 |
| Grootste rek op zichtbare huid | 11,31× | 7,39× |
| Grootste rek in holten | 4,33× | 7,82× |
| Huidvlakken met meer dan 2× rek | 40 | 26 |
| Eilanden | 24 | 26 |

Waar zat het?

- **Overlap: 111 van de 132 paren zaten bij de kaakhoeken**, links en rechts. Dat is zichtbare huid. Twee stukken huid zouden daar dezelfde textuur krijgen. Ik heb twee lapjes van 12 en 13 vlakken losgemaakt en vrij neergelegd.
- **Staart**: in de naad ontbrak één ribbe bij de wortel. Daardoor kon de buis niet openklappen en lag hij dubbel. Met die ribbe erbij is de grootste rek 1,76×.
- **Rek van 11×**: twee vlakken bij de slagtandkas.

De correctie van de vorm heeft de rek op twee plekken vergroot. Bij de slagtandkas gaan 20 vlakken boven 2× (was 8) en bij de ooraanzet 6 (was 2). Het zijn kleine vlakken diep in de plooi.

De proefbak van 2048 pixels slaagt voor en na: het blad is gevuld en 99,9% van de normalen wijst naar buiten. De haarproef met 6.000 haren volgt nog steeds elke houding.

## Hoe het gecorrigeerd is

1. **Spannen.** Vergeet de foute plek en leg hem als strakke huid terug tussen de goede randen.
2. **Uit elkaar.** Huid die te dicht bij andere huid ligt, wijkt aan beide kanten evenveel. In de slurfplooi werkte dat niet: daar gaat de plooi in één vaste richting open.
3. **Terugschrijven** in Multires, met het basisnet op dezelfde plek mee.

Ronde 1 loste oor en staart op, maar maakte het ooglid iets slechter (20 → 28 vlakken). Ronde 2 herstelde dat en opende de slurfpunt verder.

De nieuwe vorm in de plooien is mijn ontwerpkeuze. Grootste afstand tot de huid van v006, met tussen haakjes waar 95% binnen blijft: staartwortel 82 mm (61), slurfpunt 32 mm (24), oor 25 mm (14), slagtandkas 22 mm (12) en oogleden 1 mm (0,6). Bij de staart was de oude huid 18 cm door zichzelf heen gevouwen.

## Wat overblijft

De twee rondes zijn op. Dit is niet verder aangepast:

1. **Gladgestreken strook op de slurf** naast de slagtandkas. De slurfplooien stoppen daar te plotseling, met fijne streepjes aan de onderkant. In een kale close-up valt dit op. Dit is het belangrijkste punt voor de fase met huiddetail.
2. **Slagtandkas bij een sterke slurfbocht**: 134 paren in het donkere hoekje tussen slurf en kas. In rust zijn er nog 40 scherpe vlakken langs de rand.
3. **Slurfpunt**: 14 paren en flauwe strepen onderin de plooi.
4. **Onderrand van het oor**: één klein hoekje.
5. **Gesloten oogleden**: contact tussen boven- en onderlid. Oplossen met een correctievorm in de rig.
6. **UV**: 15 kleine overlappende paren in plooihoeken: 9 bij de kas, 6 bij de kaakhoek en romp. Plaatselijk rek tot 7,4×.
7. **Elders**: 9 verborgen paren, ongewijzigd.
8. **Heupvolume**: voor de riggingfase.

## Lessen voor je eigen dier

- **Een telling is geen oordeel.** Zoek eerst uit wat je meet. Hier was een deel van de fouten een fout in de meting, en de lelijkste schade werd niet geteld.
- **Laat ruimte in een plooi.** Huid die elkaar in rust al raakt, gaat bij elke beweging door elkaar heen.
- **Een buis heeft een volledige naad nodig**, van opening tot einde. Eén vergeten ribbe is genoeg om een staart, hoorn of tentakel dubbel te vouwen.
- **Strijklicht is je beste controle.** Zet één lamp bijna evenwijdig aan de huid en gebruik grijs materiaal.

Oefening: open v007, kies in de UV Editor de staart en verwijder de bovenste naadribbe onder de staart. Druk op Unwrap en kijk wat er gebeurt. Doe dit in een kopie.

## Opnieuw bouwen

```powershell
$b = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $b -b models/local/mammoth-v006-retopo.blend --python-exit-code 1 -P tools/retopo/diagnose.py -- cache/v006.npz --oud
& $b -b models/local/mammoth-v006-retopo.blend --python-exit-code 1 -P tools/retopo/herstel.py -- cache/ronde1.blend --diagnose cache/v006.npz
& $b -b cache/ronde1.blend --python-exit-code 1 -P tools/retopo/diagnose.py -- cache/ronde1.npz
& $b -b cache/ronde1.blend --python-exit-code 1 -P tools/retopo/herstel.py -- cache/ronde2.blend --ronde 2 --diagnose cache/ronde1.npz
& $b -b cache/ronde2.blend --python-exit-code 1 -P tools/retopo/uvherstel.py -- cache/nieuw.blend
& $b -b cache/nieuw.blend --python-exit-code 1 -P tools/retopo/vervorm.py -- cache/nieuw-vervormtest.blend
& $b -b cache/nieuw.blend --python-exit-code 1 -P tools/retopo/strijk.py -- cache/beelden
```

Maak eerst de map `cache` aan.

| Script | Taak |
|---|---|
| `diagnose.py` | deelt problemen in soorten in, in rust of in een houding (`--frame`) |
| `herstel.py` | de twee correctierondes |
| `uvherstel.py` | meet en corrigeert de UV's plaatselijk |
| `strijk.py` | vaste close-ups met strijklicht, of als probleemkaart (`--kaart`) |

Meetgegevens: [diagnose.json](diagnose.json), [vervorming.json](vervorming.json), [uv.json](uv.json) en [haar.json](haar.json).
