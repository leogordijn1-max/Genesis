---
name: kennis-toevoegen
description: Een nieuwe techniek, les of meting vastleggen zodat latere projecten hem vinden
disable-model-invocation: true
---

Gebruik dit na elke fase, en zodra iets misging dat een ander ook kan overkomen.

1. **Bestaat het al?** Zoek met `python tools/genesis/zoek.py WOORD`. Pas een bestaande techniek aan in plaats van een dubbele te maken.
2. **Waar hoort het?** Een rekenmethode in een algemene module. Een getal van een dier in het wezenprofiel. Een getal van een plek in het wereldprofiel. Smaak in `KUNST`.
3. **Code losmaken.** Geen dierwaarden in een algemene module. Wijzig je bestaande code, bewijs dan dat de uitkomst voor de mammoet gelijk blijft met `toets.py mammoet`. Verander `referentie.json` alleen na een bewuste, bekeken verandering.
4. **Techniek beschrijven** in `tools/genesis/technieken.json`: wat, wanneer, wanneer niet, knoppen, combinaties, fouten met oorzaak, waarom gekozen, status en bewijs. Alle velden zijn verplicht.
5. **Status eerlijk kiezen.** `getest` alleen met een meting en een bekeken beeld in een verslag. `deels` als een beperking bekend is. `experimenteel` als het geprobeerd is. `afgeraden` als iets slechter was: bewaar ook dat.
6. **Toets toevoegen** in `tools/genesis/toets.py`, op eigen proefgegevens of op de proefvorm. Hou elk deel rond een minuut.
7. **Nieuw systeem?** Zet het in `schema.py` op `getest` en haal het uit docs/genesis/uitbreidingen.md.
8. Draai `toets.py`. Nieuwe skill? Zet hem in docs/skills.md, anders faalt `tools/controle.py`.

Schrijf een les als oorzaak met oplossing. Niet: vacht zag er raar uit. Wel: haren staan rechtop omdat de groeirichting ontbreekt; geef de kap een stroomrichting.
