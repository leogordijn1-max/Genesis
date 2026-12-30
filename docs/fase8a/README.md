# Fase 8A · Skelet, besturing en vervorming

Vraag: kan de goedgekeurde mammoet bewegen zonder zijn vorm, huid of vacht te verliezen, in Blender en realtime in Unreal?

**Kort antwoord.** Ja, voor technische proefbewegingen. Voeten blijven staan (0,00 mm verschuiving), de vacht zit vast, en Blender en Unreal verschillen hooguit 0,17 mm per bot. ULTRA haalt met een bewegende mammoet 77 tot 135 fps. CINEMATIC haalt dichtbij 53 tot 56 fps, dus geen 60. De zwarte ring rond de slagtanden is weg. Dit is geen loopcyclus en geen idle.

De statische `MammoetV2` en `L_MammothShowcase` zijn niet aangepast; hun toets geeft nog 28 van 28 goed.

![Zestien proeven met vacht](proeven.jpg)

## Zelf bekijken

**Unreal.** Open `Content/Genesis/Lab/L_MammothRigLab` en druk op Play. Lopen, vliegen, licht en kwaliteit werken als in de showcase. Nieuw:

| Toets | Doet |
|---|---|
| N / B | volgende / vorige test |
| M | volgende testhouding, stil |
| K | pauze en verder |
| T | normaal, kwart en tiende snelheid |
| G | vacht aan of uit |
| J | skelet tonen; het duidelijkst met de vacht uit |

**Blender.** Open `models/local/mammoet-rig-v001.blend`. Voer de tekst `wissel.py` een keer uit in de teksteditor. Daarna staat onder N > Genesis per poot een knop om tussen IK en FK te wisselen, met voetrol, slurf en knipperen. Rood is rechts, blauw links, geel de romp, groen de slurf. De zestien proeven zitten als acties in het bestand.

![Besturing in Blender](besturing.jpg)

## Slagtanden

![Boven voor, onder na: kaal links, kaal rechts, vacht links, vacht rechts](slagtanden.jpg)

De zwarte ring had drie oorzaken:

1. Er zat een echte spleet tussen huid en ivoor. De huidmouw sluit nu aan.
2. Het hemellicht in het spel was te grof voor zo'n smalle spleet.
3. **De hoofdoorzaak:** de huidmouw rond beide tanden had nooit een plek op de huidkaart gekregen. Alle vlakken lazen een en dezelfde donkere pixel. Hij heeft nu eigen kaartruimte, met plooien, kleurverloop en reliëf.

Vorm en kromming van de tanden zijn gelijk gebleven, en er zijn geen haren toegevoegd om iets te verbergen. Links en rechts verschillen nog, zoals bedoeld. De rand sluit ook bij hoofd- en slurfbewegingen: hooguit 0,6 mm verschil. De rechterkant blijft in deze lichtstand donkerder, omdat hij in de schaduw ligt.

Over het zachte weefsel rond de slagtandbasis is geen bruikbare beschrijving gevonden. De plooien en kleur zijn naar eigen inzicht gemaakt.

## Hoe het is opgebouwd

| Onderdeel | Keuze |
|---|---|
| Net | 441.000, 170.000 en 85.000 driehoeken, punt voor punt uit het zware model (ruim 4 miljoen), met dezelfde huidkaarten en een opnieuw gebakken normaalkaart |
| Skelet | 84 vervormende botten, gescheiden van de besturing |
| Gewrichten | hulpbot dat de halve hoek draait, plus 16 correctievormen voor elleboog, pols, knie, sprong, schouder en heup |
| Ogen | materialen uit 7.5D; blik en oogleden bewegen, ook de glans draait mee |
| Vacht | dezelfde haren, per wortel naar de ruststand gebracht en aan de huid gebonden, in alle drie de dichtheden |

**Slurf.** Vergeleken op een buis met de maten van de slurf, 235 graden gekruld:

