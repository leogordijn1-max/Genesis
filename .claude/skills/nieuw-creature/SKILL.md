---
name: nieuw-creature
description: Een nieuw realistisch of fantasiewezen starten vanuit de Genesis-bibliotheek
disable-model-invocation: true
---

Lees CLAUDE.md en docs/genesis/README.md. Lees niet de hele repository: zoek per stap met `python tools/genesis/zoek.py WOORD`. Invoer is een naam of beschrijving van het wezen.

## Eerst vaststellen

1. Vraag alleen wat je niet zelf kunt afleiden: welk dier of welke mix, stilstaand beeld of later bewegen, en welk moment in beeld. Stel hooguit drie vragen.
2. Draai `zoek.py --profielen`. Zet de ledematen, bedekking en harde delen van het wezen naast de lijst. Alles met `open` moet eerst gebouwd worden. Meld dat meteen, met de proef uit docs/genesis/uitbreidingen.md.
3. Scheid per kenmerk fossiel bewijs of waarneming, analogie en eigen keuze. Bij fantasie: noem het levende dier dat het gewicht op die manier draagt.
4. Maak het profiel in `tools/genesis/profielen/creatures`, met mammoet.py als voorbeeld en `STATUS = "concept"`. Draai `toets.py gegevens`.

## Volgorde

| Stap | Techniek | Klaar als |
|---|---|---|
| Maten en vorm | verhoudingen, sdf-vorm, vormbouw | keuring slaagt, silhouet herkenbaar in klei |
| Net en UV | ringennet, net-herstel, uv | gesloten ringen bij elk gewricht, geen zichtbare doorsnijding |
| Huid en ogen | rimpelveld, huidkaart, huidstof, ogen | close-up van oog en een huidgebied bekeken |
| Bedekking | vacht of een nieuw systeem | alle lagen bekeken bij strijklicht en tegenlicht |
| Houding en bakken | houding, vacht-bakken | contact met de grond gemeten |
| Wereld en beeld | wereld, licht, camera | eindbeeld bekeken op volle grootte |
| Speelbaar, op verzoek | unreal-overdracht, realtime-vacht, groom-haperingen, prestatiemeting | invoertoetsen slagen en het wezen past in het budget van docs/fase7.5b |

Bij een les voert de maker de vormstap zelf uit. Op verzoek schrijf je de vormklasse. Gebruik geen gedownloade modellen. Neem de mammoet niet als basisvorm: neem de werkwijze over, niet de getallen.

## Afronden per stap

Bewaar een nieuwe versie, draai de keuring, open de beelden echt en noem een ding dat beter moet. Ga pas daarna verder. Geleerd wat er nog niet stond? Gebruik `/kennis-toevoegen`.
