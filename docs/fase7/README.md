# Fase 7 · Genesis-bibliotheek

Klaar voor de gezamenlijke beoordeling. De kennis en technieken van de mammoet zijn nu doorzoekbaar, los van de mammoet te gebruiken en getest. Er is geen nieuw dier gemaakt en niets geanimeerd. Begin bij de [bibliotheek](../genesis/README.md).

## Wat er is

| Onderdeel | Plek |
|---|---|
| Index met 31 technieken: wanneer, knoppen, combinaties, fouten, bewijs | [technieken.json](../../tools/genesis/technieken.json), met `zoek.py` |
| Algemene modules: vormbouw, houding, keuring, kader, meting, back-up | [tools/genesis](../../tools/genesis) |
| Profielen van de mammoet en twee versies van de mammoetsteppe | [profielen](../genesis/profielen.md) |
| Zes nieuwe skills, elf bestaande verwijzen nu naar de bibliotheek | [skills](../skills.md) |
| Wat nog gebouwd moet worden | [uitbreidingen](../genesis/uitbreidingen.md) |
| Tijd, hergebruik en schatting | [efficientie](../genesis/efficientie.md) |
| Bestanden buiten Git | [bestanden](../genesis/bestanden.md) |

De mammoetscripts staan nog op hun plek. Getallen van het dier zijn uit de modules voor wereld en sneeuw gehaald en staan in het profiel. Het net, de huidvelden en de ogen bevatten nog wel mammoetwaarden. Die losmaken heeft pas zin met een tweede dier ernaast.

## Zelfde beeld als fase 6B?

Zelfde camera, licht en instellingen, 1280x720 met 128 samples en volle vacht. Linksboven het bewaarde bestand van 6B, rechtsboven dezelfde vacht in een wereld uit de nieuwe code, linksonder alles opnieuw opgebouwd. Rechtsonder het verschil tussen 6B en de herbouw, acht keer versterkt.

![Vergelijking](verg_steppe.jpg)

| Vergeleken met 6B | Gemiddeld verschil, van 255 | Conclusie |
|---|---|---|
| Nieuwe code, bewaarde vacht | 0,015 | gelijk op afronding en ruis na |
| Alles herbouwd | 0,65 | landschap gelijk, losse haren en sneeuwplukjes vallen anders |

[Van dichtbij](verg_dier.jpg), links 6B en rechts de herbouw: lokken, kleur en sneeuwverdeling komen overeen, maar niet haar voor haar.

## Herbouw in een lege map

`tools/genesis/herbouw.py` kopieerde alleen bestanden die in Git horen en bouwde alles op, van de maattabel tot de winterwereld. Alle 23 stappen slaagden, samen in 702 seconden. Er ontbrak geen lokaal bestand.

| Onderdeel | Resultaat |
|---|---|
| Basisvorm v005 | huid tot 0,011 mm verschil, overige onderdelen exact |
| Net v007 | huid tot 0,046 mm verschil, zelfde aantal punten |
| Huid in v012 en v014 | zelfde vorm tot 0,12 mm. 22% van de punten heeft een ander nummer |
| Slagtanden | zelfde vorm, ook andere nummers |
| Gidsharen | ongeveer 1% van de punten ligt meer dan 1 mm anders, enkele haren tot 50 cm |
| Volle vacht | het aantal haarpunten scheelt hooguit 36 op 20 miljoen per laag |
| Winterwereld | 59 van 62 onderdelen exact, de andere 3 zonder meetbaar verschil |

**Dus niet volledig reproduceerbaar.** Hetzelfde dier komt terug, dezelfde haren niet. Waarschijnlijk komt dat door de andere puntnummering, waar de haarplaatsing op volgt. Dat is niet apart bewezen. Voor exact hetzelfde beeld heb je de bewaarde bestanden nodig. Alle getallen staan in [herbouw.json](herbouw.json).

Niet herbouwd: de versies v001 tot en met v004, de huidvarianten van fase 3A, de steppe van 6A en het 4K-eindbeeld. De herbouw is op deze pc gedaan, niet op de laptop.

## Werkt het zonder mammoet?

| Proef | Resultaat |
|---|---|
| [Driepoot met vacht](proefvorm.jpg) | Technische vorm, geen dier. Doorloopt vacht, bakken, sneeuw en wereld. Drie zolen vanzelf gevonden |
| [Kale vlakte](proefvlakte.jpg) | Klein wereldprofiel zonder rivier, stenen of dier |

Deze proeven tonen dat de code draait. Ze zeggen niets over hoe mooi een ander dier wordt.

## Toetsen

`python tools/genesis/toets.py` controleert profielen, links, imports, losse modules, gelijkheid met de mammoet, de proefvorm en lokale bestanden. Als proef heb ik in een kopie twee getallen iets veranderd: 1 cm in de houding en 1 cm in het terrein. De toets gaf vier fouten, zoals bedoeld.

De eindcontrole met de back-up vond nog een fout: de proefvorm overschreef `cache/wereld/zolen.npy` van de mammoet. Elk wezen heeft nu een eigen bestand. Het origineel is teruggezet en alle bewaarde bestanden zijn weer gelijk aan de back-up van voor deze fase.

## Bekende beperkingen

- De keten is op één echt dier getest.
- `wereld/controle.py` en `vacht/controle_vacht.py` kennen alleen de mammoet.
- Voor een tweede dier moeten net, naden en huidgebieden deels opnieuw.
- Bij de vergelijkingsrenders was op het laagste punt nog 1,6 GB werkgeheugen vrij, met een tweede Blender open. Een eerdere poging naast de herbouw is door de noodrem gestopt. Sluit andere zware programma's.