| Techniek | Grootste knik | Kleinste doorsnede |
|---|---|---|
| Wiskundig ideaal (zo vervormen bendy bones en spline-wrap) | 2,4° | 100% |
| 8 botten, B-splinegewicht | 2,7° | 93% |
| 18 botten, lineair gewicht | 12,1° | 99% |
| **18 botten, B-splinegewicht (gekozen)** | 2,9° | 98% |
| 26 botten, B-splinegewicht | 2,9° | 99% |

Bendy bones bestaan niet in Unreal, dus die vallen af voor export. Spline IK blijft wel bruikbaar als besturing; hier doet een eigen stuurkromme met zes punten dat werk. De fout uit 7.5D, waarbij de slurfpunt 2,16 keer werd uitgerekt, is niet terug: in de proef met de slurfpunt ligt 99,8% van de ribben tussen 0,68 en 1,33. Een enkele rib tussen vinger en duim haalt 2,81.

**Geen spiersimulatie.** De correctievormen halen het gemeten volumeverlies bij elleboog en knie al weg (in de ijkhouding: elleboog van -20% naar 0%, knie van -16% naar 0%). Een simulatie zou per dier afregeling en rekentijd kosten, zonder aangetoond voordeel.

**Geen Control Rig in Unreal.** De besturing zit in Blender. Dat volstaat voor vooraf gemaakte animatie. Voor voeten op ongelijk terrein is later wel een oplossing in Unreal nodig.

## Metingen

| Meting | Uitkomst |
|---|---|
| Voetverschuiving bij contact | 0,00 mm in alle proeven |
| Totaal volume | -2,7% tot +1,5% |
| Volume per gewricht | bij geheven poten: knie -3 tot +11%, elleboog -6 tot +6%, heup -8 tot +9%, schouder -10 tot +7% |
| Schouderstreek bij hoofd opzij | -5 tot +24%; in die streek zit ook de nek |
| Losraken in gewrichten | hooguit 4,9 mm |
| Wissel tussen IK en FK | poten 0,0 mm; slurf van krul naar kromme 7,8 mm |
| Rust tegenover het goedgekeurde model | punten hooguit 0,5 mm; silhouet 95% binnen 1,3 mm, grootste 13 mm op LOD0 |
| Haarwortels boven de huid | helft 0, 95% binnen 1,7 mm, 99,9% binnen 10,9 mm |
| Blender tegen Unreal | bot hooguit 0,17 mm, correctievorm hooguit 0,001 |

![Boven Blender, midden Unreal kaal, onder Unreal met vacht](blender-unreal.jpg)

## Prestaties

RTX 4070 SUPER, 1080p, VSync uit, geen frame generation. In de proef bewegen poten, nek, slurf, oren, ogen en staart tegelijk. Gemiddelde fps / 1% laagste.

| | 60 cm | 4 m | 10 m |
|---|---|---|---|
| Kaal, statisch 7.5D | 205 / 169 | 207 / 151 | 216 / 144 |
| Kaal, skelet zonder animatie | 208 / 107 | 212 / 152 | 248 / 152 |
| Kaal, bewegend | 211 / 110 | 210 / 156 | 247 / 171 |
| CINEMATIC statisch 7.5D | 62 / 53 | 60 / 49 | 109 / 88 |
| CINEMATIC bewegend | 56 / 53 | 53 / 49 | 106 / 91 |
| ULTRA statisch 7.5D | 89 / 64 | 83 / 75 | 127 / 91 |
| ULTRA bewegend | 84 / 65 | 77 / 71 | 135 / 115 |
| BALANCED statisch 7.5D | 124 / 105 | 109 / 92 | 150 / 114 |
| BALANCED bewegend | 125 / 113 | 110 / 95 | 156 / 125 |

