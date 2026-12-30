# Fase 7.5C · Photorealistic Realtime Mammoth

Vraag: hoe dicht komt onze eigen mammoet in Unreal bij de Blender-render, terwijl je er vrij omheen loopt?

**Kort antwoord.** Dichtbij genoeg om hem direct als hetzelfde dier te herkennen, in drie lichtsituaties en van alle kanten. Vorm, silhouet, kleur en lokken kloppen. Van heel dichtbij blijft Blender beter: zachtere vacht, meer donshaar rond het oog en een warmere gloed bij tegenlicht. ULTRA haalt 73 tot 113 fps op native 1080p met een mammoet in een verder leeg level. CINEMATIC haalt 45 tot 67 fps.

![Viewer](viewer.jpg)

## Zelf rondlopen

Open `Content/Genesis/Lab/L_MammothShowcase` en druk op Play.

| Toets | Doet |
|---|---|
| W A S D, muis | lopen en kijken, ooghoogte 1,64 m |
| Shift, spatie | rennen, springen |
| V, daarna E en Q | vliegen aan of uit, omhoog en omlaag |
| Muiswiel | sneller of langzamer |
| L | daglicht, warm laag zonlicht, bewolkt winterlicht |
| 1, 2, 3 | CINEMATIC, ULTRA, BALANCED |
| F, H, P, R | meetgegevens, tekst weg, foto (3840x2160), terug naar start |

Alle toetsen zijn automatisch nagespeeld in het echte spel met `toets_kijker.py`: 26 van 26 goed.

## Blender naast Unreal

Links Blender Cycles, rechts Unreal CINEMATIC. Zelfde camera, zon, hemel en belichting. Geen mist, scherptediepte of kleurcorrectie.

![Heel dier](vergelijk-heel.jpg)

![Dichtbij](vergelijk-dichtbij.jpg)

De referentie is een nieuwe Blender-render zonder sneeuw op de vacht, met hetzelfde licht als Unreal. Het eindbeeld van 6B zelf heeft sneeuw, adem en een landschap en is dus niet een op een te vergelijken. De kleurafstand op acht vlakken in het zijbeeld ging van 45 naar 8 (schaal 0 tot 255).

Wat nog afwijkt, grootste eerst:

1. Lokken hebben meer contrast. De spreiding op de flank is 16 tegen 9 in Blender. Een deel komt door de ruisfilter in Blender, die haren gladstrijkt.
2. Rond het oog en op de wang ontbreekt fijn donshaar. De huid is daar gladder en donkerder.
3. Tegenlicht geeft minder gloed in de haarranden.
4. Lichte rimpels op de slurf vallen minder op; de slurfpunt is te bruin en te vlak.
5. De schaduwrand van de vacht op de grond is korrelig.
6. In laag licht is de grond in Unreal lichter en rozer. In bewolkt licht is het oog te donker.

Bij de voorbereiding bleek dat de iris in het eindbeeld van 6B verkeerd stond bij de stapstand. Hier is dat hersteld. De oude bestanden zijn niet veranderd.

## Kwaliteitsstanden

RTX 4070 SUPER, Ryzen 5 7600X, 32 GB, Unreal 5.9.0. 1920x1080, VSync uit, geen frame generation. De camera draait langzaam rond. Gemiddelde fps / 1% laagste fps.

| Stand | Haren | Beeld | 60 cm | 4 m | 10 m | GPU bij 4 m | Videogeheugen |
|---|---|---|---|---|---|---|---|
| CINEMATIC | 1.467.750 | native | 54 / 50 | 45 / 41 | 67 / 62 | 21,3 ms | 4,6 GB |
| ULTRA | 400.000 | native | 88 / 72 | 74 / 66 | 113 / 95 | 12,7 ms | 4,4 GB |
| BALANCED | 200.000 met LOD | TSR 67% | 129 / 103 | 111 / 92 | 150 / 115 | 8,1 ms | 4,4 GB |

Geen haperingen boven de meetgrens. Werkgeheugen 7,2 tot 7,7 GB. De processor doet weinig: het spel zelf kost 1,6 ms.

**Waar de tijd heen gaat (ULTRA, 4 m, 12,7 ms GPU).** Steeds een onderdeel uit; de delen overlappen en tellen dus niet op.

