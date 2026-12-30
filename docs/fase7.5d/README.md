# Fase 7.5D · Anatomische en visuele verfijning

Vraag: kunnen de slurfpunt, de ogen en de vacht beter zonder de goedgekeurde mammoet te veranderen?

**Kort antwoord.** Ja. De slurfpunt heeft nu een vinger, een duim en twee neusgaten in plaats van een schoen. De ogen zijn diepbruin met pupil in alle drie de lichtsituaties. Het gezicht heeft zachter dons. CINEMATIC gaat op 4 m van 45 naar 60 fps, ULTRA van 74 naar 83. Tegenlicht en de korrelige schaduwrand op de grond zijn nauwelijks verbeterd.

De nieuwe versie heet `MammoetV2` en staat naast de goedgekeurde `Mammoet`, die niet is aangepast. Zelf rondlopen: open `Content/Genesis/Lab/L_MammothShowcase` en druk op Play. De toetsen zijn die van [fase 7.5C](../fase7.5c/README.md).

In alle vergelijkingen: links voor, rechts na, zelfde camera en licht, beide in de hoogste kwaliteitsstand.

## Slurfpunt

![Slurfpunt: opzij, voor, onder, schuin boven](slurfpunt.jpg)

**Oorzaak.** De fout zat in Blender. Bij het zetten van de stapstand liep de overgang tussen meebuigen en stilstaan dwars door de vinger. Die werd daardoor 2,16 keer zo lang uitgerekt en leek op een schoenzool. De vinger stond ook in rust al te ver boven de rand.

**Herstel.** `tools/mammoet/slurfpunt.py` bouwt de punt opnieuw op en laat hem als een geheel meedraaien. De rek is nu 0,96 tot 1,03. Het script werkt op een kopie van het model, dus de correctie is te herhalen en gaat via de gewone export naar Unreal.

| Onderdeel | Waarop het rust |
|---|---|
| Vinger ongeveer 11 cm en spits, duim ongeveer 5,5 cm en breed | fossiel: slurfpunt van Midden-Kolyma, ongeveer 10 en 5 cm |
| Verbreding boven de punt, twee lange uitsteeksels | fossiel: Yuka, Plotnikov e.a. 2015 |
| Tastharen, dwarse plooien, doorlopende rand, tussenschot | analogie met levende olifanten |
| Roze en grijze vlekken, mate van vocht, precieze plooidiepte | eigen ontwerpkeuze |

