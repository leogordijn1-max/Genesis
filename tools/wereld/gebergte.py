"""Bergen, tweede generatie: hoekige toppen, ingesneden door water. bergen.py (fase 6A) blijft bestaan.

Eerst schuine vlakken die samen toppen, graten en zadels vormen. Dan snijdt water vertakte geulen en storten te steile wanden in.
Daarna rotsbanken, puin eronder, en maskers voor helling, hoogte, kromming, wind en beschutting.
"""
import hashlib, json
import bpy, numpy as np
from ruis import zacht, fbm, perlin
from bergen import CACHE

VERSIE = 7          # ophogen als de berekening verandert, anders komt de oude kaart uit de tussenopslag
BUREN = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def vaag(h, n):
    """Snel blokgemiddelde over 2n+1 cellen, twee keer."""
    for _ in range(2):
        g = np.pad(h, n, mode="edge"); c = np.cumsum(np.cumsum(np.pad(g, ((1, 0), (1, 0))), 0, dtype=np.float64), 1); k = 2 * n + 1; h = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / k ** 2
    return h


def toppen(p, X, Y):
    """Hoekige toppen: elke berg is de laagste van vijf tot zeven schuine vlakken met een eigen steilte, het land de hoogste van alle bergen. Dat geeft graten, zadels en ongelijke flanken."""
    r = np.random.default_rng(p["zaad"]); g = p["golf"]; L, B = p["lengte"], p["diepte"]; wx = X + .30 * g * fbm(X, Y, g * .8, 4, p["zaad"] + 1) + .05 * g * fbm(X, Y, g * .16, 3, p["zaad"] + 8); wy = Y + .30 * g * fbm(X, Y, g * .8, 4, p["zaad"] + 2) + .05 * g * fbm(X, Y, g * .16, 3, p["zaad"] + 9); h = np.zeros_like(X); n = int(p["dicht"] * L * B / g ** 2)
    for _ in range(n):
        x0 = r.uniform(0, L); y0 = B * np.clip(r.normal(.50, .17), .1, .9); reeks = np.clip(.55 + 1.0 * perlin(np.array([x0 / (g * 2.6)]), np.array([.3]), p["zaad"] + 3)[0], .12, 1.05); top = p["hoogte"] * reeks * (1 - 1.5 * abs(y0 / B - .5)) * r.uniform(.62, 1.); k = r.integers(5, 8); a = np.sort(r.uniform(0, 2 * np.pi, k)) + r.uniform(0, 6.28); t = np.tan(np.radians(r.uniform(*p["flank"], k))); dx, dy = wx - x0, wy - y0
        val = np.max([(dx * np.cos(q) + dy * np.sin(q)) * s for q, s in zip(a, t)], 0); val = np.maximum(val, np.hypot(dx, dy) * np.tan(np.radians(p["flank"][0] * .62))); h = np.maximum(h, top - val)
    return h


def groei(p):
    """Toppen, daarna regen: geulen en puinhellingen op een grof net. Geeft hoogte en waterafvoer."""
    nx, ny = p["net"]; dx = p["lengte"] / nx; X, Y = np.meshgrid(np.arange(nx) * dx, np.arange(ny) * p["diepte"] / ny); z = p["zaad"]; g_ = p["golf"]; h = toppen(p, X, Y); h = h + p["hoogte"] * zacht(h / p["hoogte"], 0, .25) * (.07 * fbm(X, Y, g_ * .28, 5, z + 6, None, .55, True) + .03 * fbm(X, Y, g_ * .5, 4, z + 7)) + p["hoogte"] * .01 * fbm(X, Y, g_, 4, z + 4); idx = np.arange(nx * ny).reshape(ny, nx); A = np.ones(nx * ny)
    for stap in range(p["stappen"]):
        g = np.pad(h, 1, mode="constant", constant_values=1e9); I = np.pad(idx, 1, mode="edge"); best = np.zeros((ny, nx)); ontv = idx.copy()
        for j, i in BUREN:
            s = (h - g[1 + j:ny + 1 + j, 1 + i:nx + 1 + i]) / np.hypot(i, j); m = s > best; best = np.where(m, s, best); ontv = np.where(m, I[1 + j:ny + 1 + j, 1 + i:nx + 1 + i], ontv)
        r = ontv.ravel(); los = r != idx.ravel()
        for _ in range(4 if stap else 60): A = 1 + np.bincount(r[los], A[los], nx * ny)
        laagst = np.minimum.reduce([g[1 + j:ny + 1 + j, 1 + i:nx + 1 + i] for j, i in BUREN]); h = np.where(~los.reshape(ny, nx), laagst + 1e-3 * dx, h)      # kommen lopen vol en over de rand
        F = p["snij"] * (np.minimum(A, 3000) ** p["macht"] - 1).reshape(ny, nx); h = (h + F * h.ravel()[r].reshape(ny, nx)) / (1 + F)
        for as_ in (0, 1):       # wanden boven de breukhoek storten in
            d = np.diff(h, axis=as_); q = np.tan(np.radians(p["breuk"])) * (dx if as_ else p["diepte"] / ny); f = np.sign(d) * np.clip(np.abs(d) - q, 0, None) * .2
            if as_: h[:, :-1] += f; h[:, 1:] -= f
            else: h[:-1] += f; h[1:] -= f
    return h * p["hoogte"] / max(np.percentile(h, 99.95), 1.), A.reshape(ny, nx)


