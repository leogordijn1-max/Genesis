"""Algemeen deel 4: een profiel toepassen op een dier. Maakt velden, gidsen en een los Hair Curves-object per laag."""
import sys, time
from pathlib import Path
import bpy, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gidsen as G, knopen, stof


def lees(me, naam, n, c=1): a = np.empty(n * c, np.float32); me.attributes[naam].data.foreach_get("vector" if c == 3 else "value", a); return a.reshape(-1, c) if c > 1 else a


def schrijf(me, naam, w, soort="FLOAT", domein="POINT"):
    if naam in me.attributes: me.attributes.remove(me.attributes[naam])
    a = me.attributes.new(naam, soort, domein); a.data.foreach_set("vector" if soort in ("FLOAT2", "FLOAT_VECTOR") else "value", np.ascontiguousarray(w).ravel())


def net(o):
    """Rusthouding als arrays: punten, vierhoeken, normalen, uv per hoek."""
    m = o.data; n = len(m.vertices); V = np.empty(n * 3); (m.shape_keys.reference_key.data if m.shape_keys else m.vertices).foreach_get("co", V); V = V.reshape(-1, 3); q = len(m.polygons); t = np.empty(q, np.int32); m.polygons.foreach_get("loop_total", t)
    if (t != 4).any(): raise SystemExit("De generator verwacht een huid van alleen vierhoeken")
    F = np.empty(q * 4, np.int32); m.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 4); U = np.empty(q * 8); m.uv_layers.active.data.foreach_get("uv", U); k = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); N = np.zeros_like(V)
    for i in range(4): np.add.at(N, F[:, i], k)
    return V, F, G.een(N), U.reshape(-1, 4, 2)


def haarobject(naam, huid, coll):
    c = bpy.data.hair_curves.new(naam); o = bpy.data.objects.new(naam, c); coll.objects.link(o); c.surface = huid; c.surface_uv_map = huid.data.uv_layers.active.name; o.parent = huid; return o


def ingang(mod, naam, w):
    """Zet een ingang van een laag op naam, bijvoorbeeld ingang(mod, 'Groot: Sterkte', .8)."""
    i = next(q for q in mod.node_group.interface.items_tree if q.item_type == "SOCKET" and q.in_out == "INPUT" and q.name == naam); s = getattr(mod.properties.inputs, i.identifier); s.value = type(s.value)(w) if isinstance(w, (int, float)) else w


