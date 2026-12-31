---
name: creature-rig-bouwen
description: Een complete, exporteerbare rig bouwen, toetsen en naar Unreal brengen
disable-model-invocation: true
---

Lees CLAUDE.md, daarna het [verslag van fase 8A](../../../docs/fase8a/README.md) en `python tools/genesis/zoek.py beweging`. Werk op een kopie; het goedgekeurde model blijft heel.

## Volgorde

1. **Profiel.** Kopieer `tools/rig/profielen/mammoet.py`. Vul gewrichtspunten in meters in, neus naar -x. Zet per keuze erbij: gemeten, analogie, technisch of eigen keuze. Zet `VERHOUDING` op gemeten botlengten als die bestaan.
2. **Net.** `lagen.py` haalt lichte lagen uit het zware net. Leg UV-naden op punten van de grofste laag. `bak_normaal.py` brengt het detail terug.
3. **Skelet en gewicht.** `net_en_gewicht.py`. De regels daarin zijn voor een vierpotig dier met slurf; laat weg wat er niet is.
4. **Besturing en correcties.** `maak_rig.py`, daarna `correctie.py`.
5. **Proeven.** Schrijf een eigen proefmodule naar het voorbeeld van `proeven_mammoet.py`. Draai `proef.py meet` en `toets_rig.py`. Open daarna de beelden: maten zien geen lelijke plooi.
6. **Vacht.** `vachtveld.py` als de vacht in een andere stand is gemaakt.
7. **Unreal.** `uitvoer.py`, `unreal.py rig`, `unreal.py riglab`, `kijker.py` met de rignaam en de proefmodule. Toets met `toets_kijker.py rig`, meet met `dier_meting.py ... rig=stil,beweegt`.
8. **Slurf, grijpstaart of tentakel.** Alleen als hij iets moet bereiken, vasthouden of ergens op moet liggen: volg [de stappen in de bibliotheek](../../../docs/genesis/README.md#slurf-of-grijpstaart). Meet contact altijd op de vervormde huid.
9. **Lopen en leven.** Volg de koppen Lopen en Zelfstandig leven in de bibliotheek. Controleer met `gang_bots.py` en daarna op de huid met `gang_huidbots.py` dat de poten elkaar niet raken. Laat `leef_sim.py` lopen voordat je iets in Unreal bekijkt.

## Grenzen om door te gaan

Rust gelijk aan het model binnen 0,6 mm. Voeten op de grond verschuiven niet. Wisselen tussen IK en FK onder 2 mm. Haarwortels op de huid. Elk gewricht van drie kanten bekeken, kaal en met vacht.

Slaagt iets niet, herstel het dan bij de bron: gewicht of skelet, niet met extra haar of een losse sleutel per beeld.