def grover(a, n):
    """Lineair verfijnen met factor n."""
    ny, nx = a.shape; y = np.linspace(0, ny - 1, ny * n); x = np.linspace(0, nx - 1, nx * n); j = np.minimum(y.astype(int), ny - 2); i = np.minimum(x.astype(int), nx - 2); v = (y - j)[:, None]; u = (x - i)[None]; v = v * v * (3 - 2 * v) * .5 + v * .5; u = u * u * (3 - 2 * u) * .5 + u * .5
    return a[np.ix_(j, i)] * (1 - u) * (1 - v) + a[np.ix_(j, i + 1)] * u * (1 - v) + a[np.ix_(j + 1, i)] * (1 - u) * v + a[np.ix_(j + 1, i + 1)] * u * v


def kaart(p):
    """Hoogte en maskers op het fijne net, met tussenopslag."""
    f = CACHE / ("gebergte_" + hashlib.md5((str(VERSIE) + json.dumps(p, sort_keys=True)).encode()).hexdigest()[:10] + ".npz")
    if f.exists(): return dict(np.load(f))
    h, A = groei(p); n = p["fijn"]; h = grover(h, n); A = grover(np.log1p(A), n); ny, nx = h.shape; cx = p["lengte"] / nx; cy = p["diepte"] / ny; X, Y = np.meshgrid(np.arange(nx) * cx, np.arange(ny) * cy); g = p["golf"]; z = p["zaad"]
    def helling(a): gy, gx = np.gradient(a, cy, cx); return gx, gy, np.degrees(np.arctan(np.hypot(gx, gy)))
    _, _, s0 = helling(vaag(h, 2)); wand = zacht(s0, 30, 46)
    # rotswanden: gebroken in banken die schuin wegzakken, met verticale spleten erin
    bank = h + .28 * X * p["helt"][0] + 60 * fbm(X, Y, g * .3, 3, z + 11); bd = p["hoogte"] * .055; tr = bank / bd; trap = (np.floor(tr) + zacht(tr % 1, .28, .72) - tr) * bd; h = h + wand * (.22 * trap + p["hoogte"] * .030 * fbm(X, Y, g * .10, 5, z + 12, None, .58, True)) + p["hoogte"] * .0015 * fbm(X, Y, g * .05, 4, z + 13)
    gx, gy, s = helling(vaag(h, 1)); kr = [np.tanh((vaag(h, k) - h) / (cx * k) * 2.2) for k in (2, 7, 22)]; hol = .4 * kr[0] + .35 * kr[1] + .25 * kr[2]          # positief = beschut
    w = np.array(p["wind"]) / np.hypot(*p["wind"]); wx = -(gx * w[0] + gy * w[1]) / np.maximum(np.hypot(gx, gy), 1e-6); luw = np.clip(wx, -1, 1) * zacht(s, 8, 26)       # positief = lijzijde
    boven = np.zeros_like(h)
    for k in (3, 6, 10): boven = np.maximum(boven, np.maximum.reduce([np.roll(wand, (j * k, i * k), (0, 1)) * (np.roll(h, (j * k, i * k), (0, 1)) > h) for j, i in BUREN]))
    puin = boven * zacht(s, 24, 31) * (1 - zacht(s, 37, 43)); hn = h / p["hoogte"]; geul = zacht(A, 3.4, 6.5)
    blijft = 1 - zacht(s, 39, 57); dek = blijft + .42 * hol + .20 * luw + .22 * geul * zacht(s, 20, 35) - .34 * puin + .16 * (zacht(hn, .1, .8) - .5) - .20 * zacht(-kr[1], .25, .8); R = dict(h=h.astype(np.float32), dek=dek.astype(np.float32), puin=puin.astype(np.float32), wand=wand.astype(np.float32), hol=hol.astype(np.float32)); f.parent.mkdir(parents=True, exist_ok=True); np.savez(f, **R); return R


def keten(p, naam, stof=None):
    """Zelfde plaatsing als in bergen.py: x wordt een richting, y de afstand."""
    K = kaart(p["kaart"]); h = K["h"]; ny, nx = h.shape; A, R = np.meshgrid(np.radians(np.linspace(p["van"], p["tot"], nx)), p["afstand"] + np.linspace(0, p["kaart"]["diepte"], ny)); V = np.stack([R * np.cos(A), R * np.sin(A), h + p.get("voet", -40.)], -1).reshape(-1, 3); i = np.arange((ny - 1) * nx, dtype=np.int32).reshape(ny - 1, nx)[:, :-1]; F = np.stack([i, i + 1, i + 1 + nx, i + nx], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(naam); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 4); me.update(calc_edges=True); me.shade_smooth()
    for q in ("dek", "puin", "wand", "hol"): me.attributes.new(q, "FLOAT", "POINT").data.foreach_set("value", K[q].ravel())
    if stof: me.materials.append(stof)
    return bpy.data.objects.new(naam, me)
