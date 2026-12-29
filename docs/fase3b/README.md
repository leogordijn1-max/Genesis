# Fase 3B en 4 · volledige huid, ogen, ivoor en nagels

**Status: klaar voor gezamenlijke beoordeling.** Resultaat: `mammoth-v012.blend` met `huidkaart-v010.1001.exr` (kop) en `.1002.exr` (lijf). Die blijven lokaal en horen in dezelfde map. v001 tot en met v008 zijn ongewijzigd; v009 tot en met v011 zijn tussenstappen. Nog geen vacht of omgeving. Blender 5.3.1, Cycles met OptiX.

![Studio](cinema_studio.jpg)

| Eindbeeld | |
|---|---|
| Hele dier | [opzij](zij.jpg) · [driekwart](driekwart.jpg) · [studio](cinema_studio.jpg) |
| Close-ups | [portret](portret.jpg) · [oog](oogmacro.jpg) · [slagtandbasis](tandbasis.jpg) · [voet](voet.jpg) · [flank](flank.jpg) |
| Controle | [neutraal wit licht](neutraal.jpg) · [knipperen](knipperen.jpg) · [ontwikkeling per ronde](ontwikkeling.jpg) · [eerste gekleurde overzicht](vroeg-overzicht.jpg) |

## Wat er veranderde

**Kop.** De slurfrimpels doven tussen 2,3 en 2,9 m hoogte uit in het voorhoofd. Op de wang kruisen de rimpels nauwelijks meer, waardoor het ruitpatroon weg is. Elke slurfplooi heeft een eigen nadruk. De huidrand om het ivoor is onregelmatig, tot 5,8 mm verplaatst. Papillen, fijne lijnen en poriën van variant C zijn dezelfde.

**Lijf.** Hetzelfde rimpelveld loopt over het hele dier, met regels per lichaamsdeel. Mediaan:

| | nek | schouder | rug | flank | buik | oksel | heup | poot | gewricht | voet | staart |
|---|---|---|---|---|---|---|---|---|---|---|---|
| breedte mm | 28 | 39 | 28 | 43 | 31 | 28 | 37 | 27 | 24 | 18 | 15 |
| diepte mm | 2,5 | 2,9 | 1,2 | 3,1 | 2,5 | 3,9 | 2,7 | 2,5 | 3,2 | 1,4 | 1,8 |

De kleur heeft drie schalen vlekken, sproeten, pigmentverlies (vooral kop), eelt op gewrichten, stof op rug en onderpoten, en negen oude littekens die links en rechts verschillen. De rug, waar later de meeste vacht komt, is bewust rustig gehouden.

**Ogen.** Iris als verzonken kom, bijna ronde pupil, los hoornvlies (brekingsindex 1,376), traanfilm, bindvlies in de ooghoeken en wimpers. Het rechterlid hangt iets lager en beide ogen kijken een paar graden anders.

**Knipperen.** De vorm `oog_half` volgt via een driver uit `oog`, zodat het lid over de bol glijdt.

| | links voor → na | rechts voor → na |
|---|---|---|
| Lidpunten die binnen het hoornvlies vielen, dicht | 1045 → 0 | 1046 → 0 |
| Vlakken die elkaar kruisen, dicht | 323 → 69 | 331 → 64 |
| Idem, halfdicht | niet gemeten → 0 | niet gemeten → 0 |

De resterende kruisingen liggen waar de gesloten leden tegen elkaar drukken. In de renders van [links](knipperen.jpg) en [rechts](knipperen-rechts.jpg) zijn ze niet te zien. Rechts is donkerder doordat de lamp aan de andere kant staat.

**Ivoor, nagels, zolen.** Ivoor met lengtestructuur, verkleuring bij de basis, barstjes, krassen, schilfers, een gepolijste punt en per tand een ander slijtvlak. Achttien nagels met elk een eigen kleur, groeiranden en onderrand. Zolen met een eigen kloofpatroon.

## Eerlijk over wat nog niet af is

- **Slagtandbasis:** in extreme close-up lijkt de lengtestructuur op houtnerf en de vuile, vochtige rand bij de huid is te zwak. Dit is het zwakste onderdeel.
- **Slagtandpunten** eindigen in een klein knobbeltje.
- **Nagels** neigen van dichtbij ook naar hout.
- **Wimpers** bij de voorste ooghoek hebben hier en daar een knik.
- **Borst:** onder de kin vormen rimpels enkele kringen. De vacht zal dit grotendeels bedekken.

De twee verbeterrondes per onderdeel zijn gebruikt; bij het oog kwam er een knippercorrectie van het bindvlies bij.

## Bewijs, analogie en ontwerpkeuze

