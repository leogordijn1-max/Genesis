"""Vacht uitrekenen en als kale haren opslaan. Zelfde haren als de render, zonder dat Blender ze tijdens het renderen opnieuw hoeft te bouwen.

blender -b MODEL.blend --python-exit-code 1 -P tools/vacht/bak.py -- UIT.blend [deel] [dikte] [naam]

deel 1 = alle haren (eindkwaliteit), bijvoorbeeld .12 met dikte 2.6 voor een lichte werkkopie. Lagen gaan een voor een, dus het geheugen blijft laag.
UIT bevat een collectie (naam, standaard MAMMOET_KLAAR) om in een andere scene te koppelen. De vacht staat vast in de huidige houding: na een andere pose opnieuw bakken.
"""
import sys, time
from pathlib import Path
import bpy, numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "dier")]; import groom, beeld, weergave

arg = sys.argv[sys.argv.index("--") + 1:]; uit = Path(arg[0]).resolve(); deel = float(arg[1]) if len(arg) > 1 else 1.; dikte = float(arg[2]) if len(arg) > 2 else 1.; t0 = time.time(); D = bpy.data
if uit.exists() and "bak" not in uit.stem: raise SystemExit(f"{uit.name} bestaat al")
lagen = weergave.lagen(); klaar = []; som = 0
for o in lagen:
    o.hide_viewport = True
    for d in list(o.animation_data.drivers if o.animation_data else []): o.driver_remove(d.data_path)
for o in lagen:
    m = o.modifiers[0]; groom.ingang(m, "Wortels: Weergave", deel); groom.ingang(m, "Dikte: Werkvenster", dikte); o.hide_viewport = False; bpy.context.view_layer.update(); c = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; n, k = len(c.points), len(c.curves)
    P = np.empty(n * 3, np.float32); c.attributes["position"].data.foreach_get("vector", P); R = np.empty(n, np.float32); c.attributes["radius"].data.foreach_get("value", R); A = {}
    for naam in ("vacht_pigment", "vacht_rood", "vacht_toeval", "vacht_stof"):
        a = c.attributes[naam]; q = np.empty(len(a.data), np.float32); a.data.foreach_get("value", q); A[naam] = q if a.domain == "CURVE" else q.reshape(k, -1)[:, 0].copy()
    stof = o.data.materials[0]; o.hide_viewport = True; del c; bpy.context.view_layer.update()
    b = D.hair_curves.new("bak_" + o.name[6:]); b.add_curves([n // k] * k); b.attributes["position"].data.foreach_set("vector", P); (b.attributes.get("radius") or b.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", R)
    for naam, q in A.items(): b.attributes.new(naam, "FLOAT", "CURVE").data.foreach_set("value", q)
    b.materials.append(stof); klaar.append((o.name[6:], b)); som += k; print("LAAG", o.name, k, "haren", n, "punten", f"{time.time() - t0:.0f}s", beeld.geheugen(), "MB", flush=True); del P, R, A
for o in [o for o in D.objects if o.type == "CURVES"]: D.objects.remove(o)
for g in [g for g in D.hair_curves if not g.name.startswith("bak_")]: D.hair_curves.remove(g)
C = D.collections.new(arg[3] if len(arg) > 3 else "MAMMOET_KLAAR"); sc = bpy.context.scene; sc.collection.children.link(C)
for naam, b in klaar: o = D.objects.new("vacht_" + naam, b); C.objects.link(o)
for o in [o for o in D.objects if o.type == "MESH"]:
    C.objects.link(o); k = o.data.shape_keys       # vorm vastzetten; de lege sleutels kosten per stuk evenveel geheugen als het net
    if k: v = np.empty(len(o.data.vertices) * 3, np.float32); actief = max(k.key_blocks[1:], key=lambda s: s.value, default=k.reference_key); actief.data.foreach_get("co", v); o.shape_key_clear(); o.data.vertices.foreach_set("co", v); o.data.update()
D.libraries.write(str(uit), {C}, fake_user=True, compress=False); print("GEBAKKEN", uit.name, som, "haren", round(uit.stat().st_size / 1e6), "MB", f"{time.time() - t0:.0f}s")
