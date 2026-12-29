# Fase 7.5B · Realtime Performance Lab

Vraag: kan een behaard Genesis-wezen in Unreal vloeiend draaien op de vaste pc, en hoeveel ruimte heeft elk wezen? Getest met de technische driepoot (3,8 m² huid, 1,3 m hoog). De mammoet is bewust niet geïmporteerd.

**Kort antwoord.** Ja, voor dit proefwezen: 50 stuks met de hybride vacht halen tijdens een wandeling 111 fps als ze stilstaan en 77 fps als ze zelf bewegen, native 1080p, in een verder leeg level. Voor een mammoet of een volledige wereld is niets bewezen.

![Het testlevel](testlevel.jpg)

## Zelf rondlopen

Sluit Unreal en open het project opnieuw; de groom-importer en de nieuwe instellingen worden pas na een herstart geladen. Open daarna `Content/Genesis/Lab/L_testlab` en druk op Play. W A S D loopt, muis kijkt, Shift rent, spatie springt, F toont de frametijden. Recht vooruit staat een kudde van tien, achter je staan acht vachtvarianten met een naambordje.

## Zo is gemeten

Unreal 5.9.0, RTX 4070 SUPER, Ryzen 5 7600X, 32 GB. 1920 x 1080, VSync uit, geen begrenzing, geen frame generation, geen dynamische resolutie. Native is TAA op 100%. Elke variant draait in een eigen proces. Eerst 5 seconden voorwarmen en een keer de hele route, dan per aantal 3 seconden stil en een vaste wandeling van 18,5 meter in 6 seconden. Twee rondes, de tweede in omgekeerde volgorde.

Beperkingen: het editorprogramma met `-game`, geen verpakt spel. Zonder zichtbaar venster gemeten; een controle met venster gaf hetzelfde (89 tegen 88 fps bij 50). De editor en andere programma's stonden open. Cijfers staan in [metingen.json](metingen.json).

## Uitkomst, wandeling, native 1080p

Gemiddelde fps / 1% laagste fps. Leeg level: ongeveer 280 fps, GPU 3,1 ms.

| Variant | 1 | 5 | 10 | 20 | 50 | GPU bij 50 |
|---|---|---|---|---|---|---|
| Losse haren 25k | 247 / 118 | 225 / 106 | 195 / 78 | 144 / 102 | 102 / 79 | 9,1 ms |
| Losse haren 50k | 246 / 119 | 221 / 101 | 188 / 54 | 129 / 88 | 79 / 59 | 12,0 ms |
| Losse haren 100k | 242 / 88 | 212 / 107 | 177 / 46 | 108 / 68 | 56 / 40 | 17,5 ms |
| Hybride met LOD | 243 / 78 | 220 / 105 | 190 / 48 | 139 / 102 | 111 / 88 | 8,2 ms |
| Hybride met LOD, bewegend | 233 / 130 | 202 / 111 | 166 / 70 | 111 / 81 | 77 / 62 | 12,3 ms |
| Kaarten, bewegend | 262 / 106 | 241 / 136 | 221 / 81 | 185 / 139 | 132 / 107 | 7,0 ms |
| Kaarten * | 278 / 66 | 269 / 65 | 266 / 69 | 250 / 175 | 232 / 168 | 3,8 ms |
| Plukken * | 275 / 88 | 271 / 63 | 262 / 60 | 247 / 182 | 222 / 151 | 4,0 ms |
| Plukken met Nanite * | 245 / 157 | 238 / 163 | 228 / 136 | 217 / 158 | 204 / 123 | 3,8 ms |

\* Gemeten voordat de voxelpool kleiner werd. Die instelling geldt alleen voor losse haren. 10k haren en de mengvorm met vaste 25k zijn alleen met de vorige instellingen gemeten.

De rondes verschillen hoogstens 3,9% in fps. De 1% laagste fps schommelt veel meer: bij 1 tot 10 wezens bepalen enkele losse trage beelden dat getal, ook in het lege level. Videogeheugen 2,1 tot 3,6 GB, werkgeheugen 6 tot 8 GB voor het hele proces.

