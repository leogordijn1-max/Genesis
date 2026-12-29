# Genesis | Van vorm naar vacht

Begin met [de leerroute](docs/route.md) en bekijk [alle opdrachten](docs/skills.md). Een nieuw wezen of een nieuwe wereld maken? Start bij de [Genesis-bibliotheek](docs/genesis/README.md).

Een eerste proef zonder downloads van dieren, betaalde API's of externe rekenkracht. Het pakket bevat een eigen Claude Code-skill en een zelfstandig Blender-script. Claude is optioneel. Je bestaande abonnement heeft eigen gebruikslimieten.

## Start op Windows

Clone de repository of pak de GitHub-zip uit en open de map met CLAUDE.md. Controleer met Get-ChildItem -Force of .claude, tools en README.md naast elkaar staan. Bewaar bestaande bestanden als je die al hebt. Open PowerShell in die map. Sluit eventueel andere zware programma's.

```powershell
$blender = (Get-Command blender.exe -ErrorAction SilentlyContinue).Source
if (-not $blender) {
    $blender = Get-ChildItem 'C:\Program Files\Blender Foundation' -Filter blender.exe -Recurse -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $blender) { throw 'Geef het volledige pad naar blender.exe op in $blender.' }
& $blender --version
$run = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
& $blender -b --factory-startup --python-exit-code 1 -P tools/vormcheck.py -- "reviews/test-$run" --test
```

Verwacht vier beelden van twee eenvoudige volumes en report.json met versie, aantal meshes, begrenzing in scène-eenheden en tijd per beeld. De proef test installatie en camerastand, geen realistische rendertijd. Getest in Blender 4.3.2 op Linux met de ingebouwde test en een opgeslagen kubus, en op 28 december 2026 in Blender 5.3.1 op Windows 11 met de ingebouwde test (exitcode 0, vier beelden bekeken).

## Blender MCP op Windows

De verbinding is optioneel, de vormcheck werkt zonder. Getest met Blender 5.3.1, de Blender-connector 1.0.1 in Claude en de MCP-add-on 1.0.3 van Blender Lab. De add-on vraagt Blender 5.1 of nieuwer.

1. Installeer in Claude de connector Blender van Blender Lab. Gebruik één connector. Het project mcp-for-blender van ahujasid is een andere implementatie, installeer die er niet naast.
2. Sluit Blender. Voeg in PowerShell de officiële repository toe en installeer de add-on. $blender komt uit de startopdracht hierboven. Online toegang geldt hier alleen voor deze opdrachten.

```powershell
& $blender --online-mode --command extension repo-add --name "Blender Lab" --url "https://lab.blender.org/" blender_lab
& $blender --online-mode --command extension sync
& $blender --online-mode --command extension install blender_lab.mcp
```

3. Open Blender en ga naar Edit > Preferences. Zet onder System de optie Allow Online Access aan. Zonder die optie start de server van de add-on niet, ook al luistert die alleen op localhost, poort 9876. Zet onder Add-ons MCP en Node Wrangler aan. De server start daarna automatisch met Blender.
4. Voeg de Blender-map toe aan je gebruikers-PATH, zodat de achtergrondtools blender.exe vinden. Bestaande vermeldingen blijven staan en een dubbele vermelding wordt overgeslagen. Herhaal dit als een nieuwe Blender-versie in een andere map komt.

```powershell
$map = Split-Path $blender
$sleutel = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
$oud = [string]$sleutel.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($oud -split ';').TrimEnd('\') -contains $map) {
    'Blender staat al in PATH.'
} else {
    $sleutel.SetValue('Path', ($oud.TrimEnd(';') + ';' + $map).TrimStart(';'), 'ExpandString')
    'Blender toegevoegd aan PATH.'
}
$sleutel.Close()
[Environment]::SetEnvironmentVariable('BLENDER_PATH', $blender, 'User')
```

De laatste regel legt BLENDER_PATH vast en meldt de wijziging aan Windows. Alleen BLENDER_PATH was in de test met connector 1.0.1 niet genoeg, omdat die variabele de connector niet bereikte. Sluit Claude daarna af via het pictogram in het systeemvak (Quit) en start opnieuw. Het venster sluiten is geen herstart.

5. Controleer met een geopende Blender of Claude de objecten in de scène kan noemen. Bij de melding Cannot connect to Blender at localhost:9876 staat Blender niet open of draait de server niet.

Via deze verbinding kan Claude willekeurige Python-code in Blender uitvoeren. Bewaar je werk eerst en gebruik oplopende versies. Renders via de MCP-tool komen in een tijdelijke map van Blender terecht, ook als je een ander pad opgeeft. Kopieer wat je wilt houden.

## Je eerste oefening

