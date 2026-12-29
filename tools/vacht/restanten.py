"""Kleine verbeteringen aan de restanten van fase 4. Werkt alleen op de nieuwe versie; v012 blijft zoals die is."""
import sys
from pathlib import Path
import bpy, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dier")); import stoffen as st


def ivoor(verwering=0.):
    """Minder vezel (houtnerf) en geen slijtageverplaatsing aan de punt, die gaf het knobbeltje."""
    oud = bpy.data.materials["mammoet_ivoor"]; oud.name = "mammoet_ivoor_v012"; g = bpy.data.node_groups.get("GEN_Ivoor"); g.name = "GEN_Ivoor_v012"; m = st.stof("mammoet_ivoor", st.ivoor(), Vezel=.42, Puntslijtage=0., Schilfers=.6 + .4 * verwering, Verwering=verwering, Barstjes=1 - .5 * verwering, Lengtestructuur=1.)
    for k in "LR": d = bpy.data.objects["slagtand." + k].data; d.materials.clear(); d.materials.append(m)
    bpy.data.materials.remove(oud); bpy.data.node_groups.remove(g)


def wimpers(k):
    """Elke wimper was P + t*d + t*t*k. Waar k tegen d in wees klapte de haar terug; dat deel gaat eruit en de buiging wordt begrensd."""
    o = bpy.data.objects["wimpers." + k]; n = len(o.data.vertices); t = np.linspace(0, 1, 9); A = np.stack([np.ones(9), t, t * t], 1); inv = np.linalg.pinv(A)
    for s in o.data.shape_keys.key_blocks:
        a = np.empty(n * 3); s.data.foreach_get("co", a); X = a.reshape(-1, 9, 3, 3); C = X.mean(2); p, d, b = np.einsum("ij,kjl->ikl", inv, C); lg = np.linalg.norm(d, axis=1, keepdims=True); e = d / lg; b = b - e * np.minimum((b * e).sum(1, keepdims=True), 0) ; bn = np.linalg.norm(b, axis=1, keepdims=True); b = b * np.minimum(1, .42 * lg / np.maximum(bn, 1e-9)); M = p[:, None] + t[None, :, None] * d[:, None] + (t * t)[None, :, None] * b[:, None]
        s.data.foreach_set("co", (X - C[:, :, None] + M[:, :, None]).astype(np.float32).ravel())
    s = o.data.shape_keys.reference_key; a = np.empty(n * 3, np.float32); s.data.foreach_get("co", a); o.data.vertices.foreach_set("co", a); o.data.update()


def tandpunt(k, lang=.10):
    """Het dopje op de punt had UV's van elders en kreeg daardoor kleur en reliëf van de tandbasis: het grijze knobbeltje.
    Dopje krijgt de attributen van de punt, en de laatste 10 cm loopt rond toe. Basis en UV's blijven gelijk."""
    d = bpy.data.objects["slagtand." + k].data; n = len(d.vertices)
    def lees(w, naam): a = np.empty(n * 3); w.foreach_get(naam, a); return a.reshape(-1, 3)
    v, tm, tc = lees(d.vertices, "co"), lees(d.attributes["tandm"].data, "vector"), lees(d.attributes["tandco"].data, "vector"); q = tm[:, 2].copy(); mid = lambda a, b: v[(q >= a) & (q < b)].mean(0); as_ = mid(.985, .992) - mid(.955, .962); as_ /= np.linalg.norm(as_)
    eind = (v[q > .90] @ as_).max(); dop = (q < .90) & (v @ as_ > eind - .02) & (np.linalg.norm(v - v[q > .9999].mean(0), axis=1) < .05); goed = np.flatnonzero(q > .9999); print("DOPJE", k, int(dop.sum())); tm[dop] = (0, 0, 1); tc[dop] = tc[goed].mean(0); d.attributes["tandm"].data.foreach_set("vector", tm.astype(np.float32).ravel()); d.attributes["tandco"].data.foreach_set("vector", tc.astype(np.float32).ravel()); q = tm[:, 2]
    m = q > .90; s = (v[m] @ as_).max() - v[m] @ as_; ring = np.array([mid(x, x + .006) for x in np.arange(.915, .992, .006)]); sr = (v[m] @ as_).max() - ring @ as_; hart = np.stack([np.polyval(np.polyfit(sr, ring[:, i], 2), s) for i in range(3)], 1); los = v[m] - hart; los -= (los @ as_)[:, None] * as_; st_ = np.linalg.norm(los, axis=1)
    vak = np.linspace(0, lang, 21); i = np.digitize(s, vak) - 1; nu = np.array([st_[i == j].max() if (i == j).any() else 0 for j in range(20)]); pr = np.interp(s, (vak[1:] + vak[:-1]) / 2, np.maximum.accumulate(nu)); u = np.clip(s / lang, 0, 1); f = np.clip(pr[s < lang].max() * np.sqrt(u * (2 - u)) / np.maximum(pr, 1e-4), .02, 1); f = np.where(s < lang, f, 1); v[m] += (f[:, None] - 1) * los; d.vertices.foreach_set("co", v.astype(np.float32).ravel()); d.update()