## Beeld

![Van dichtbij](vacht-dichtbij.jpg)

Rij 1: 10k, 25k, 50k. Rij 2: 100k, kaarten, plukken. Rij 3: plukken met Nanite, mengvorm 25k, hybride met LOD.

- Losse haren vanaf 50k zijn het geloofwaardigst. 10k is zichtbaar kaal. Ook 100k is dun vergeleken met echte vacht.
- Kaarten en plukken lijken van dichtbij op blad en stekels. Ze zijn bruikbaar op afstand.
- Nanite laat op afstand bijna alle plukken weg, ook met behoud van oppervlak. Niet gebruiken voor vacht.
- Bij de hybride schemert de ondervacht van heel dichtbij als plukjes door de haren. Op middenafstand valt dat weg. Dit is het eerste punt om te verbeteren.
- Geen van de varianten is al fotorealistisch.

Zie ook [middenafstand](vacht-midden.jpg), [vacht vullend in beeld](vacht-vlak.jpg) (rij 1: 25k, 50k, 100k; rij 2: kaarten, hybride) en [50 stuks](groep50.jpg) (native, TSR 67%).

## Automatische LOD

De kaarten blijven altijd staan en worden per trap langer en breder. De losse haren dunnen in zes trappen uit en verdwijnen op de zevende. [Reeks van 5 tot 22 meter](lod-reeks.jpg), boven met LOD, onder zonder.

Van 72 beelden tussen 2,6 en 30 meter is het verschil tussen buren gemeten, met en zonder LOD. Een wissel steekt boven de gewone ruis uit: op 6,8 meter, 1,7 van de 255 helderheidsstappen. Dat is met stilstaande beelden gemeten. Of een speler hem in beweging ziet, is niet getest.

## Haperingen: gevonden en grotendeels verholpen

Met de standaardinstellingen haperde het beeld elke 0,35 seconde ongeveer 150 ms zodra alle losse haren buiten beeld waren. De 1% laagste fps zakte naar 6 of 7. Twee instellingen helpen:

| Instelling | Effect |
|---|---|
| `r.HairStrands.Shadow.CastShadowWhenNonVisible=0` | Een wezen, wandeling: 159 naar 237 fps, 19 naar 4 haperingen. Losse haren buiten beeld werpen geen schaduw meer; huid en ondervacht wel |
| `r.HairStrands.Voxelization.Virtual.VoxelPageCountPerDim=10` | Laatste hapering bij een wezen weg, bij 50 stuks van 65 naar 79 fps. [Op 8](voxelpool.jpg) worden schaduwranden korrelig |

Ze staan in `DefaultEngine.ini` onder `[SystemSettings]`; weghalen zet alles terug. Bij 10 wezens bleef in beide rondes een hapering van ongeveer 90 ms over op het moment dat de laatste vacht uit beeld gaat. De oorzaak in de engine zelf is niet vastgesteld.

## TSR

| Hybride, wandeling | 1 | 10 | 50 | Beelden boven 33 ms bij 1 |
|---|---|---|---|---|
| Native (TAA) | 243 | 190 | 111 | 0 in 2 rondes |
| TSR 100% | 179 | 147 | 95 | 15 in 1 ronde |
| TSR 67% | 245 | 193 | 119 | 5 in 2 rondes |

TSR 67% wint alleen bij veel wezens iets en is in stilstaande beelden [nauwelijks van native te onderscheiden](tsr.jpg) (boven: native, 100%; onder: 67%, 50%). TSR 100% hapert ook in het lege level, dus niet door de vacht. Schimmen achter bewegende haren zijn niet beoordeeld. Advies: native, met TSR 67% als reserve wanneer de wereld zwaarder wordt.

## Prestatiebudget

60 fps geeft 16,7 ms per beeld. Hiervan is alleen het lege level en de vacht gemeten; de reserves zijn een keuze.