- Animatie zelf kost vrijwel niets. Het verschil met de statische versie komt van de vacht op een bewegende huid: op 4 m ongeveer 1 ms bij ULTRA en 2,4 ms bij CINEMATIC.
- Correctievormen kosten bij ULTRA op 4 m ongeveer 1 ms (76 tegen 83 fps) en kaal niets meetbaars.
- Videogeheugen 3,7 tot 4,1 GB, werkgeheugen ongeveer 7 GB, processor ongeveer 2 ms per beeld.
- Geen nieuwe drivermeldingen in Windows gedurende deze fase.

**Meetfout onderweg.** De eerste metingen draaiden zonder venster. Toen stond het beeld dichtbij elke halve seconde tot een halve seconde stil. In een venster gebeurt dat nooit, op geen enkele afstand. Alle cijfers hierboven zijn opnieuw in een venster gemeten. Waarom Unreal dit zonder venster doet, is niet gevonden.

## Waar het op rust

| Bewijs | Gebruikt voor |
|---|---|
| **Mammoet, gemeten** | botlengten in verhouding tot de romp ([Belyaev e.a. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11684385/)) |
| **Analogie met olifanten** | ongeveer 60% gewicht op de voorpoten ([Ren e.a. 2010](https://pmc.ncbi.nlm.nih.gov/articles/PMC2872429/)), beperkt gebruik van het gewrichtsbereik (Ren e.a. 2008, alleen samenvatting gelezen), druk onder de voet ([Panagiotopoulou e.a. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5098964/)), slurf buigt in bouwstenen (Dagenais e.a. 2021), rugzijde van de slurf rekt meer ([Schulz e.a. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9351381/)), schouderblad hangt in spieren zonder sleutelbeen |
| **Technische benadering** | hulpbotten, correctievormen, 18 slurfbotten, buikbot |
| **Eigen keuze** | precieze grenzen per gewricht, oor- en staartbeweging, blik tot 11 graden, slagtandrand |

De gewrichten zijn geplaatst binnen het goedgekeurde silhouet. In procent van de romp, model tegen fossiel: schouderblad 42 / 40, opperarm 41 / 48, onderarm 34 / 37, dijbeen 49 / 56, onderbeen 30 / 31. Opperarm en dijbeen zijn dus 13 tot 15% korter dan gemeten. Een deel komt doordat hier van gewricht tot gewricht is gemeten en bij fossielen de hele botlengte. Hoe groot dat deel is, is niet uitgezocht.

## Wat blijft liggen

1. **Botsingen.** Niets houdt de slurf uit de slagtanden of de voorpoten. Bij de slurf naar de mond gaat hij strak langs een slagtand.
2. **Slurf naar de mond.** De binnenbocht heeft propperige plooien, met 354 paren vlakken die elkaar raken. Met vacht is dat niet te zien, kaal van dichtbij wel.
3. **Oksel en lies.** Bij een hoog geheven poot rekt de huid plaatselijk tot 3,9 en 4,8 keer. Dat zijn losse plekken onder de vacht.
4. **CINEMATIC** haalt dichtbij geen 60 fps.
5. **Rafelharen.** Vier procent van de haren begint niet op de huid maar halverwege een lok. Ze hangen nu aan hun eigen lok; eerst bleef daardoor een plukje van de staart aan de bil hangen.
6. **Vacht beweegt niet na.** Zwaaien en wind horen bij een latere fase.
7. **Oogstand.** Voorbij 11 graden opzij verschijnt een donkere opening in de ooghoek.

## Opnieuw maken

De volgorde staat in [docs/genesis/README.md](../genesis/README.md#rig-naar-unreal). Een nieuw dier begint met `/creature-rig-bouwen`. De skeletbouwer, besturing, proeven en overdracht zijn algemeen; de getallen staan in `tools/rig/profielen/mammoet.py`. De regels voor gewichten gaan uit van vier poten en zijn nog op geen ander dier geprobeerd.

De testfilm van 68 seconden staat lokaal in `renders/fase8a/testbewegingen.mp4`. Cijfers: [metingen.json](metingen.json).
