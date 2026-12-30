# Wat niet in Git staat

Scripts, profielen en documentatie staan in Git. Modellen, huidkaarten, renders en tussenopslag niet. Bij verlies van de pc zijn die weg, tenzij er een kopie op een andere schijf staat.

| Map | Inhoud | Opnieuw te maken? | Back-up |
|---|---|---|---|
| `models/local` | alle versies van de mammoet, gebakken vachten, werelden, huidkaarten | v005 en later: zie het [herbouwresultaat](../fase7/README.md#herbouw-in-een-lege-map). Oudere versies: alleen met oude code uit de geschiedenis | **ja** |
| `renders` | proef- en eindbeelden | ja, maar kost rekentijd; ruis kan verschillen | eindbeelden |
| `cache/basis.npz`, `cache/velden.npz`, `cache/3b` | huidvelden, nodig voor v012 en de vacht | ja, met `herbouw.py` | ja, scheelt rekenen |
| `cache/wereld/berg_a57a1a5c21.npy` | verre bergketen van fase 6A | **nee**, de code gaf later een andere kaart | **ja** |
| `cache/wereld`, overig | bergen, adem, stuifsneeuw | ja | nee |
| `cache/unreal` | uitvoer, logboeken en ruwe metingen van fase 7.5B tot en met 8A.5 | ja; samenvatting staat in Git | nee |
| Unreal-project `GenesisWorld`, buiten deze map | levels, speler en geïmporteerde wezens | ja met `tools/unreal`, behalve wat je zelf in de editor maakt | **ja** |
| `reviews` | vergelijkingen en metingen | deels | naar wens |

## Back-up maken

```
python tools/genesis/veilig.py maak DOELMAP
python tools/genesis/veilig.py controleer DOELMAP
python tools/genesis/veilig.py verschil DOELMAP
```

`maak` kopieert alles wat een kopie van GitHub mist en controleert elk bestand met sha256. `verschil` toont wat er sindsdien veranderd is. Zet een kopie op een externe schijf. Een back-up op dezelfde schijf helpt tegen een vergissing, niet tegen een kapotte schijf.
