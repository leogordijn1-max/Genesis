---
name: creature-rigging
description: Een eigen skelet en eenvoudige IK-test voorbereiden
disable-model-invocation: true
---

Lees CLAUDE.md en gebruik de vraag of het bestandspad uit de invoer. Neem een eerder opgeslagen versie als uitgangspunt als die beschikbaar is. Benoem ontbrekende informatie en onderscheid een lesplan van uitgevoerd werk.

## Wat Genesis al heeft

Een volledige rig van de mammoet, gemaakt in fase 8A ([verslag](../../../docs/fase8a/README.md)). De bouwers staan in `tools/rig`, de getallen in `tools/rig/profielen/mammoet.py`. Zoek met `python tools/genesis/zoek.py beweging`. Deze skill geeft les met een eigen kleine rig; wil de maker een complete rig laten maken, gebruik dan `/creature-rig-bouwen`.

## Voorbereiding

Plaats in Edit Mode botten op gemarkeerde gewrichten. Scheid root, bekken en borst. Laat de slurfketen aan de kop beginnen. Controleer lokale botassen en pas namen met .L en .R consequent toe.

## Oefening

Test één poot met een voetdoel en pooldoel buiten de vervormende keten. Kies de ketenlengte zo dat de romp niet meedraait. Beperk invloed op de slagtanden tot de kop.

## Controle

Verplaats de romp met stilstaand doel. Controleer knierichting en voetcontact, daarna één slurfbocht. Corrigeer gewichten voor je extra controllers toevoegt.

Geef als afsluiting de belangrijkste waarneming met onderbouwing, één concrete handeling die de maker zelf kan proberen en een criterium om de uitkomst te vergelijken. Leg een experiment alleen op verzoek vast.