| Uit | GPU | Scheelt |
|---|---|---|
| Vacht | 4,1 ms | 8,6 ms |
| Zelfschaduw van de haren | 10,2 ms | 2,6 ms |
| Alle zonneschaduw | 10,9 ms | 1,9 ms |
| Lumen | 11,5 ms | 1,2 ms |

De vacht is dus twee derde van het beeld. De huid met 4,2 miljoen driehoeken, tanden, ogen, licht en omgeving samen kosten 4,1 ms. De kosten van de huidmaterialen apart zijn niet gemeten: de schakelaar die ik daarvoor gebruikte had geen effect.

## Beweging

![Tijdens draaien en stilstaand](beweging.jpg)

Van boven naar beneden CINEMATIC, ULTRA, BALANCED. Links tijdens een draai van 20 graden per seconde, rechts stilstaand op dezelfde plek. Flikkering bij stilstand is verwaarloosbaar (0,3 op 255). In beweging worden CINEMATIC en ULTRA iets zachter (verschil 3,0 en 4,9). BALANCED verliest van dichtbij zichtbaar haardetail (8,5) door TSR op 67%.

![Afstanden](afstanden.jpg)

Van links naar rechts de drie standen, op 5, 8 en 14 m. Vanaf 8 m is er bijna geen verschil. LOD-wissels zijn alleen in stilstaande beelden bekeken, niet in een doorlopende film.

## Vachttechnieken

| Techniek | GPU bij 4 m | Oordeel |
|---|---|---|
| Losse haren, 50.000 | 8,5 ms | te dun van dichtbij, huid zichtbaar |
| Losse haren, 100.000 | 9,3 ms | idem |
| Losse haren, 200.000 | 10,8 ms | goed vanaf ongeveer 3 m |
| Losse haren, 400.000 | 12,9 ms | goed, ook dichtbij |
| Losse haren, 1.000.000 | 17,8 ms | overtuigend |
| Losse haren, 1,4 miljoen | 20,5 ms | dichtst bij Blender |
| 100.000 haren + 8 schillen als ondervacht | 10,4 ms | afgevallen: donkerder en pluis op de kale slurfpunt |
| 110.000 haarkaarten | 5,8 ms | dichtbij zichtbare linten; bruikbaar voor een kudde ver weg |

Alles met dezelfde camera en hetzelfde licht. De dichtheden en schillen zijn gemeten voor de laatste haarkeuze; de standen hierboven zijn de eindmeting.

![Haren boven, kaarten onder](kaarten-tegen-haren.jpg)

De vacht komt uit de 5,2 miljoen haren van fase 6B. Er is niet gelijkmatig verdund: elke plek houdt zijn dichtheid, lange haren wegen zwaarder, het gezicht krijgt meer en fijnere haren, en korte wol gaat naar plekken waar de lange vacht dun is.

## Geometrie

De huid is het hoge model met de fijne hoogtekaart echt in het oppervlak verwerkt (4.227.072 driehoeken, Nanite) plus normaalkaarten. Afmetingen zijn getoetst op 3 mm. Oogleden, vochtrand, hoornvlies en traanfilm zijn aparte delen.

Dit is een statische versie. Voor beweging is de retopo uit fase 2 de basis, met dezelfde kaarten. Die animatieversie is hier niet gebouwd of vergeleken. De haren kunnen later aan die huid gebonden worden; dat is niet getest.

## Wat niet bewezen is

- Meer dan een mammoet, een echte wereld, animatie of een verpakt spel.
- 4K en de laptop.
- Een doorlopende opname van LOD-wissels.

## Advies

Gebruik ULTRA om te beoordelen en CINEMATIC voor foto's. Eerste verbetering: donshaar rond het oog en op de slurf. Een aparte kleine haarlaag alleen voor het gezicht is waarschijnlijk goedkoper dan overal meer haren. Voor een kudde: BALANCED dichtbij en kaarten vanaf ongeveer 10 m.

## Opnieuw maken

De volgorde staat in [docs/genesis/README.md](../genesis/README.md). Cijfers: [metingen.json](metingen.json) en [beweging.json](beweging.json).