1. Maak een leeg bestand. Kies metrische eenheden. Gebruik Z omhoog, de neus wijst naar negatieve X. Bewaar als models/local/mammoth-v001.blend na aanmaken van die map. Gebruik voor de vormstudie enkel meshobjecten. Een vloer kan GROUND heten, dan telt die niet mee.
2. Maak in Object Mode via Add > Mesh > UV Sphere losse volumes voor borstkas, bekken, schoudermassa en kop. Gebruik G om te verplaatsen en S gevolgd door X, Y of Z om gericht te schalen. Werk in zijaanzicht. Laat de rug vanaf de schouders aflopen. Maak de frontale breedte pas daarna kloppend.
3. Bouw vier poten uit eenvoudige cilindervormen en afzonderlijke voeten. Controleer de onderkant op één grondvlak. Voeg oorvormen, een taps toelopende slurf en twee gebogen slagtanden toe. Gebruik voor gebogen delen enkele ringen geëxtrudeerd uit een open cilinder. Sla een nieuwe versie op voor het samenvoegen.
4. Laat de vacht weg. Beoordeel of het dier ook zonder textuur en sneeuw herkenbaar is. Gebruik fossielen als referentie voor botverhoudingen en een levende olifant om beweging te bestuderen. Behandel haarkleur, exacte haarlengte en het gedrag van dit individu als reconstructie. Voor een fantasiedier vervang je deze referenties door eigen schetsen en beschrijf je hoe het zijn gewicht draagt.
5. Gebruik in dezelfde PowerShell-sessie onderstaande opdracht. Pas de bestandsnaam aan wanneer nodig.

```powershell
$run = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
& $blender -b --disable-autoexec models/local/mammoth-v001.blend --python-exit-code 1 -P tools/vormcheck.py -- "reviews/mammoet-$run"
```

Of open Claude Code in Genesis en gebruik /vormcheck --test en daarna /vormcheck models/local/mammoth-v001.blend. Start de sessie opnieuw als de skill niet verschijnt. Het script wijzigt de scène uitsluitend in een apart proces. Het slaat geen .blend op. Alleen voor vertrouwde, eenvoudige meshscènes met één zichtbare view layer. Curves, haar en losse instances zijn geen onderdeel van deze vormtest. De vier kijkrichtingen zijn vast, de uitsnede past zich per bestand aan. Vergelijk verhoudingen en maten, geen absolute pixelhoogte. Geen automatische anatomiescore.

## Leerroute en gratis gereedschap

| Moment | Keuze | Proef voordat je verdergaat |
|---|---|---|
| Grove vorm | Blender Mirror, Sculpt Grab en Voxel Remesh op een kopie. Bewaar slagtanden en ogen apart. | Controleer de silhouetten. Remesh kan fijne details en eerdere topologie kosten. |
| Beweegbare huid | Eerst eenvoudige handgelegde ringen rond ogen, kaak, slurf en knieën. Mirror en Shrinkwrap voor de rest. LoopTools optioneel voor gelijkmatig verdelen. | Buig één knie en de slurf op een testkopie. Pas de ringen aan bij dichtknijpen. QuadriFlow of Instant Meshes geeft een alternatief vertrekpunt, controleer de gewrichten opnieuw. |
| Detail | UV's en Multires na de grove vorm. Maak plooien bij slurf en oog eerst op één klein gebied. | Wissel tussen strijklicht en diffuus licht. Houd details die in de beoogde uitsnede te zien zijn. |
| Vacht | Hair Curves op de definitieve huid met UV's. Maak gidsen voor onderwol en langere dekharen apart. Interpolate Hair Curves en Clump in Geometry Nodes. | Test één schouder. Varieer richting, lengte en bundeling apart. Houd de dichtheid in de viewport laag. Controleer wortels bij een gebogen schouder. |
| Sneeuw | Zelf gesculpteerde voorgrond, verre terreinlagen met Noise en Displace. Eventueel A.N.T. Landscape. Maak eerst een afdruk met een verhoogde rand en samengedrukte kern. | Controleer of de voet steun heeft en of de afdruk leesbaar blijft met laag zijlicht. Voor volledig eigen materiaal gebruik Noise, Bump en Roughness. Een optionele CC0-sneeuwtextuur kan als vergelijking dienen. |
| Licht | Begin met één grote Area en een zwakke World. Eén Sun voor de sneeuwscène. Node Wrangler voor materiaalkoppelingen. | Test één camera op ooghoogte van een mens. Kijk of de haren loskomen van de sneeuw zonder witte partijen uit te branden. |
| Animatie | Eenvoudige armature, IK voor poten, slurfketen en correctieve shape keys. | Eerst een gewichtsverplaatsing van twee seconden zonder vacht. Pas na goed voetcontact haar, wind en sneeuw toevoegen. |

## Rekenbudget

