# Fase 8B.5 + 8C: plan

Doel: de mammoet loopt rustig en doorlopend, zijn poten raken elkaar niet, en hij leeft zelfstandig in een speelbare wereld. Volgorde: zichtbare loopfouten, geloofwaardig lichaam, gedrag, prestaties, hergebruik.

8B blijft bestaan: profiel `mammoet_gang.py`, assets in `/Game/Genesis/MammoetLoop`, level `L_MammothLocomotionLab` en `speel_mammoet.cmd`. Fase 8C krijgt eigen namen: profiel `mammoet_leeft.py`, assets in `/Game/Genesis/MammoetLeeft`, level `L_GenesisLevend`, start met `speel_genesis.cmd`.

## Audit

Zicht = hoe zichtbaar, Real = invloed op geloofwaardigheid, Ernst = technisch, Tijd = oplostijd (elk 1 laag tot 3 hoog), Her = herbruikbaar voor andere dieren.

| Nr | Probleem | Oorzaak (gemeten of afgelezen) | Zicht | Real | Ernst | Tijd | Her |
|---|---|---|---|---|---|---|---|
| 1 | Voet blijft lang staan en schiet dan naar voren | afrollen is te vroeg klaar, enkel hangt 0,3 s stil; zwaaicurve piekt op 2,0 x het gemiddelde | 3 | 3 | 2 | 2 | ja |
| 2 | Achterpoten door elkaar bij draaien | geen enkele controle tussen poten; 41% van de tijd raak bij draaien op de plaats, tot 20 cm | 3 | 3 | 3 | 2 | ja |
| 3 | Voet verspringt bij koerswisseling | landingsdoel sprong in een beeld tot 40 cm | 2 | 2 | 3 | 1 | ja |
| 4 | Achtervoet raakt voorvoet vanaf 0,85 m/s | faseverschuiving past niet bij romplengte en paslengte | 2 | 2 | 2 | 1 | ja |
| 5 | Ademhaling bijna onzichtbaar en te snel | sinus van 11 per minuut met millimeters | 2 | 3 | 1 | 1 | ja |
| 6 | Ogen en oogleden staan stil | nooit aangestuurd | 3 | 3 | 1 | 2 | ja |
| 7 | Kaak, oren en staart alleen passief | nooit aangestuurd | 2 | 3 | 1 | 2 | ja |
| 8 | Slurf hangt bij het lopen alleen passief | geen activiteiten in de loopwereld | 3 | 3 | 2 | 2 | ja |
| 9 | Geen eigen gedrag | bestond niet | 3 | 3 | 2 | 3 | ja |
| 10 | Slurf 13 mm door de vloer bij snel zakkende kop | contact loopt een beeld achter | 1 | 1 | 2 | 2 | ja |
| 11 | Huidrek 2,4 bij elleboog en knie | alleen lineaire vervorming plus vijf correcties | 1 | 2 | 2 | 3 | deels |
| 12 | Voetzool vouwt niet om een steen | zool is stijf | 1 | 1 | 2 | 3 | ja |
| 13 | Tekst van Unreal linksboven in beeld | schermmeldingen | 1 | 1 | 1 | 1 | ja |

## Werkpakketten

1. Gang: varianten A, B, C (deel 2) en pootbotsing (deel 3), met stresstest op vaste zaden.
2. Lijf: gewicht, adem, spieren (delen 4, 5, 8).
3. Gezicht en slurfactiviteiten (delen 6, 7).
4. Gedrag, zintuigen, route, voedsel, variatie (delen 10 tot en met 13), eerst zonder beeld in Python.
5. Unreal: rig, wereld, spel met drie modi, meerdere dieren (delen 9, 12, 14, 15).
6. Duurtest, films, bibliotheek en verslag (delen 16 tot en met 20).
