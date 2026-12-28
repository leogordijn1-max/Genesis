# Controle na een wijziging

Vanuit de projectmap met Python 3 en Blender op het zoekpad. In PowerShell kan ook & $blender uit de handleiding worden gebruikt in plaats van blender. Kies voor iedere uitvoering een nieuwe uitvoermap.

```powershell
python tools/controle.py
blender -b --factory-startup --python-exit-code 1 -P tools/vormcheck.py -- reviews/proef01 --test
python tools/controle.py reviews/proef01
```

De vormcheck draait tijdens elke render automatisch een controle op afmetingen en vlakke of ongeldige beelden. Een zeer klein onderwerp kan een waarschuwing veroorzaken. De losse Python-controle leest de skillnamen, index, meetgegevens en PNG-koppen. Geen van beide beoordeelt artistieke kwaliteit. De losse controle vereist geen extra Python-pakketten.

Een bestaande uitvoermap of een scène zonder zichtbare mesh hoort een fout te geven. De bron hoort na controle dezelfde hash te hebben. Gebruik Get-FileHash voor en na. Inspecteer de vier beelden zelf voordat je het model verder uitwerkt.
