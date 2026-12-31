---
name: biomechanics
description: Een geloofwaardige stap en gewichtsverplaatsing beoordelen
disable-model-invocation: true
---

Lees CLAUDE.md en gebruik de vraag of het bestandspad uit de invoer. Neem een eerder opgeslagen versie als uitgangspunt als die beschikbaar is. Benoem ontbrekende informatie en onderscheid een lesplan van uitgevoerd werk.

## Wat Genesis al heeft

Een rig met voetdoelen, voetrol en zwaartepunt, plus zestien technische proefbewegingen in `tools/rig/proeven_mammoet.py`. Dat zijn geen loopcycli. Lopen staat apart: de kern `tools/rig/gang_kern.py`, het profiel met bronnen `tools/rig/profielen/mammoet_gang.py` en het verslag `docs/fase8b/README.md`. Zie ook het kopje Lopen in `docs/genesis/README.md`. `tools/rig/proef.py meet` meet voetdrift, rek en volume per beeld. Bronnen over gewrichtshoeken en gewichtsverdeling staan in [fase 8A](../../../docs/fase8a/README.md).

Een rustiger gang met drie vergelijkbare varianten staat in [fase 8C](../../../docs/fase8c/RESULTATEN.md). `gang_zwaai.py` meet pieksnelheid en stilvallen van de voet, `gang_balans.py` of het gewicht op tijd verschuift. Lijkt een voet te schieten, kijk dan eerst naar het afrollen voor de zwaai.

## Voorbereiding

Begin met twee seconden zonder haar. Markeer per voet wereldpositie, eerste contact, maximale belasting en loskomen. Gebruik een olifant als bewegingsreferentie voor de mammoet en benoem onzekerheden.

## Oefening

Animeer eerst steun en verplaatsing van borst en bekken. Rol de voet voorzichtig af. Laat slurf en oren pas daarna volgen. Controleer de beweging van voren en opzij.

## Controle

Meet de drift van een vast contactpunt gedurende de vlakke steunfase in verhouding tot voetlengte. Sluit afrollen uit. Vergelijk met de vorige versie en controleer de lusovergang.

Geef als afsluiting de belangrijkste waarneming met onderbouwing, één concrete handeling die de maker zelf kan proberen en een criterium om de uitkomst te vergelijken. Leg een experiment alleen op verzoek vast.
