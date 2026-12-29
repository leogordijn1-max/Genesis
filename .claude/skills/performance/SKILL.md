---
name: performance
description: Rendertijd meten en gericht besparen op lokale hardware
disable-model-invocation: true
---

Lees CLAUDE.md en gebruik de vraag of het bestandspad uit de invoer. Neem een eerder opgeslagen versie als uitgangspunt als die beschikbaar is. Benoem ontbrekende informatie en onderscheid een lesplan van uitgevoerd werk.

## Wat Genesis al heeft

`python tools/genesis/zoek.py render` en docs/genesis/efficientie.md geven de metingen van de vaste pc. Bij volle vacht is werkgeheugen de grens, niet de videokaart. Bakken, instances en `--pixel 1.5` spaarden zonder zichtbaar verlies. Laat `genesis.meten.meet` de render meten; die heeft ook de noodrem.

## Voorbereiding

Gebruik de eigen hardwaregegevens. Kies drie frames met verschillende zichtbare haardichtheid. Meet koude start en herhaalde renders apart. Leg engine, objectaantal, resolutie, samples en tijd vast.

## Oefening

Vergelijk eerst zonder haar, met onderwol en met volledige vacht. Varieer daarna één factor zoals aantal haarcurves, schaduwen of samples. Gebruik dezelfde camera. Meet piekgeheugen indien beschikbaar.

## Controle

Geef minimum, mediaan en maximum. Schat de totale tijd uit het aantal frames en rapporteer onzekerheid. Adviseer één besparing met de kleinste zichtbare schade. Upload niets.

Geef als afsluiting de belangrijkste waarneming met onderbouwing, één concrete handeling die de maker zelf kan proberen en een criterium om de uitkomst te vergelijken. Leg een experiment alleen op verzoek vast.