| Post | GPU ms | Herkomst |
|---|---|---|
| Leeg level met lucht, mist en zon | 3,1 | gemeten |
| Landschap en begroeiing | 4,0 | reserve |
| Weer en deeltjes | 1,5 | reserve |
| Speling voor pieken, 20% | 3,3 | reserve |
| **Alle wezens samen** | **4,8** | wat overblijft |

| Wezen (hybride, bewegend) | Kosten |
|---|---|
| Eerste wezen met losse haren | 0,7 tot 1,0 ms |
| Elk volgend wezen, gemiddeld in een groep | 0,12 tot 0,17 ms |
| Ver wezen, bijgeteld van 20 naar 50 | 0,07 ms |
| Vacht die het beeld vult | 3,5 ms boven een kale huid; 50k: 3,1, 100k: 3,9, alleen kaarten: 0,8 |
| Videogeheugen | 20 tot 25 MB per bewegend wezen, ongeveer 300 MB voor het eerste |
| Spelthread | 0,02 ms per wezen voor een simpele beweging, zonder AI |

Dat geeft ruimte voor ongeveer 15 bewegende driepoten tegelijk. Staat er een vlak voor de camera, dan is het budget al voor driekwart op. Regel voor elk nieuw wezen: **hoogstens 3,5 ms beeldvullend, 1 ms op gespreksafstand en 0,1 ms ver weg.** Voor AI en gedrag is 4 ms van de spelthread vrijgehouden; daar is niets van gemeten.

Een mammoet heeft veel meer huid. De beeldvullende kosten hangen vooral van pixels af en zeggen dus iets, het aantal haren per dier niet. Meet hem apart voordat er meer dan een komt.

## Overdracht

Schaal en assen kloppen op 0,1 cm en de huid op 0,2 cm (ijkblok en huid), driehoeken en haren kloppen exact (10k tot 100k), UV's, hoekpuntkleuren, huidkaarten en beweging komen over. De groom ligt in het draaiende spel op de huid en steekt rondom ongeveer 3 cm uit. De normal map is ingelezen in DirectX-richting en onder de vacht grotendeels weggemengd; hij is niet apart naast Blender gelegd.

## Bewezen en niet bewezen

| Bewezen | Niet bewezen |
|---|---|
| Overdracht van een behaard, bewegend wezen met een paar opdrachten | De mammoet, met slurf, slagtanden en lange vacht |
| 60 fps gemiddeld met 50 driepoten in een leeg level | 60 fps met landschap, sneeuw, weer en AI |
| Uitkomsten herhaalbaar binnen 4% | Een verpakt spel, lange sessies, andere pc's |
| Besturing: lopen, rennen, springen, kijken, ooghoogte 164 cm | Haarbeweging door wind of simulatie |
| Oorzaak op instellingenniveau van de zware haperingen | Volledig vrij van haperingen |

## Opnieuw draaien

De driepoot zelf komt uit `blender -b --factory-startup -P tools/genesis/proefvorm.py -- WEZEN.blend vacht`.

```
blender -b WEZEN.blend --python-exit-code 1 -P tools/unreal/uitvoer.py -- UITMAP profiel.json
python tools/unreal/unreal.py project
python tools/unreal/unreal.py invoer UITMAP NAAM stoffen
python tools/unreal/unreal.py invoer UITMAP NAAM ijk mesh groom
python tools/unreal/unreal.py invoer UITMAP NAAM skelet
python tools/unreal/unreal.py bouw NAAM
python tools/unreal/meting.py UIT.json NAAM lod aantallen=0,1,5,10,20,50
python tools/unreal/verslag.py UIT.json
python tools/unreal/toets_speler.py
```

De besturing staat als tekst in [speler.dsl](../../tools/unreal/speler.dsl). In een leeg project moet die eenmalig via de Unreal-verbinding in `BP_speler` geschreven worden; `bouw` maakt alleen de speler zelf.
