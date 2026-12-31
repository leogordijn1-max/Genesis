# Eerste project · wolharige mammoet

Eindbeeld voor de proef is één volwassen dier dat door een dunne laag sneeuw stapt. Lage camera, een warm licht langs de haren en een donkere achtergrond achter de slagtanden. Het eerste leerdoel is een herkenbare kale vorm. Start in fase 1.

| Fase | Opdracht | Bewijs om door te gaan |
|---|---|---|
| 1 | /creature-anatomy en /vormcheck | Vier kleibeelden, schouder en bekken benoemd, voeten op het gekozen grondvlak |
| 2 | /organic-sculpting | Voor en na van één schouder, een huidplooi en een slurfbocht |
| 3 | /retopology en /creature-rigging | Gebogen slurf en geteste steunpoot, zonder openingen of ingeklapte ringen |
| 4 | /biomechanics | Korte gewichtsverplaatsing met vaste steunvoet |
| 5 | /skin-materials en /fur-grooming | Close-up van oog en wang, lichtproef van één behaarde schouder |
| 6 | /environment en /cinematography | Schaduw en afdruk sluiten aan op de voet, slagtanden los van de horizon |
| 7 | /performance | Proef op eindresolutie met tijdschatting voor één shot |

Het uitgewerkte basismodel van fase 1 staat in [fase1](fase1/README.md), met scripts, vergelijkingen en metingen. De verfijning tot v005 staat in [fase 1.5](fase1.5/README.md). Het vervormbare net met UV's en testhoudingen (v006) staat in [fase 2](fase2/README.md). De gerichte correcties aan plooien en UV's (v007) staan in [fase 2.1](fase2.1/README.md). De huidstudie van kop en slurf (v008, variant C gekozen) staat in [fase 3A](fase3a/README.md). De volledige huid, ogen, ivoor en nagels (v012, klaar voor beoordeling) staan in [fase 3B](fase3b/README.md). De wintervacht (v013) staat in [fase 5](fase5/README.md). De visuele verfijning (v014, klaar voor beoordeling) staat in [fase 5.1](fase5.1/README.md). De mammoetsteppe met sneeuw, spoor en winterlicht (steppe v001, klaar voor beoordeling) staat in [fase 6A](fase6a/README.md). De fotografische versie met sneeuw op de vacht, adem, stuifsneeuw en nieuwe bergen (steppe v002, klaar voor beoordeling) staat in [fase 6B](fase6b/README.md).

## Eerste kwartier

1. Open een leeg Blender-bestand. Maak in models/local de eerste versie mammoth-v001.blend. Gebruik meters, Z omhoog en de snuit naar negatieve X.
2. Zet een zijaanzicht van een skelet en een frontale referentie naast je viewport. Noteer de bron. Markeer grond, schouder, heup, oog en slagtandbasis. Kies de schouderhoogte als meeteenheid.
3. Maak borstkas, bekken, schoudermassa en kop als vier afzonderlijke bollen. Rek ze per as uit. Bekijk van voren of de schedel tussen de schouders past. Verbeter één verhouding.
4. Sla op en voer /vormcheck models/local/mammoth-v001.blend uit. Voeg in de volgende versie poten en slurf toe. Bewaar ook het eerste beeld zodat je later ziet welke ingreep werkte.

## Verder dan de mammoet

Realtime spelen in Unreal is met een technische driepoot onderzocht in [fase 7.5B](fase7.5b/README.md). De mammoet zelf staat in [fase 7.5C](fase7.5c/README.md), met een viewer om eromheen te lopen. Slurfpunt, ogen en vacht zijn verfijnd in [fase 7.5D](fase7.5d/README.md). Skelet, besturing, vervorming en proefbewegingen staan in [fase 8A](fase8a/README.md). De slurf die grijpt, steunt en meegeeft staat in [fase 8A.5](fase8a5/README.md), met een speelbare testomgeving. Zelf lopen over vlak en oneffen terrein staat in [fase 8B](fase8b/README.md). Zelfstandig leven, met rustiger lopen, zoeken, eten en rusten, staat in [fase 8C](fase8c/RESULTATEN.md).

Alles wat bij de mammoet geleerd is, staat doorzoekbaar in de [Genesis-bibliotheek](genesis/README.md). Begin een nieuw dier met `/nieuw-creature` en een nieuwe wereld met `/nieuwe-omgeving`.

Kies voor een eigen dier eerst massa, ondergrond en manier van bewegen. Teken een zij- en vooraanzicht met gedeelde grondlijn. Markeer welke poten tegelijk dragen en waar spieren en pezen ruimte nodig hebben. Test een extra ledemaat met losse volumes voordat je aan de huid begint.
