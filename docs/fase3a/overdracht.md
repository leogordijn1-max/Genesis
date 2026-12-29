# Overdracht · fase 3A verder op een pc met videokaart

> **Afgerond op 29 december 2026.** De 19 beelden zijn gemaakt op de RTX 4070 SUPER met OptiX; de resultaten staan in de [README](README.md). `--tijdmeting` is nog niet gedraaid. De tekst hieronder is de oorspronkelijke overdracht.

Gestopt op 29 december 2026, na 11 van de 30 eindbeelden. De modellen zijn klaar: **niets meer aan A, B of C veranderen**, beide verbeterrondes zijn gebruikt.

## Nodig

Blender 5.3.1, dezelfde versie als hier, en een recente NVIDIA-driver. In `models/local` staan A, B, C en `huidkaart-v008.exr` naast elkaar. De reeds gemaakte beelden staan in `renders/fase3a/A`, `B` en `C`, elk met `meting.json`.

## Renders afmaken

Vanuit de projectmap, met het volledige pad naar Blender als `blender` niet wordt herkend:

```
blender -b --factory-startup --python-exit-code 1 -P tools/huidstudie/vervolg.py -- --lijst
blender -b --factory-startup --python-exit-code 1 -P tools/huidstudie/vervolg.py -- --proef
blender -b --factory-startup --python-exit-code 1 -P tools/huidstudie/vervolg.py -- --tijdmeting
```

De eerste toont de stand, de tweede test de videokaart met een klein beeld, de derde maakt de 19 beelden en daarna de tijdmeting. Al voltooide beelden worden overgeslagen. Na een onderbreking start je dezelfde opdracht opnieuw. Werkt OptiX niet, voeg dan `--apparaat cuda` toe. Het script valt nooit stil terug op de processor.

`--tijdmeting` maakt de 12 materiaalbeelden nog eens in `renders/fase3a-tijd`. Zo zijn A, B en C op één apparaat gemeten; dat vervangt ook de verstoorde meting van A slurf. De GPU-route kon op de laptop niet worden getest, want die heeft geen NVIDIA-kaart. Doe daarom eerst `--proef`.

**Geheugen.** De macro is het zwaarst: B piekte daar op 11,9 GB werkgeheugen en een RTX 4070 SUPER heeft 12 GB. Dat getal is niet hetzelfde als videogeheugen, maar het kan krap worden. Sluit andere zware programma's. Meldt het script dat het geheugen op is, maak dan alleen de macro's op de processor en start daarna de gewone opdracht opnieuw:

```
blender -b --factory-startup --python-exit-code 1 -P tools/huidstudie/vervolg.py -- --alleen macro --apparaat cpu
```

Laat in dat geval de macro's ook in `fase3a-tijd` op één apparaat maken, of laat ze uit de tijdvergelijking.

## Resterende renders (19)

Alles 960 px breed, 24 samples behalve de eerste, pixelmaat 1,25, zelfde camera's, licht en kleurbeheer.

| Beeld | A | B | C |
|---|---|---|---|
| Macro, materiaal (40 samples) | klaar | klaar | **te doen** |
| Gebogen slurf (`bocht_slurf`) | te doen | te doen | te doen |
| Gesloten oog (`oog_oog`) | te doen | te doen | te doen |
| Kop, klei | te doen | te doen | te doen |
| Oog en wang, klei | te doen | te doen | te doen |
| Slurf en slagtandbasis, klei | te doen | te doen | te doen |
| Macro, klei | te doen | te doen | te doen |

Slurf, oog en kop met materiaal zijn voor alle drie klaar.

## Daarna, in deze volgorde

1. Open alle beelden. Controleer dat C macro van de videokaart qua licht en kleur past bij A en B van de processor; gebruik bij twijfel de drie macro's uit `fase3a-tijd`.
2. Maak vergelijkingsbladen met `tools/mammoet/blad.py UIT.jpg KOLOMMEN BREEDTE beelden...`: materiaal (A, B, C naast elkaar, vier rijen), klei, en de twee houdingen.
3. Beoordeel A, B en C kritisch op fotorealisme, anatomische geloofwaardigheid, detailkwaliteit, herbruikbaarheid voor andere dieren, rendertijd en geheugen. Voorlopige verwachting: C als productiebasis. Dat is nog geen conclusie.
4. Vul [README](README.md) aan: vergelijking, tijd- en geheugentabel, aanbeveling, resterende fouten en een oefening voor een eigen fantasiedier.
5. Draai `python tools/controle.py`, commit bladen, metingen en verslag op `fase3a/huidstudie`, push, en stop voor de gezamenlijke beoordeling. Geen .blend of .exr naar GitHub.
6. Open de nieuwste versie als kopie in een apart Blender-venster met `-P tools/kijkvenster.py`. Raak open vensters met eigen werk niet aan.