Bronnen: [National Geographic over Yuka](https://www.nationalgeographic.com/science/article/a-mammoth-mitten), [Woolly mammoth](https://en.wikipedia.org/wiki/Woolly_mammoth), [Deiringer e.a. 2023](https://www.nature.com/articles/s42003-023-04945-5), [Schulz e.a. 2024](https://doi.org/10.1098/rsos.240851). De maten van Midden-Kolyma komen uit een samenvatting en zijn niet in het oorspronkelijke artikel nagekeken. De laatste twee artikelen zijn alleen via zoekresultaten gelezen.

## Ogen

![Linkeroog dag, rechteroog dag, linkeroog bewolkt, linkeroog laag licht](ogen.jpg)

**Oorzaak.** Het grijs was de spiegeling van een lege, lichte hemel over het hele hoornvlies. Met die spiegeling uit was de iris meteen bruin. In het echt houden wimpers, wenkbrauw en vacht dat licht tegen, maar losse haren tellen in Unreal niet mee in spiegelingen.

**Herstel.** De oogstof rekent nu zelf uit welk deel van de hemel door ooglid en haar wordt afgeschermd. De breking van het hoornvlies zit in dezelfde stof. Er is geen licht, gloed of geschilderde glans toegevoegd: de lichtpuntjes komen van zon en hemel. De ooglidrand is donkerder en vochtiger.

## Gezicht, vacht en huid

![Gezicht in dag, bewolkt en laag licht](gezicht.jpg)

![Heel dier en tegenlicht](heel.jpg)

De onderwol en de tussenlaag leggen meer fijne haren rond ogen, wang en slurf, zonder extra haren in totaal. De glans is zachter en breder. Slurfrimpels zijn dieper in de huidstof. De verdeling over het lijf is gelijk gebleven.

## Prestaties

Zelfde benchmark als 7.5C: RTX 4070 SUPER, 1920x1080, VSync uit, geen frame generation, rondgaande camera. Voor en na zijn direct na elkaar gemeten. Gemiddelde fps / 1% laagste fps.

| Stand | 60 cm voor | 60 cm na | 4 m voor | 4 m na | 10 m voor | 10 m na |
|---|---|---|---|---|---|---|
| CINEMATIC | 54 / 50 | 61 / 52 | 45 / 41 | 60 / 54 | 67 / 62 | 110 / 88 |
| ULTRA | 88 / 76 | 89 / 80 | 74 / 65 | 83 / 77 | 114 / 90 | 135 / 110 |
| BALANCED | 131 / 107 | 131 / 99 | 127 / 88 | 112 / 94 | 171 / 126 | 161 / 74 |

- CINEMATIC haalt gemiddeld 60, maar niet elk beeld: de 1% laagste zit rond 53.
- BALANCED is op 4 en 10 m 6 tot 12% langzamer. Sterker uitdunnen maakte de vacht daar sliertig en leverde bijna niets op, dus dat is niet gedaan.

**Waar de winst zit.** CINEMATIC gebruikt 1,0 miljoen haren in plaats van 1,47 miljoen. Daarnaast dunt de vacht uit naar de echte afstand tussen camera en vacht: volledig binnen 1,2 m, daarna in stappen bij 1,2, 2,3 en 6 m. Fijnere schaduw- en hemellichtinstellingen bleken bijna niets te kosten, dus die zijn niet verlaagd.

![Boven 4 m, onder dichtbij: links alle haren, rechts uitgedund](uitdunnen.jpg)

Op 4 m is de helft van de haren niet te missen. Dichtbij wel, en daarom staat de uitdunning daar uit.

**Compromissen.** Minder haren in totaal bij CINEMATIC. De stap van volle naar uitgedunde vacht is alleen in stilstaande beelden bekeken, niet in een doorlopende film.

**Een meetfout die eerst onopgemerkt bleef.** Unreal kapt de schermmaat voor haar af op 1. Mijn eerste drempels lagen daarboven en golden dus altijd, waardoor ook van dichtbij maar 32% van de haren zichtbaar was. Dat gaf 83 fps, maar met grove vacht. Die cijfers zijn weggegooid.

## Vastgelopen videokaart

Een proef met `r.HairStrands.Visibility.ComputeRaster 1` liet op 30 december om 13:58 de videokaart hangen (`DXGI_ERROR_DEVICE_HUNG`). De Unreal-editor die open stond viel daardoor ook uit. Het was de enige drivermelding in 30 uur; er was geen teken van te weinig geheugen.

`tools/unreal/gpuwacht.py` weigert die instelling nu. Het laat een zwaar proces tegelijk toe, controleert vooraf het vrije videogeheugen en stopt met een fout zodra Windows nieuwe drivermeldingen heeft. Daarna zijn geen meldingen meer opgetreden.

## Viewer

![Viewer](viewer.jpg)

Nagespeeld in het echte spel met `toets_kijker.py`: 28 van 28 goed, ook of de vacht de afstand volgt. Die laatste toets liep van 1,9 tot 19 m; de volle vacht binnen 1,2 m is in de meting gecontroleerd, niet in deze toets.

## Wat blijft liggen

1. De gloed door haren bij tegenlicht is nog steeds zwakker dan in Blender.
2. De schaduwrand van de vacht op de grond is nog korrelig.
3. In bewolkt licht zijn de oogleden aan de blauwgrijze kant.
4. Bij het oog en de slurfpunt steekt hier en daar een losse haar uit.
5. Animatie is niet gebouwd. Net en indeling van de huid zijn gelijk gebleven, dus de weg uit 7.5C blijft open, maar dat is niet getest.

## Opnieuw maken

1. `slurfpunt.py` in Blender op het ontwerpbestand en op het bakbestand; de uitvoer krijgt een nieuwe naam.
2. Daarna de volgorde uit [docs/genesis/README.md](../genesis/README.md), met `MammoetV2` als naam.

Cijfers: [metingen.json](metingen.json).
