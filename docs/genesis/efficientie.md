# Tijd en hergebruik

Gemeten op de vaste pc: Ryzen 5 7600X, 32 GB, RTX 4070 SUPER met OptiX, Blender 5.3.1.

## Wat kun je zo gebruiken

`python tools/genesis/zoek.py` toont het per techniek. Samengevat:

| Direct, met andere gegevens | Aanpassen | Volledig ontwikkelen |
|---|---|---|
| vormbouw, zachte minima, vegen van tanden en hoorns | ringennet: andere aftakkingen en ringhoogten | schubben, veren, vliezen |
| houding, keuring, kader, meting, back-up | naden en reparatie van het net | handen, gelede poten, exoskelet |
| vachtgenerator, bakken, sneeuw, previews | plooiregels en gebieden per lichaamsdeel | skelet, gewichten, beweging |
| stoffen voor huid, vocht, ivoor en keratine | huidkaarten: indeling in tegels, littekens | bomen, blad, zand, golvend water |
| terrein, afdrukken, begroeiing, bergen, hemel, lucht | ogen: maat, pupil, oogleden | regen, modder, nat oppervlak |
| render, noodrem, apparaatkeuze | adem: plaats van de neusgaten | |

## Rekentijd

De hele keten van maattabel tot winterwereld duurt ongeveer 12 minuten in een lege map: 23 stappen na elkaar, 702 seconden. Er liep deels ander, licht werk naast. De zwaarste stappen:

| Stap | Seconden |
|---|---|
| huidkaarten | 101 |
| ringennet met drie detaillagen | 91 |
| volle vacht bakken | 78 |
| winterwereld bouwen | 74 |
| sneeuw op de volle vacht | 53 |
| huidvelden van het lijf | 47 |

Een eindbeeld komt daar nog bij: 133 seconden in 1080p en 319 seconden in 4K.

## Waar de tijd echt zit

Rekenen is het kleinste deel. Dit is de kloktijd tussen de opleveringen van elke fase, afgeleid uit de Git-geschiedenis. Wachten, overleg en renders zitten erin, dus het zijn bovengrenzen en geen urenstaat.

| Fase | Kloktijd |
|---|---|
| 1 en 1.5, vorm | 2,0 uur |
| 2 en 2.1, net en UV | 4,3 uur |
| 3A, huidstudie, met verhuizing naar de vaste pc | 3,3 uur |
| 3B en 4, volledige huid, ogen, ivoor | 0,7 uur |
| 5, vacht | niet af te leiden: er zat een nacht tussen |
| 5.1, verfijning en houding | 1,5 uur |
| 6A en 6B, wereld | 2,2 uur |

De meeste tijd ging naar het net, het zoeken van de juiste huidaanpak en het opnieuw beoordelen van vacht en licht. Dat zoeken hoeft voor een groot deel niet nog eens.

## Sneller zonder verlies

| Maatregel | Bewijs |
|---|---|
| Vorm eerst op maas 0,03 m bekijken: 5 seconden in plaats van 29 | fase 7 |
| Haren bakken en koppelen in plaats van bouwen tijdens de render | fase 6A |
| `--pixel 1.5` bij huid: 3 tot 4 GB minder videogeheugen, in een uitsnede van het portret geen verschil gezien | fase 3B |
| Losse processen in plaats van threads: kopproef van 111 naar 31 seconden | fase 1.5 |
| Zware taken na elkaar: twee tegelijk activeerden de noodrem | fase 7 |

Handig, maar de winst is niet apart gemeten: een wereld opzetten met `--fijn .03` en een lichte vacht, en bij close-ups alleen een uitsnede renderen met `--regio`.

Nog niet geprobeerd: het ringennet uit een beschrijving per ledemaat opbouwen. Dat is de grootste kans, want elk nieuw lichaam heeft een net nodig.

## Realtime

Overdracht van een behaard proefwezen naar Unreal: ongeveer 2,5 minuut na de eerste keer. De eerste import duurde 5,6 minuut door het compileren van shaders. Een meetronde kost 75 seconden per variant. Budget en cijfers staan in [fase 7.5B](../fase7.5b/README.md).

## Schatting voor een volgend wezen

Tijd voor maken, rekenen en zelf controleren met Claude op deze pc, tot en met een stilstaand eindbeeld. Beoordeling door de maker en animatie tellen niet mee. De schatting rust op een enkel dier en is dus ruw.

| Onderdeel | Tweede groot behaard zoogdier | Sterk afwijkend wezen (vleugels, schubben) |
|---|---|---|
| Referenties, maten, profiel | 0,5 tot 1 uur | 1 tot 2 uur |
| Vorm | 1 tot 2 uur | 2 tot 4 uur |
| Net en UV | 1,5 tot 3 uur | 4 tot 8 uur |
| Huid, ogen, harde delen | 1 tot 2 uur | 2 tot 4 uur |
| Bedekking | 1 tot 1,5 uur | 5 tot 12 uur, nieuw systeem |
| Houding, bakken, wereld, beeld | 1 tot 1,5 uur | 1 tot 3 uur |
| **Samen** | **6 tot 11 uur** | **15 tot 33 uur** |

**Wat de schatting kan breken**

- Het net. Bij de mammoet kostte dit het meest, en `net.py` moet voor elk ander lichaam deels opnieuw.
- Een zichtbaar gezicht. Een roofdier met lippen en tanden vraagt meer dan een mammoet, die zijn mond verbergt.
- Korte vacht. Die verbergt weinig van de huid en het net. De vachtgenerator is alleen op lange vacht en op een technische vorm bekeken.
- Nieuwe systemen. Voor schubben, veren en vliezen bestaat geen eigen meting. Het bereik daar is een inschatting, geen berekening.
- Smaak. Elke extra ronde van gezamenlijke beoordeling komt erbij.
