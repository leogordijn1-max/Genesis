"""Kiest het renderapparaat voor Cycles, zodat dezelfde scripts op elke computer werken.

Gebruik in een renderscript, na het instellen van de Cycles-engine:

    sys.path.insert(0, str(Path(__file__).resolve().parent))   # map met apparaat.py
    import apparaat
    apparaat.kies(bpy.context.scene)

Volgorde bij automatische keuze: OPTIX, CUDA, HIP, ONEAPI, METAL en anders de CPU.
Met de omgevingsvariabele GENESIS_RENDER kies je zelf: auto (standaard), cpu, optix, cuda, hip, oneapi of metal.
Is het gevraagde apparaat er niet, dan valt het script terug op de CPU en meldt dat.

Alleen het apparaat verandert. Samples, denoising, bounces en resolutie blijven zoals het script ze zet,
dus de beeldkwaliteit is gelijk. GPU en CPU geven ander ruispatroon, geen andere belichting.
Werkt ook met --factory-startup en read_factory_settings: de keuze staat in het script, niet in je voorkeuren.
"""
import os

import bpy

VOLGORDE = ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL")


def _cpu(sc, reden):
    sc.cycles.device = "CPU"
    info = {"apparaat": "CPU", "reden": reden}
    print("RENDER apparaat CPU (%s)" % reden)
    return info


def kies(sc=None, keuze=None):
    """Zet sc.cycles.device en de Cycles-voorkeuren. Geeft een dict terug voor rapporten."""
    sc = sc or bpy.context.scene
    keuze = (keuze or os.environ.get("GENESIS_RENDER") or "auto").strip().upper()
    if keuze == "CPU":
        return _cpu(sc, "gevraagd met GENESIS_RENDER")
    try:
        cy = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return _cpu(sc, "Cycles-add-on niet geladen")
    oud = cy.compute_device_type
    soorten = VOLGORDE if keuze == "AUTO" else (keuze,)
    for soort in soorten:
        try:
            cy.compute_device_type = soort
        except TypeError:  # dit platform of deze build kent dit type niet
            continue
        cy.get_devices_for_type(soort)
        gpu = [d for d in cy.devices if d.type == soort]
        if not gpu:
            continue
        for d in cy.devices:
            d.use = d.type == soort
        sc.cycles.device = "GPU"
        namen = [d.name for d in gpu]
        print("RENDER apparaat %s: %s" % (soort, ", ".join(namen)))
        return {"apparaat": soort, "namen": namen}
    cy.compute_device_type = oud  # laat de voorkeuren van een open Blender ongemoeid
    return _cpu(sc, "geen GPU gevonden" if keuze == "AUTO" else "%s niet beschikbaar" % keuze)
