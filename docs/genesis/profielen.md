# Profielen

Een profiel is een Python-bestand met alleen gegevens. De controle staat in [schema.py](../../tools/genesis/schema.py) en draait mee met `toets.py gegevens`.

## Wezen

Voorbeeld: [mammoet.py](../../tools/genesis/profielen/creatures/mammoet.py). Kopieer het naar een nieuwe naam en zet `STATUS = "concept"`.

| Blok | Inhoud | Gebruikt door |
|---|---|---|
| `SOORT` | maat, kenmerken met bron, ledematen, bedekking, harde delen | keuze van technieken |
| `INDIVIDU` | scheefheid, littekens, zaad | vorm en huid |
| `KUNST` | kleur, houding, licht | beoordeling door de maker |
| `TECHNIEK` | vormklasse, eenheid, grenzen, maasdichtheid | `genesis.vormbouw` |
| `STAND` | looprichting, zolen, vrije plekken op de grond | `wereld/scene.py` |
| `VERWERING` | hoogten voor sneeuw en vocht | `vacht/sneeuw.py` |
| `KEUR` | grenzen waarbinnen de maten moeten vallen | `genesis.keuring` |
| `BESTANDEN`, `VERSLAGEN` | lokale modellen en documentatie | `toets.py bestanden` |

Elk kenmerk krijgt een bron: `F` voor fossiel bewijs, `A` voor analogie met levende dieren, `O` voor een eigen ontwerpkeuze. Een fantasiewezen heeft vooral `O`, maar ook daar helpt `A`: welk levend dier draagt zijn gewicht op die manier?

**Zonder `STAND`** werkt het ook. Met `--wezen auto` zoekt de wereld zelf losse contactplekken met de grond. Het terrein krijgt dan geen vlakke kern onder het dier, dus controleer of het niet zweeft.

**Onderdelen die nog niet bestaan** mag je gewoon noemen. `zoek.py --profielen` toont dan wat er eerst gebouwd moet worden. Een profiel met zo'n onderdeel kan niet `getest` heten.

## Wereld

De getallen staan in `tools/wereld/profielen`, de betekenis in `tools/genesis/profielen/werelden`. Een nieuwe wereld kan van een bestaande erven en alleen verschillen noemen, zoals [de winterversie](../../tools/wereld/profielen/mammoetsteppe_winter.py) doet.

| Nodig | Mag weg |
|---|---|
| `WIND`, `TERREIN`, `STAP`, `ROTSEN`, `DICHT`, `STEEN`, `SNEEUW`, `BERGSTEEN`, `NEVEL`, `LICHT`, `CAMERA`, en `GEBERGTE` of `BERGEN` | `TERREIN["rivier"]` en dan ook `IJS`, `TERREIN["kaal"]`, `TERREIN["korst"]`, `DETAIL`, `WEER`, `VOORGRAS`, `VOORGROND`, `WEZEN` |

`BERGSTEEN` heeft bij `GEBERGTE` ook een kleur `puin` nodig. Een werkend voorbeeld met alleen het nodige: [proefvlakte.py](../../tools/wereld/profielen/proefvlakte.py).

De bodem is nu altijd sneeuw boven leem, en alle begroeiing is dor. Voor een ander klimaat staan de ontbrekende delen in [uitbreidingen](uitbreidingen.md).

## Vacht

Zie [de vachtgenerator hergebruiken](../fase5/hergebruik.md). Een vachtprofiel hoort bij een soort en staat in `tools/vacht/profielen`.
