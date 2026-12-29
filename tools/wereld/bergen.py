"""Bergketens: hoogtekaart met richels, daarna waterdruppels die geulen uitslijten. Alles in numpy, met tussenopslag in cache/wereld."""
import hashlib, json
from pathlib import Path
import bpy, numpy as np
from ruis import zacht, fbm, perlin
CACHE = Path(__file__).resolve().parents[2] / "cache/wereld"
VERSIE = 2          # ophogen als de berekening verandert, anders komt de oude kaart uit de tussenopslag


def slijt(h, cel, druppels, stappen=70, zaad=1, kracht=.35):
    """Duizenden druppels tegelijk: volgen de helling, nemen materiaal mee waar het steil is en laten het vallen waar het vlak wordt."""
    r = np.random.default_rng(zaad); ny, nx = h.shape; h = h.copy(); per = 40000
    for ronde in range(max(1, druppels // per)):
        x = r.uniform(1, nx - 3, per); y = r.uniform(1, ny - 3, per); vx = np.zeros(per); vy = np.zeros(per); last = np.zeros(per); water = np.ones(per); snel = np.ones(per)
        for _ in range(stappen):
            i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; a, b, c, d = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]; gx = (b - a) * (1 - v) + (d - c) * v; gy = (c - a) * (1 - u) + (d - b) * u; z = a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v
            vx = vx * .25 - gx * .75; vy = vy * .25 - gy * .75; s = np.maximum(np.hypot(vx, vy), 1e-6); vx /= s; vy /= s; X = np.clip(x + vx, 1, nx - 3); Y = np.clip(y + vy, 1, ny - 3); I, J = X.astype(int), Y.astype(int); U, W = X - I, Y - J; zn = h[J, I] * (1 - U) * (1 - W) + h[J, I + 1] * U * (1 - W) + h[J + 1, I] * (1 - U) * W + h[J + 1, I + 1] * U * W; val = z - zn
            cap = np.maximum(val, .01 * cel) * snel * water * 2.2; op = np.where(val < 0, np.minimum(last, -val), np.where(last > cap, (last - cap) * .25, -np.minimum((cap - last) * kracht, np.maximum(val, 0) * .6))); last -= op
            som = np.zeros(ny * nx); [som.__iadd__(np.bincount(jj * nx + ii, op * g, ny * nx)) for jj, ii, g in ((j, i, (1 - u) * (1 - v)), (j, i + 1, u * (1 - v)), (j + 1, i, (1 - u) * v), (j + 1, i + 1, u * v))]; h += np.clip(som.reshape(ny, nx) * .5, -.03 * cel, .02 * cel)      # veel druppels op een plek mogen samen niet doorschieten
            snel = np.sqrt(np.clip(snel * snel + val / cel, .05, 9)); water *= .975; x, y = X, Y
    return h


def puin(h, cel, hoek=38., keer=20):
    """Losse hellingen steiler dan de rusthoek zakken een beetje uit; vaste rots blijft deels steil."""
    m = np.tan(np.radians(hoek)) * cel
    for _ in range(keer):
        for as_ in (0, 1):
            d = np.diff(h, axis=as_); f = np.sign(d) * np.clip(np.abs(d) - m, 0, None) * .18
            if as_: h[:, :-1] += f; h[:, 1:] -= f
            else: h[:-1] += f; h[1:] -= f
    return h


def kaart(p):
    sleutel = hashlib.md5(json.dumps(p, sort_keys=True).encode()).hexdigest()[:10]; f = CACHE / f"berg_{sleutel}.npy"
    if f.exists(): print("KAART", f.name, "uit fase 6A; bij een schone berekening kan de verre keten afwijken"); return np.load(f)
    f = CACHE / f"berg_v{VERSIE}_{sleutel}.npy"
    if f.exists(): return np.load(f)
    nx, ny = p["net"]; L, B = p["lengte"], p["diepte"]; X, Y = np.meshgrid(np.linspace(0, L, nx), np.linspace(0, B, ny)); g = p["golf"]; wx = X + .35 * g * fbm(X, Y, g * .9, 3, p["zaad"] + 1); wy = Y + .35 * g * fbm(X, Y, g * .9, 3, p["zaad"] + 2)
    vorm = zacht(Y / B, 0, .55) * (1 - zacht(Y / B, .75, 1.)); top = np.clip(.55 + .95 * fbm(X, Y * .4, g * 2.6, 3, p["zaad"] + 3), .12, 1.15); h = p["hoogte"] * vorm * top * (.30 + .70 * np.clip(.5 + .75 * fbm(wx, wy, g, 7, p["zaad"], None, .48, True), 0, 1.4)); cel = L / nx
    h = puin(slijt(h, cel, p["druppels"], zaad=p["zaad"]), cel, 50, 8); hy, hx = np.gradient(h, B / ny, cel); steil = zacht(np.hypot(hx, hy), .15, .8); h = h + p["hoogte"] * .075 * steil * (fbm(wx, wy, g * .22, 6, p["zaad"] + 50, None, .6, True) - .2); f.parent.mkdir(parents=True, exist_ok=True); np.save(f, h.astype(np.float32)); return h


def keten(p, naam, stof=None):
    """Buigt de kaart om de kijker heen: x wordt een richting, y de afstand."""
    h = kaart(p["kaart"]); ny, nx = h.shape; a = np.radians(np.linspace(p["van"], p["tot"], nx)); r = p["afstand"] + np.linspace(0, p["kaart"]["diepte"], ny); A, R = np.meshgrid(a, r); V = np.stack([R * np.cos(A), R * np.sin(A), h + p.get("voet", -40.)], -1).reshape(-1, 3); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1]; F = np.stack([i, i + 1, i + 1 + nx, i + nx], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(naam); me.from_pydata(V.tolist(), [], F.tolist()); me.shade_smooth(); d = 5; g = np.pad(h, d, mode="edge"); c = np.cumsum(np.cumsum(np.pad(g, ((1, 0), (1, 0))), 0), 1); k = 2 * d + 1; gem = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / k ** 2; hol = np.tanh((gem - h)[:ny, :nx] / (p["kaart"]["lengte"] / nx) * .6)
    me.attributes.new("hol", "FLOAT", "POINT").data.foreach_set("value", hol.astype(np.float32).ravel()); me.attributes.new("hoogte", "FLOAT", "POINT").data.foreach_set("value", (h / p["kaart"]["hoogte"]).astype(np.float32).ravel()); o = bpy.data.objects.new(naam, me)
    if stof: me.materials.append(stof)
    return o
