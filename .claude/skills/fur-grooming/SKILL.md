---
name: fur-grooming
description: Een lichte, gelaagde vacht op een proefvlak maken
disable-model-invocation: true
---

Lees CLAUDE.md en gebruik de vraag of het bestandspad uit de invoer. Neem een eerder opgeslagen versie als uitgangspunt als die beschikbaar is. Benoem ontbrekende informatie en onderscheid een lesplan van uitgevoerd werk.

## Wat Genesis al heeft

De generator in `tools/vacht` werkt op elk dier met vierhoeken en UV's: `python tools/genesis/zoek.py vacht` en docs/fase5/hergebruik.md. Maak een profiel, geen nieuwe code. Geleerd: verhoog de dichtheid tot de gemiddelde kleur niet meer verandert, geef de kap een stroomrichting, houd de staart als eigen groep en beoordeel licht nooit met tien procent van de haren.

## Voorbereiding

Kies een schouderpatch op de huid met UV's. Maak Hair Curves gekoppeld aan de huid. Kam enkele gidsen met de groeirichting mee. Houd neus, oogleden en de rand van de slagtanden vrij met een masker.

## Oefening

Test eerst korte onderwol, daarna een aparte laag langere dekharen. Gebruik Interpolate Hair Curves, variatie in lengte en beperkt Clump. Houd de zichtbare viewportdichtheid laag. Maak per laag een aparte render.

## Controle

Controleer het silhouet tegen licht en donker, de haarwortels tijdens buigen en de tijd per render. Beoordeel ook een uitsnede zonder denoising. Breid pas daarna het oppervlak uit.

Geef als afsluiting de belangrijkste waarneming met onderbouwing, één concrete handeling die de maker zelf kan proberen en een criterium om de uitkomst te vergelijken. Leg een experiment alleen op verzoek vast.
