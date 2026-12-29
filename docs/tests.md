# Controle na een wijziging

Vanuit de projectmap met Python 3 en Blender op het zoekpad. In PowerShell kan ook & $blender uit de handleiding worden gebruikt in plaats van blender. Kies voor iedere uitvoering een nieuwe uitvoermap.

```powershell
python tools/controle.py
blender -b --factory-startup --python-exit-code 1 -P tools/vormcheck.py -- reviews/proef01 --test
python tools/controle.py reviews/proef01
```

Geen losse Python geïnstalleerd? De Python van Blender werkt ook, bijvoorbeeld `& "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" tools/controle.py`.

Na een wijziging aan de apparaatkeuze test je beide paden. Zet `$env:GENESIS_RENDER = 'cpu'` voor de laptopsituatie en `'auto'` voor de GPU, met een eigen uitvoermap per run. report.json vermeldt onder device welk apparaat gebruikt is. Zie [hardware](hardware.md).

## Bibliotheek

```powershell
python tools/genesis/toets.py                  # alles, ongeveer een minuut
python tools/genesis/toets.py gegevens         # alleen profielen, technieken en links; geen Blender nodig
```

De toets bouwt de mammoet op een grove maas met de oude en de nieuwe code en vergelijkt beide. Het terrein wordt vergeleken met [vastgelegde waarden](../tools/genesis/referentie.json) uit fase 6B. Lokale modellen die ontbreken geven `OVER`, geen goedkeuring. Vind je Blender niet op het zoekpad, zet dan de variabele `BLENDER` naar blender.exe.

Alles opnieuw opbouwen in een lege map kan met `tools/genesis/herbouw.py`. Laat er niets zwaars naast draaien.

## Vormcheck

De vormcheck draait tijdens elke render automatisch een controle op afmetingen en vlakke of ongeldige beelden. Een zeer klein onderwerp kan een waarschuwing veroorzaken. De losse Python-controle leest de skillnamen, index, meetgegevens en PNG-koppen. Geen van beide beoordeelt artistieke kwaliteit. De losse controle vereist geen extra Python-pakketten.

Een bestaande uitvoermap of een scène zonder zichtbare mesh hoort een fout te geven. De bron hoort na controle dezelfde hash te hebben. Gebruik Get-FileHash voor en na. Inspecteer de vier beelden zelf voordat je het model verder uitwerkt.
