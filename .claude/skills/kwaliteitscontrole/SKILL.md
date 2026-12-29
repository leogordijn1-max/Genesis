---
name: kwaliteitscontrole
description: Model, vacht, wereld of eindbeeld controleren met metingen en echt bekeken beelden
disable-model-invocation: true
---

Invoer is een bestand of versie. Een meting vervangt het kijken niet, en kijken vervangt de meting niet.

## Meten

| Wat | Opdracht |
|---|---|
| Bibliotheek | `python tools/genesis/toets.py` |
| Net, maat, voeten, doorsteek | `blender -b DIER.blend --python-exit-code 1 -P tools/genesis/keuring.py -- UIT.json --wezen NAAM --delen slagtand.L` |
| Doorsnijdende huid | `tools/retopo/diagnose.py` |
| Haarwortels en kruisingen | `tools/vacht/controle_vacht.py` (tand- en oogplekken van de mammoet) |
| Voeten in de sneeuw | `tools/wereld/controle.py` (voeten van de mammoet) |
| Tijd en geheugen | `meting.json` naast elke render |

Alles met een `overgeslagen` regel is niet gecontroleerd. Meld dat zo.

## Kijken

1. Open de beelden echt. Kan dat niet, zeg het en geef alleen de metingen.
2. Volgorde: silhouet klein bekeken, massa en gewicht, contact met de grond, gezicht en ogen, oppervlak, licht, achtergrond.
3. Bekijk ook uitsneden op volle grootte: oog, voet, rand van de vacht tegen de lucht, voorgrond.
4. Vergelijk met de vorige versie bij dezelfde camera, hetzelfde licht en dezelfde instellingen.

## Oordeel

Geef hooguit drie bevindingen op volgorde van zichtbare invloed. Zeg per punt of het een fout is, een beperking of een smaakkeuze. Noem wat goed is en moet blijven. Sluit af met een handeling die de maker zelf kan doen.
