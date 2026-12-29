# De vachtgenerator hergebruiken

De generator in `tools/vacht/` weet niets van mammoeten. Een dier bestaat uit een huid en een **profiel**: één Python-bestand met alleen gegevens.

| Bestand | Rol |
|---|---|
| `gidsen.py` | kampunten mengen tot velden, gidsharen stap voor stap laten groeien met botsing |
| `knopen.py` | de nodegroepen `GEN_Vacht_*`, samengevoegd in `GEN_Vacht_Laag` |
| `stof.py` | haarstof met Principled Hair BSDF, gestuurd door pigment |
| `groom.py` | past een profiel toe en maakt per laag een Hair Curves-object |
| `controle_vacht.py` | meet kruisingen en of wortels vastzitten bij beweging (nu met de tand- en oogplekken van de mammoet) |
| `profielen/mammoet.py` | alle mammoetgegevens |
| `profielen/mammoet_v014.py` | alleen de verschillen met v013, als voorbeeld van een verfijning |
| `weergave.py` | previewprofielen voor het werkvenster |
| `profielen/wolf.py` | klein startprofiel, getest op een eenvoudige eigen vorm |

![Test met het wolfprofiel](wolf-test.jpg)

*Technische proef: dezelfde generator, een andere vorm, een andere UV-naam en twee lagen in plaats van vier. Geen wolfmodel.*

## Wat de huid nodig heeft

- Alleen vierhoeken, en UV's zonder overlap. Haarwortels waarvan de UV niet naar hun eigen plek terugwijst, vallen weg.
- De basisvorm (eerste shape key) is de rusthouding. `rest_position` zet de generator zelf aan.
- Schaal in meters.

## Een kampunt

```python
p((-.75, -.82, 2.25), .32, (.18, 0, -1), (8, 18, 42, 74), (1, 1, 1, 1), donker=.05, stof=.1)
#  plek               straal richting    langste haar cm   dichtheid     pigment      stof
```

Punten met y ongelijk aan 0 worden gespiegeld. Tussen punten wordt vloeiend gemengd op afstand en huidrichting, dus zones hebben geen rand. `donker` telt in verdubbelingen: 1 is twee keer zoveel pigment, −1 de helft.

Sinds fase 5.1 kan een kampunt ook `op` (meer rechtop, dus volume) en `warrig` (losser en kroezer) krijgen, met `p(...) | dict(op=.2, warrig=1)`. Zonder die waarden verandert er niets.

Verder in een profiel: `VRIJ` (kale en korte zones, zoals ogen), `BOLLEN` (bollen waar geen haar in mag), `GROND`, `WIRWAR`, `STOF` en `LAGEN`. Een functie `groep(V, N)` is alleen nodig voor delen die niet met hun omgeving mogen mengen, zoals een oorrand of staart. Optioneel zijn ook `dichtfactor(V, F, N)` en `lengtefactor(V, N)`: een vermenigvuldiger per punt, bijvoorbeeld voor minder haar in huidplooien of een ongelijke buikrand. Een gids kan `zwerf` krijgen, zodat lange lokken zijwaarts drijven en elkaar kruisen.

## De knoppen per laag

| Onderdeel | Waar | Belangrijkste knoppen |
|---|---|---|
| Gidsen | profiel, `gidsen` | `aantal`, `opstaan`, `buigen`, `volgen`, `wild`, `ligt` |
| Groeirichting | profiel, `PUNTEN` | `richting`, `straal` |
| Dichtheidsmasker | `GEN_Vacht_Wortels` | Dichtheid, Masker, Aandacht, Straal, Binnen, Buiten |
| Lengtemasker | profiel en `GEN_Vacht_Lengte` | `lengte`, Per haar, Per kleine bundel, Per lok |
| Dikte en taps | `GEN_Vacht_Dikte` | Diameter (mm), Punt, Taps vanaf |
| Krul | `GEN_Vacht_Krul` | Straal, Slagen |
| Bundels in bundels | `GEN_Vacht_Bundel`, drie keer: Klein, Midden, Groot | Sterkte, Verloop, Wisseling, Golf, Krul |
| Kroes | `GEN_Vacht_Kroes` | Sterkte, Fijnheid, Los haar |
| Losse haren | `GEN_Vacht_Loshaar` | Deel |
| Zwaartekracht | `buigen` in het profiel en `GEN_Vacht_Zwaarte` | Invloed |
| Ondergrens | `GEN_Vacht_Grond` | Hoogte |
| Melanine en kleur | `GEN_Vacht_Kleur` en `stof.py` | Pigment, Rood, Per gebied, Per lok, Per bundel, Per haar |
| Toeval | elke laag | Zaad |
| Kwaliteit | `GEN_Vacht_Wortels` | Weergave (werkvenster), Render (eindbeeld) |

`Aandacht` met een straal maakt de vacht rond één plek dichter of dunner. Zo render je een close-up zonder het hele dier vol te zetten.

## Vier andere dieren

De getallen hieronder zijn startwaarden om mee te beginnen, geen onderzochte maten. Zoek per dier eerst referenties, zoals bij de mammoet.

| | sabeltandtijger | gorilla | wolf | fantasiedier |
|---|---|---|---|---|
| Lagen | wol en dek | dek, dunne wol | wol en dek | vrij, bijvoorbeeld wol, dek en manen |
| Lengte cm | wol 1–2, dek 2–4, keel langer | 3–8, armen langer | wol 3–5, dek 5–12, nek langst | zie ontwerp |
| Richting | van neus naar staart, plat | op de onderarm terug naar de elleboog | naar achteren, nek iets op | eigen kampunten |
| `opstaan` | .10–.20 | .20–.35 | .30–.45 | vrij |
| `buigen` m | .6 of hoger, haar is te kort om te hangen | .25 | .5 | .1 voor hangend haar |
| Bundels (Groot) | bijna 0 | .15–.30 | .20–.35 | .6–.9 voor zware lokken |
| Pigment | laag, met vlekken of strepen | hoog, volwassen man lichter zadel | gemêleerd: `Per haar` hoog | vrij |
| Kaal of kort | neus, lippen, voetzolen | gezicht, borst, handen, voeten | neus, lippen, zolen | hoorns, schubben, vinnen |

**Let op per dier.**

- *Sabeltandtijger.* Geen sabeltandkat heeft een bewaarde volwassen vacht, dus tekening en kleur zijn een ontwerpkeuze naar levende katten. Strepen en vlekken passen niet in de brede kampunten. Schilder daarvoor een eigen `vacht_donker` op de huid ná `groom.maak`.
- *Gorilla.* Zet de omslag van de haarrichting bij de elleboog met twee punten die naar elkaar wijzen en een kleine straal.
- *Wolf.* De haren zelf zijn gebandeerd. `wortel` en `punt` in `STOF` geven alleen licht naar donker. Meer banden vragen een kleurverloop over `Intercept` in `stof.py`.
- *Fantasiedier.* Extra lagen zijn een extra regel in `LAGEN` en een extra getal per kampunt.

## Werkwijze

1. Kopieer `profielen/wolf.py` en vul eerst acht tot twaalf kampunten in.
2. Roep `groom.maak(huid, profiel, botsobjecten, masker)` aan op een kopie van het model.
3. Render met `--haar .25` en beoordeel alleen silhouet en richting.
4. Zet daarna één vlak op volle dichtheid met `--aandacht` en stel bundels en kleur af.
5. Verhoog de dichtheid tot de gemiddelde kleur niet meer verandert. Dat is de laagste bruikbare waarde.