| Onderdeel | Grondslag |
|---|---|
| Ronde pupil | Levende olifanten: [Purdue, hand-out over olifantenogen](https://vet.purdue.edu/engagement/how-we-role/files/documents/elephants-need-eye-doctors-too-english.pdf) |
| Vochtig oog zonder gewone traanklier | Aziatische olifant: [studie naar de klieren rond het oog](https://bioone.org/journals/journal-of-zoo-and-wildlife-medicine/volume-43/issue-4/2011-0173R2.1/) |
| Verschillen tussen nagels | Nagelaantallen lopen bij 689 Afrikaanse olifanten sterk uiteen: [The African Elephant's Toe Nails](https://bioone.org/journals/journal-of-east-african-natural-history/volume-106/issue-1/028.106.0101/The-African-Elephants-Toe-Nails/10.2982/028.106.0101.full) |
| Voetvorm | Mammoet, vergeleken met olifant: [Tate Geological Museum](https://www.caspercollege.edu/tate-geological-museum/tate-museum-mammoth-foot/) |
| Bruine verkleuring via scheurtjes | Mammoetivoor: [GIA over bruin mammoetivoor](https://www.gia.edu/articles/summer-2023-brown-mammoth-ivory). Dat gaat over begraven ivoor; bij een levend dier is het een keuze |
| Iriskleur en -maat, 5 nagels voor en 4 achter, huidkleur, littekens, rimpelmaten op het lijf | Eigen ontwerpkeuze. Voor de iris en het aantal nagels van de mammoet is geen bron gevonden |

Deze bronnen zijn via zoeksamenvattingen geraadpleegd, niet volledig gelezen.

## Videogeheugen

De 256-samplebeelden kostten 13 tot 36 seconden. Portret piekte op 11,7 GB en slagtandbasis op 11,6 GB, dicht bij de grens van 12 GB. Met iets grovere verfijning (`--pixel 1.5` en `1.8`) wordt dat 7,7 en 8,6 GB. Het gemiddelde verschil is dan 0,35 en 0,33 van 255, en in een uitsnede van het portret zag ik geen verschil. Gebruik die waarden voortaan. Alles staat in [meting.json](meting.json); een vergelijking met de laptop is niet gemaakt.

## Hergebruik voor andere dieren

De materialen in [stoffen.py](../../tools/dier/stoffen.py) zijn nodegroepen met instelbare waarden. Andere kleuren of maten stel je in op het materiaal, zonder de groep te openen.

| Onderdeel | Direct bruikbaar | Aanpassen |
|---|---|---|
| `GEN_Huid` | alle dikhuiden: neushoorn, nijlpaard, draak | kleuren, papilmaat, porieafstand, stof, littekens. Heeft een huidkaart en maskers m1 tot m6 nodig |
| `GEN_Oogbol` | elk dier met een ronde pupil | iris, pupil, vezels, oogwit, zaad per oog. Een spleetpupil vraagt een andere vorm |
| `GEN_Vocht` | elk oog, neus of lip | brekingsindex, ruwheid, onregelmatigheid |
| `GEN_Ivoor` | slagtanden, tanden, hoorns, stekels | kleur, verkleuring, barstjes, polijsting |
| `GEN_Keratine` | hoeven, klauwen, nagels, snavels | randafstand, slijtage, vuil |
| `lijfvelden.py` | rimpels op elke mesh | `REGELS`: richting, breedte, diepte en kruising per lichaamsdeel. De gebieden zijn nu op de mammoet gemaakt |
| `kaarten.py` | bakken naar huidkaarten | `LITTEKENS` en de indeling kop/lijf |
| `beeld.py` | licht, camera en metingen | kaders in `H` |
| `bouw.py` | knippercorrectie, traanfilm, wimpers | ooggegevens en plaats van tanden en nagels |

## Zelf beoordelen

Open het bestand en zet bij `huid` de shape key `oog` van 0 naar 1. Doe hetzelfde bij `traanfilm`, `bindvlies` en `wimpers`, want die hebben elk hun eigen schuif. Kijk of het lid het oog volgt zonder gaten. Zet daarna in het materiaal `mammoet_huid` de ingang `Plooien` op 0 en weer op 1: dan zie je wat de kaart toevoegt aan de vorm.

## Opnieuw maken

```
blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/dier/bouw.py -- models/local/NIEUW.blend cache/basis.npz cache/3b/lijf.npz models/local/huidkaart-v010
blender -b models/local/NIEUW.blend --python-exit-code 1 -P tools/dier/beeld.py -- UITMAP --hoeken zij,oogmacro --licht neutraal
```

De volgorde ervoor is `gebieden.py`, `lijfvelden.py`, `kaarten.py`; het gebruik staat boven in elk script.
