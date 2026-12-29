---
name: vormcheck
description: Beoordeel een zelfgemaakte Blender-blockout in vier aanzichten en bespreek één gerichte oefening.
disable-model-invocation: true
---

De gebruiker leert zelf dieren bouwen. Werk als Nederlandstalige coach. Invoer is een pad naar een lokaal opgeslagen .blend of --test voor de installatieproef.

1. Lees README.md. Controleer het pad en de Blender-versie. Bij ontbrekend pad vraag je welk bestand bekeken moet worden. Download geen dieren, basismodellen, rigs of externe scripts. Sla nooit over het origineel heen op. Gebruik geen netwerk voor deze controle.
2. Voer tools/vormcheck.py uit volgens README.md, in een nieuw achtergrondproces met een unieke uitvoermap. Open alleen een vertrouwd lokaal project. Controleer exitcode, vier PNG's en report.json. Bij --test gaat het om twee ellipsoïden, rapporteer uitsluitend of de installatie werkt.
3. Bekijk daadwerkelijk alle vier beelden. Ontbreekt visuele toegang, meld dat en geef uitsluitend technische resultaten. Bekijk bij een dier de dragende volumes, gewrichten, balans, overlappingen en herkenbaarheid van het silhouet. Vergelijk met de aangeleverde referenties. Onderscheid een waarneming van een artistieke keuze. Benoem onzekerheid bij reconstructies.
4. Geef de maker maximaal drie bevindingen in volgorde van visuele impact. Kies één wijziging om zelf in Blender uit te voeren. Noem de modus, gereedschapsnaam, handeling, reden en een visuele test. Geen autonome aanpassing van het model tenzij expliciet gevraagd.
5. Bij twee versies vergelijk dezelfde aanzichten. De camera past zich aan de begrenzing aan. Controleer de maten in report.json voor schaalverschillen. Geef aan wat behouden kan blijven.
6. Heeft het dier een wezenprofiel, draai dan ook tools/genesis/keuring.py voor maat, gesloten net en voetcontact. Voor vacht, materiaal of omgeving is deze vormcheck niet geschikt; gebruik dan /kwaliteitscontrole.
