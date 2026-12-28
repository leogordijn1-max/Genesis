# Genesis · wolharige mammoet

Doel voor het eerste shot is een volwassen stier die links door ondiepe sneeuw loopt. Begin met een neutrale stand. Bouw alle vormen zelf vanuit een leeg Blender-bestand. De zes gegenereerde studies geven visuele richting. Ze zijn geen scans, maatvaste projecties of bewijs voor de precieze anatomie.

| Blad | Gebruik |
|---|---|
| [01 · Basis](01-basis.jpg) | Bovenste rij voor de kale vorm. Zijaanzicht bepaalt houding, vooraanzicht de breedte. Onderste rij laat zien hoeveel massa de vacht toevoegt. |
| [02 · Details](02-details.jpg) | Ooglid, oor, huidplooien, overgang naar ivoor, voet en onderwol. Gebruik het aantal afgebeelde nagels niet als anatomische telling. |
| [03 · Extra aanzichten](03-aanzichten.jpg) | Lees de breedte van schouders, taille en bekken. De slurf steekt bovenaan verder vooruit dan op blad 01. Volg daarvoor 01. |
| [04 · Skelet en klei](04-anatomie.jpg) | Studie van de grote massa's. De getekende botten en gewrichten zijn vereenvoudigd. Trek de afgebeelde pijpbeenderen niet letterlijk over voor de rig. |
| [05 · Vacht](05-vacht.jpg) | Richting, plukverdeling en materiaalverschil tussen flank en voet. |
| [06 · Winter](06-winter.jpg) | Licht en compositie voor later. De opgetilde voet hoort uitsluitend bij de bewegingsstudie. |

![Concept voor het eindbeeld](06-winter.jpg)

## Fase 1 · alleen de grote vormen

Kies 3,20 m als schouderhoogte H voor dit individu. [Het Moravisch museum](https://www.mzm.cz/woolly-mammoth/) noemt 2,7–3,4 m voor mannetjes en een hoog gewelfde kop. De overige verhoudingen zijn afgeronde ontwerpkeuzes uit blad 01. Werk in meters, Z omhoog, neus richting negatieve X. Grond op Z=0.

1. Zet een vlakke grondlijn en een meetmarkering op H. Gebruik losse UV-bollen voor borstkas, bekken, schoudermassa en kop. Houd de kop ongeveer op schouderhoogte en de bovenkant van het bekken rond 0,85 H. Laat de rug achter de schouder aflopen. De buik hangt voorlopig rond 0,30 H boven de bodem.
2. Bekijk van voren de breedte van de borst en van boven de vernauwing richting bekken. Houd links en rechts gelijk in de eerste versie. Controleer of de overgang van de koepelvormige kop naar de schouder een ondiepe inzinking heeft.
3. Maak vier poten uit losse segmenten met brede voetvolumes. Zet alle zolen op hetzelfde vlak. Markeer schouder, elleboog, pols, heup, knie en enkel met empties. Gebruik voor oriëntatie van de gewrichten de [bewegingsstudie van levende olifanten](https://pubmed.ncbi.nlm.nih.gov/18723530/). De overdracht naar mammoeten is een hypothese. Houd ruimte voor buiging in plaats van vier rechte kolommen.
4. Maak slurf en slagtanden met taps toelopende meshringen. De slurf heeft geen botten. Latere rigsegmenten dienen alleen voor besturing. Veranker de slagtanden in de bovenkaak en controleer de vrije ruimte links en rechts van de slurf. Laat een kleine opening tussen punt en vloer. Houd de oren klein.
5. Bewaar als models/local/mammoth-v001.blend. Gebruik /vormcheck models/local/mammoth-v001.blend. De controle toont alleen meshobjecten. Controleer in de vier beelden de koepel, de ruglijn, de breedte van de borst en het grondcontact. Beoordeel daarna één correctie in v002. Bewaar beide versies. Stop vóór remesh, huidplooien en haar.

## Fase 2 · spieren als vormstudie

Werk eerst met gladde klei en strijklicht. De [studie van romp, hals en kop van een Indische olifant](https://www.jstage.jst.go.jp/article/ofaj1936/29/1-2/29_17/_pdf) is vergelijkingsmateriaal. Onderstaande volumes zijn voorstellen voor de sculpt, geen gemeten mammoetspieren.

| Regio | Vorm in rust | Proef bij bewegen |
|---|---|---|
| Schouderblad en triceps | Brede schuine massa achter het schouderblad, geleidelijk smaller naar de elleboog | Plaats één voorvoet vooruit en controleer de plooi achter de poot |
| Borst en hals | Verbind de voorpoten met een zachte borstboog, laat ruimte onder de kaak | Laat de kop zakken zonder dat de onderkaak in de borst verdwijnt |
| Flank | Laat ribbenkast overgaan in een zachtere buik zonder harde spierlijnen | Bekijk in driekwartbeeld of de buik nog volume heeft |
| Bil en bovenbeen | Brede bilmassa, voorzijde dij richting knie en een zachtere achterrand | Buig de achterpoot en controleer of de dijmassa behouden blijft |
| Slurf | Dikke basis met afnemende diameter | Maak de binnenbocht compact en de buitenbocht gestrekt, zonder knik |

## Fase 3 · haarproef op één schouder

Het museum noemt 2,5–8 cm onderwol en dekharen tot 90 cm. Dat maximum geldt niet voor de hele vacht. [Het Natural History Museum](https://www.nhm.ac.uk/discover/were-all-mammoths-woolly.html) bespreekt de beperkingen van het bewaarde materiaal. De warme kleur en onderstaande kamrichtingen en lengtes zijn keuzes voor dit ontwerp.

| Zone | Eerste proef met gidsen |
|---|---|
| Kruin | 12–20 cm, naar achter en naar buiten langs de kleine oren |
| Oog en slurf | Zeer korte losse haren, laat ooglidrand en neusopeningen vrij |
| Schouder | 18–30 cm, bovenaan schuin naar achter, lager naar beneden |
| Flank en buik | 30–55 cm, hangende plukken met verspringende punten |
| Onderbeen | 8–16 cm, omlaag, plaatselijk samengeklit nabij de voet |

Test A met alleen 4 cm onderwol, B met toegevoegde dekharen en C met lichte bundeling. Zelfde camera en licht. Begin op 640 × 360, controleer ook zonder denoising. Noteer tijd en zichtbare winst in het [proeflog](../../experiments/README.md).

## Fase 4 · eindbeeld

De [koude, droge grasvlakte van Beringia](https://www.smithsonianmag.com/science-nature/scientists-tracked-movements-17000-year-old-woolly-mammoth-180983064/) inspireert de scène. Bergen, bevroren rivier en zonsopkomst zijn artistieke keuzes. Bouw eerst twee meter sneeuw rond één voet. Laat graspollen door een dunne laag steken en maak een zachte opstaande rand rond de afdruk. Verleng daarna het terrein in drie lagen met de rivier in het midden en bergkammen in de verte. Plaats de camera voor de eerste proef op 1,5 m met 50 mm brandpuntsafstand, laat links loopruimte en plaats de lichte slagtanden tegen een donkere oever. Gebruik laag warm tegenlicht en koele hemelvulling. Eventuele ademcondens begint bij de opening van de slurf. Beoordeel contactschaduw en silhouet voordat mist wordt toegevoegd.
