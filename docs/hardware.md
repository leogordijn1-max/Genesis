# Hardwareprofielen

Genesis draait op twee computers. De renderscripts kiezen zelf het renderapparaat via [tools/apparaat.py](../tools/apparaat.py). Daardoor werken dezelfde opdrachten op beide machines zonder aanpassing.

## Hoe de keuze werkt

1. Het script zet Cycles als engine en roept `apparaat.kies()` aan.
2. Die probeert achtereenvolgens OptiX, CUDA, HIP, oneAPI en Metal. Het eerste type met een echte GPU wint. Alleen die GPU doet mee, de CPU niet.
3. Vindt het niets, dan rendert Cycles op de CPU. Dat is de laptopsituatie.
4. De keuze komt in het rapport: `device` in report.json van de vormcheck, `apparaat` in tijden.json van `mammoet/beeld.py`, en de regel `RENDER apparaat …` in de uitvoer.

Samples, denoising, bounces en resolutie blijven zoals elk script ze zet. Een GPU-render is dus even goed als een CPU-render. In de vormcheck-test waren de beelden van OptiX en CPU zelfs pixel voor pixel gelijk. Bij hogere samples, haar of glas kan het ruispatroon licht verschillen. De belichting verandert niet.

De keuze staat in het script en niet in je Blender-voorkeuren. Dat moet ook zo, want `--factory-startup` en `read_factory_settings` laden de voorkeuren niet.

### Zelf kiezen

```powershell
$env:GENESIS_RENDER = 'cpu'      # laptopsituatie nabootsen of vergelijken
$env:GENESIS_RENDER = 'optix'    # alleen OptiX; anders CPU met een melding
Remove-Item Env:GENESIS_RENDER   # terug naar automatisch
```

### Scripts die renderen

| Script | Engine | Apparaat |
|---|---|---|
| `tools/vormcheck.py` | Cycles | automatisch (voorheen vast CPU) |
| `tools/mammoet/beeld.py` | Cycles | automatisch (voorheen vast CPU) |
| `tools/retopo/baktest.py` | Cycles, bakken | automatisch (voorheen vast CPU) |
| `tools/retopo/strijk.py` | Cycles | automatisch (voorheen de instelling van het bestand, meestal CPU) |
| `tools/retopo/kijk.py` | Workbench | niet van toepassing |
| `tools/benchmark.py` | Cycles | automatisch |

## Profiel 1 · laptop

| | |
|---|---|
| Processor | Intel Core 7 150U |
| GPU | geïntegreerde Intel Graphics (driver 32.0.101.7079) |
| Geheugen | 32 GB |
| Systeem | Windows 11, Blender 5.3.1 |
| Cycles | CPU. Geen bruikbare GPU: oneAPI vraagt een Intel Arc-kaart. |
| Eevee | Intel-GPU via Vulkan |

## Profiel 2 · vaste pc

| | |
|---|---|
| Processor | AMD Ryzen 5 7600X, 6 kernen |
| GPU | NVIDIA GeForce RTX 4070 SUPER, 12 GB (driver 610.88) |
| Geheugen | 32 GB |
| Systeem | Windows 11 Pro, Blender 5.3.1 |
| Cycles | OptiX op de RTX 4070 SUPER. De geïntegreerde Radeon (HIP) doet niet mee. |
| Voorkeuren | OptiX met alleen de RTX, Node Wrangler en MCP aan, Allow Online Access aan |

## Benchmarks

Haarproef met `tools/benchmark.py`: 200.000 haren, 640 × 360, 16 samples, zonder denoising.

| Apparaat | Seconden |
|---|---|
| Laptop, processor | 11,6 |
| Vaste pc, processor | 4,6 |
| Vaste pc, OptiX | 1,5 |

Bij zo'n kleine proef telt het opstarten zwaar mee, dus de videokaart wint in een groot beeld meer. Metingen van echte beelden staan in [fase 6B](fase6b/README.md).

## Realtime in Unreal

Vaste pc, Unreal 5.9.0, native 1080p, wandeling langs 50 behaarde proefwezens in een leeg level: 111 fps stilstaand, 77 fps bewegend. Leeg level: 280 fps. Zie [fase 7.5B](fase7.5b/README.md) voor de voorwaarden en wat niet bewezen is. De laptop is niet gemeten.

Zelfde pc, een volledig behaarde mammoet op 4 m, native 1080p: 45 fps met 1,4 miljoen haren, 74 fps met 400.000. Met 200.000 haren en TSR 67%: 111 fps. Zie [fase 7.5C](fase7.5c/README.md).

Na fase 7.5D, zelfde pc en afstand: 60 fps met 1 miljoen haren, 83 fps met 400.000, 112 fps met 200.000 en TSR 67%. Zie [fase 7.5D](fase7.5d/README.md).

Dezelfde mammoet bewegend op een skelet (fase 8A), op 4 m: 53 fps met 1 miljoen haren, 77 fps met 400.000, 110 fps met 200.000 en TSR 67%. Zie [fase 8A](fase8a/README.md).

Met de rekenende slurf (fase 8A.5) blijft de framerate met vacht gelijk: 106 fps voor het hele dier. De processor is per beeld 5 tot 8 ms kwijt in plaats van 1,5. Vier kale dieren tegelijk halen 128 fps, acht 81. Zie [fase 8A.5](fase8a5/README.md).

Lopend met alles aan (fase 8B) haalt hij 106 fps, met een schouder van dichtbij 75. De processor rekent dan 8,7 ms per beeld. Zie [fase 8B](fase8b/README.md).
