---
name: retopology
description: Een vervormbare huid met gerichte ringen voorbereiden
disable-model-invocation: true
---

Lees CLAUDE.md en gebruik de vraag of het bestandspad uit de invoer. Neem een eerder opgeslagen versie als uitgangspunt als die beschikbaar is. Benoem ontbrekende informatie en onderscheid een lesplan van uitgevoerd werk.

## Wat Genesis al heeft

`python tools/genesis/zoek.py topologie` toont het ringennet, de reparatie en waarom QuadriFlow is afgevallen: nul gesloten ringen tegen 88 tot 100 procent. Geleerd: een aftakking begint als rechthoek met polen op de hoeken, elk gewricht krijgt drie ringen, detail gaat per Multires-laag en haren horen op de basisvorm. Strijklicht laat fouten zien die een draadmodel verbergt.

## Voorbereiding

Bewaar de sculpt als projectiedoel. Markeer ooglid, kaakhoek, slurfbochten en gewrichten. Begin met een halve laag quads, Mirror met clipping en Shrinkwrap met kleine offset. Controleer op projectie door dunne oren.

## Oefening

Bouw één gesloten ring rond de slurf en extrudeer langs de as. Voeg aan weerszijden van één buigpunt een steunring toe. Houd polen buiten het vouwgebied.

## Controle

Vergelijk rust en buiging in wireframe. Controleer normals, open naden, doorsnijding en verlies van doorsnede. Geef aan waar een extra ring aantoonbaar helpt.

Geef als afsluiting de belangrijkste waarneming met onderbouwing, één concrete handeling die de maker zelf kan proberen en een criterium om de uitkomst te vergelijken. Leg een experiment alleen op verzoek vast.