Gebruik Solid voor modelwerk, Eevee voor materiaalproeven en Cycles voor de eindcontrole. De renderscripts kiezen zelf het snelste apparaat: OptiX op de vaste pc, de CPU op de laptop. Zie [hardwareprofielen](docs/hardware.md) voor beide computers, de metingen en hoe je met GENESIS_RENDER een apparaat afdwingt. Begin bij 640 × 360, 16 samples en denoising voor een lichttest. Vergelijk een 100%-uitsnede van de vacht ook zonder denoising. Gebruik 1K-materialen tot een close-up meer vraagt. Dit zijn startwaarden, geen gemeten limieten.

### Gemeten op de projectlaptop

Intel Core 7 150U, geïntegreerde Intel Graphics (driver 32.0.101.7079), 32 GB RAM, Windows 11, netstroom, Blender 5.3.1. Eén meting per instelling op 28 december 2026, 640 × 360, vlak proefoppervlak met rechte haren die vrijwel het hele beeld vullen.

| Engine | Haren | Samples | Denoising | Seconden |
|---|---|---|---|---|
| Cycles CPU | 0 | 16 | uit | 1,5 |
| Cycles CPU | 20.000 | 16 | uit | 11,0 |
| Cycles CPU | 200.000 | 16 | uit | 11,6 |
| Cycles CPU | 200.000 | 16 | aan | 16,7 |
| Cycles CPU | 200.000 | 64 | uit | 44,7 |
| Eevee, eerste render | 200.000 | 16 | n.v.t. | 8,5 |
| Eevee, tweede render | 200.000 | 16 | n.v.t. | 2,0 |

De metingen van de vaste pc met de RTX 4070 SUPER staan in [hardwareprofielen](docs/hardware.md).

Cycles vindt op deze laptop geen bruikbare GPU. De handleiding vraagt voor oneAPI een Intel Arc-kaart. Eevee gebruikt de Intel-GPU via Vulkan. Denoising maakte de haren zichtbaar zachter. Begin voor een eindbeeld bij 1920 × 1080 en 128 samples. Omgerekend uit de meting met 64 samples is dat ongeveer 13 minuten per beeld. Dat is een schatting, geen meting. Een haarmateriaal, twee vachtlagen en sneeuw kosten waarschijnlijk meer. Piekgeheugen is niet gemeten.

Test steeds hetzelfde camerastandpunt zonder vacht, met korte vacht en met beide lagen. Noteer versie, tijd, piekgeheugen en wat zichtbaar verbetert. Schat animatietijd met drie representatieve frames op eindresolutie. Tien seconden bij 24 fps is 240 frames. Bij twee minuten per frame kost dat acht uur. Kies eerst één sterk stilstaand beeld.

## Geselecteerde bronnen

- [Claude Code skills](https://code.claude.com/docs/en/skills) en [Blender MCP van Blender Lab](https://www.blender.org/lab/mcp-server/) met [broncode](https://projects.blender.org/lab/blender_mcp). Behoud een werkende verbinding en volg de installatiestappen hierboven. Het lokale script werkt zonder MCP.
- [Openbare Blender-skill](https://github.com/promptbyprompt/claude-blender-skill). Interessant voor het inspecteren van renders. De eigen vormcheck is kleiner en laat de maker het modelwerk doen.
- [Remesh](https://docs.blender.org/manual/en/4.5/sculpt_paint/sculpting/tool_settings/remesh.html), [LoopTools](https://extensions.blender.org/add-ons/looptools/), [Instant Meshes](https://github.com/wjakob/instant-meshes).
- [Interpolate Hair Curves](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/hair/generation/interpolate_hair_curves.html), [Clump Hair Curves](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/hair/guides/clump_hair_curves.html), [Node Wrangler](https://docs.blender.org/manual/en/5.2/addons/node_wrangler.html). Kies bij afwijkende menu's de handleiding voor je eigen Blender-versie.
- [Sneeuw](https://polyhaven.com/a/snow_02), [winterlicht](https://polyhaven.com/a/snowy_field), [licentie van de assets](https://polyhaven.com/license). Download desgewenst handmatig. Geen diermodellen importeren.
- [Cycles](https://docs.blender.org/manual/en/latest/render/cycles/gpu_rendering.html), [SheepIt](https://www.sheepit-renderfarm.com/). Alleen later overwegen voor materiaal dat gedeeld mag worden. Controleer versie, bestanden en voorwaarden voor je uploadt.
- [TripoSR](https://github.com/VAST-AI-Research/TripoSR) en [TRELLIS.2](https://github.com/microsoft/TRELLIS.2). Uitgesteld. Een door AI gemaakte mesh slaat juist de oefening over. TRELLIS.2 vraagt bovendien zware NVIDIA-hardware.

## Lokale bestanden

Git negeert onder andere .blend, reviews/, renders/ en alle mappen met de naam local/. Maak zelf een tweede kopie van je werkbestanden. Scripts en lesnotities kunnen in Git. Gebruik voor lokale controles na wijzigingen aan de gereedschappen de instructies in [tests](docs/tests.md).
