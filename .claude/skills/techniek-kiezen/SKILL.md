---
name: techniek-kiezen
description: Bestaande Genesis-technieken zoeken, vergelijken en combineren voor een concrete vraag
disable-model-invocation: true
---

Invoer is een vraag zoals: hoe maak ik een natte leeuwenmaan? Lees docs/genesis/README.md als je de indeling nog niet kent.

1. Vertaal de vraag naar onderdelen: vorm, oppervlak, bedekking, invloed van buiten, licht.
2. Zoek per onderdeel met `python tools/genesis/zoek.py WOORD`. Lees `wanneer`, `niet voor`, `let op` en `status`. Open het verslag achter `bewijs` alleen als je de reden of de cijfers nodig hebt, en de module pas als je hem gaat gebruiken.
3. Geef een korte tabel: onderdeel, techniek, hergebruik (direct, aanpassen of nog bouwen), belangrijkste knop.
4. Kies een combinatie. Kijk of `samen met` het paar noemt. Staat het er niet, dan is het paar niet getest: zeg dat en stel een kleine proef voor op `tools/genesis/proefvorm.py`.
5. Gebruik niets met status `afgeraden`. Bij `experimenteel` en `deels` noem je de beperking erbij.

Laad modules in eigen scripts met `genesis.haal("groep/module")`, nooit met een losse import. Er bestaan twee bestanden `stoffen.py`.

Vind je niets, zeg dan dat Genesis het nog niet kan. Verzin geen bestaande functie. Verwijs naar docs/genesis/uitbreidingen.md.
