# Wat nog gebouwd moet worden

Deze systemen bestaan niet. De tabel zegt wat elk systeem nodig heeft en wat er al klaarligt. De aanpak is een voorstel en is nergens getest.

| Systeem | Wat er klaarligt | Wat ontbreekt | Eerste proef |
|---|---|---|---|
| Schubben en platen | UV, huidkaart met hoogte in mm, keratinestof, richtingsveld van de rimpels | plaatsing in rijen met overlap, maat per lichaamsdeel, vervorming bij buigen | vlak van 20 cm met drie maten schub, gebogen om een cilinder |
| Veren | gidsharen, groeirichting, bakken, pigment | schacht met baarden, dakpanvolgorde, dons, slagpennen aan botten | een veer van dichtbij, daarna een rij van twaalf |
| Vleugels met vlies | `houding.keten`, huidstof met doorschijnen | botten als waaier, dun dubbelzijdig vlies, plooien bij invouwen | een vleugel open en dicht, met dezelfde huid |
| Klauwen en hoorns | `vormbouw.veeg`, keratine- en ivoorstof | groeirand, inzet in de huid, slijtage per vorm | een klauw in een voetkussen |
| Handen | ringennet, `deksel`, vorm met zachte minima | aftakking van vijf vingers, plooien in de handpalm, nagels per vinger | losse hand met drie gebogen vingers |
| Exoskelet | `veeg`, keratinestof, keuring op doorsteek | losse platen met harde randen, gewrichtsvliezen, dunne glans | een poot met drie segmenten |
| Tentakels en staarten als grijper | rekenkern met contact, grijpen en gewicht ([fase 8A.5](../fase8a5/README.md)), `rig/slurf_keten.py` | zuignappen, huid die indeukt, een vertakte keten | een staart van twaalf punten die om een tak draait |
| Fantasie-onderdelen: gloed, kristal, slijm | nodehulp `Net`, wervelveld | stoffen met eigen licht, brekende vormen in huid | een stof per keer op de proefvorm |
| Beweging | volledige rig met besturing, proeven en overdracht ([fase 8A](../fase8a/README.md)) | draf en galop, twee of zes poten, gedrag in een groep, jagen, zwaarder lopen in sneeuw; lopen en alleen leven staan er wel ([fase 8C](../fase8c/RESULTATEN.md)) | een wolf die stapt met de bestaande kern, daarna een draf met zweeffase |
| Rig voor een andere bouw | skeletbouwer, ketens, gewichten met regels voor vier poten | vleugels, kieuwen, zes poten, vingers; de gewichtsregels gaan uit van een vierpotig dier | het profiel van een wolf: vier poten, geen slurf |
| Realtime haar in beweging | groom vast aan bewegende huid, LOD, meting | botsing van haar met het lijf, sneeuw op realtime vacht; traagheid en wind staan er ([fase 8C](../fase8c/RESULTATEN.md)), dichte ondervacht zonder plukjes van dichtbij | gidsharen die tegen een bol botsen, met en zonder gemeten |
| Andere klimaten | terrein, stenen, bergen, licht | gras in blad, bomen, zand, modder, water in beweging, regen | dezelfde steppe in de zomer |
| Spleetpupil en facetoog | oogbol, vocht, ooglidvorm | andere irisvorm | een oog in close-up |

## Zo voeg je een systeem toe

1. Maak een kleine proef op de [proefvorm](../../tools/genesis/proefvorm.py) of op een vlak. Niet meteen op een heel dier.
2. Zet de rekenkern in een module die niets van een soort weet. Alles wat per dier verschilt, is invoer.
3. Zet het onderdeel in [schema.py](../../tools/genesis/schema.py) van `open` naar `getest`, zodra er een meting en een bekeken beeld is.
4. Voeg een toets en een techniek toe. De opdracht `/kennis-toevoegen` heeft de lijst.
