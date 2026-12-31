---
name: fouten-voorkomen
description: Voor een zware of riskante stap de bekende fouten van Genesis nalopen
disable-model-invocation: true
---

Lees voor de geplande stap `python tools/genesis/zoek.py --fouten WOORD` en loop deze lijst na. Noem alleen de punten die nu spelen, met wat je eraan doet.

## Bestanden

- Bestaat de uitvoer al? Kies een nieuwe versie. Overschrijf geen model of eindbeeld.
- Voor een nieuwe fase: `tools/genesis/veilig.py maak DOELMAP` en daarna `controleer`.
- Deze repo is openbaar. Bekijk voor een commit de losse paden en zoek op e-mailadres en gebruikersmap.

## Geheugen (32 GB werkgeheugen, 12 GB video)

- Een zware taak tegelijk. In fase 7 stopte de noodrem twee renders doordat er een herbouw naast liep.
- Volle vacht bouwen en renderen in aparte processen: eerst bakken, dan koppelen, dan het .blend bewaren, dan `render.py`.
- Volle vacht in een wereld alleen met `--kijkdier`.
- Code 3 van een render is de noodrem. Maak geheugen vrij; zet de grens niet lager.

## Uitkomsten die liegen

- Tussenopslag zonder versienummer geeft oude resultaten.
- 10 procent vacht geeft ander licht dan de volle vacht.
- Een ontbrekend attribuut in een materiaal leest als 0, zonder melding.
- Een vergelijking met twee veranderingen zegt niet welke werkte.
- Een geslaagd script betekent niet dat het beeld goed is. Open het.
- 'Zou hetzelfde moeten zijn' is geen bewijs. Vergelijk de getallen.

- Een rekenkern gewijzigd? Bouw de rig opnieuw, anders toont Unreal de oude. Draai ook `toets.py slurf gang leven`: een verbetering bij de mammoet kan de losse keten breken.
- Contact, botsing en rek gemeten op botten of capsules? Controleer het een keer op de vervormde huid.

## Vorm en houding

- Na een andere houding: vacht opnieuw bakken, contact opnieuw meten.
- Oog, tand en nagel blijven star. Hun gewicht is 0 of 1.
- Slurf of staart op de grond telt mee als voet, tenzij `STAND` dat uitsluit.