def maak(huid, profiel, extra=(), maskers=None, alleen=None, log=print):
    """huid = meshobject met UV's; profiel = module of namespace met PUNTEN, LAGEN enz.; maskers = extra factor 0 tot 1 per punt."""
    t0 = time.time(); V, F, N, U = net(huid); me = huid.data; huid.add_rest_position_attribute = True; namen = list(profiel.LAGEN); K = []
    for p in profiel.PUNTEN: K.append({"op": 0., "warrig": 0., **p, **{f"L{i}": x for i, x in enumerate(p["lengte"])}, **{f"D{i}": x for i, x in enumerate(p["dicht"])}})
    veld = G.veld(V, N, K, [f"L{i}" for i in range(len(namen))] + [f"D{i}" for i in range(len(namen))] + ["donker", "stof", "op", "warrig"]); D0 = veld["richting"]; fac = np.ones(len(V)) if maskers is None else maskers; kort = np.ones(len(V)); rand = np.zeros(len(V))
    for z in profiel.VRIJ:         # ogen, mond: kort en kaal rond een punt, haren wijzen ervan weg
        for sy in ((1, -1) if z.get("spiegel", True) else (1,)):
            c = np.array(z["plek"]) * (1, sy, 1); c = np.array(z["ook"]) if sy < 0 and "ook" in z else c; a = np.linalg.norm(V - c, axis=1); w = 1 - G.zacht(a, z["binnen"], z["buiten"]); fac = fac * (1 - z.get("kaal", 1.) * (1 - G.zacht(a, z["binnen"] * .8, z["binnen"] * 1.15))); kort *= 1 - w * (1 - z["kort"]); weg = V - c; weg -= N * (weg * N).sum(1, keepdims=True); D0 = G.een(D0 + G.een(weg) * (w * z.get("weg", .8))[:, None]); rand = np.maximum(rand, w)
    fac = fac * (profiel.dichtfactor(V, F, N) if hasattr(profiel, "dichtfactor") else 1.); lang = profiel.lengtefactor(V, N) if hasattr(profiel, "lengtefactor") else np.ones((len(V), len(namen))); war = veld["warrig"]; schrijf(me, "vacht_warrig", war)
    draai = (1 + war)[:, None] * profiel.WIRWAR * G.ruis(V, .5, 77)[:, :1] + .5 * (1 + war)[:, None] * profiel.WIRWAR * G.ruis(V, .16, 78)[:, :1]; D0 = G.een(D0 * np.cos(draai) + np.cross(N, D0) * np.sin(draai))
    vlek = G.ruis(V, .7, 81)[:, 0] * .25 + G.ruis(V, .18, 82)[:, 0] * .18; schrijf(me, "vacht_donker", veld["donker"] + vlek); schrijf(me, "vacht_stof", np.clip(veld["stof"] * (1 + G.ruis(V, .35, 83)[:, 0]), 0, 1)); groep = profiel.groep(V, N) if hasattr(profiel, "groep") else np.zeros(len(V), int); schrijf(me, "groep", groep.astype(np.int32), "INT")
    lijf = G.Lijf(V, F, extra, [(tuple(c), r) for c, r in profiel.BOLLEN], profiel.GROND); nodig = {"rest_position", "groep", "vacht_donker", "vacht_stof", "vacht_warrig", me.uv_layers.active.name}; knopen.maak([a.name for a in me.attributes if a.domain in ("POINT", "CORNER", "FACE") and not a.is_internal and a.name not in nodig and a.name not in ("position", "material_index") and not a.name.startswith("vacht_d_")], me.uv_layers.active.name); coll = bpy.data.collections.get("VACHT") or bpy.data.collections.new("VACHT")
    if coll.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(coll)
    wol = veld["L0"] * kort / 100; uit = {}; log(f"velden {time.time() - t0:.0f}s")
    for i, (naam, l) in enumerate(profiel.LAGEN.items()):
        if alleen and naam not in alleen: continue
        L = np.maximum(veld[f"L{i}"] * lang[:, i] * kort / 100, .008); d = np.clip(veld[f"D{i}"] * fac * (1 - rand * l.get("rand", 0.)), 0, 8); d[d < .004] = 0; schrijf(me, "vacht_d_" + naam, d); g = l["gidsen"]
        T, vl, ho, b = G.plekken(V, F, .15 + profiel.gidsgewicht(V), g["aantal"], 11 + i); s = lambda a: (a[T] * b.reshape(b.shape + (1,) * (a.ndim - 1))).sum(1); P, n, r = s(V), G.een(s(N)), G.een(s(D0)); uv = (U[vl[:, None], ho] * b[..., None]).sum(1)
        X = G.groei(P, n, r, s(L), s(wol) * g["ligt"], lijf, g.get("punten", 12), np.clip(g["opstaan"] + s(veld["op"]), 0, .95), g["buigen"], g["volgen"], g["wild"] * (1 + s(war)), g.get("golf", .3), 21 + i, g.get("zwerf", 0.) * (1 + .5 * s(war)))
        o = haarobject("gidsen_" + naam, huid, coll); c = o.data; c.add_curves([X.shape[1]] * len(X)); c.attributes["position"].data.foreach_set("vector", X.astype(np.float32).ravel()); schrijf(c, "surface_uv_coordinate", uv.astype(np.float32), "FLOAT2", "CURVE"); schrijf(c, "gids_n", n.astype(np.float32), "FLOAT_VECTOR", "CURVE"); schrijf(c, "groep", groep[T[:, 0]].astype(np.int32), "INT", "CURVE"); o.hide_render = True; o.hide_viewport = False; o.hide_set(True)
        h = haarobject("vacht_" + naam, huid, coll); mod = h.modifiers.new("GEN_Vacht", "NODES"); mod.node_group = bpy.data.node_groups["GEN_Vacht_Laag"]; mt = stof.haarstof("haar_" + naam, **{**profiel.STOF, **l.get("stof", {})}); h.data.materials.append(mt)
        for k, w in {"Huid": huid, "Gidsen": o, "Stof": mt, "Punten": l["punten"], "Zaad": 100 * (i + 1), "Wortels: Masker": "vacht_d_" + naam, "Grond: Hoogte": -1000. if profiel.GROND is None else .002, **l["knoppen"]}.items(): ingang(mod, k, w)
        uit[naam] = h; log(f"laag {naam}: {len(X)} gidsen, {time.time() - t0:.0f}s")
    C = bpy.context.scene.cycles_curves; C.shape = "RIBBONS"; C.subdivisions = 2; return uit
