"""Terrein als functie van x en y, met bodem en sneeuw apart. Het net volgt de camera: fijn waar het beeld fijn is.

De sneeuw is een eigen, gladder oppervlak dat over de bodem ligt. Waar de bodem erdoorheen steekt, ligt vanzelf grond bloot.
"""
import bpy, numpy as np
from ruis import zacht, perlin, fbm
import afdruk


class Terrein:
    def __init__(s, p, voeten=(), rotsen=()): s.p = p; s.voeten = list(voeten); s.rotsen = list(rotsen); w = np.array(p["wind"], float); s.w = w / np.hypot(*w)

    def rivier(s, x, y):
        """Afstand tot de rivieras en halve breedte, met een grillige oever."""
        r = s.p.get("rivier")
        if not r: return np.full(np.shape(x), 1e6), np.ones(np.shape(x))      # geen rivier: overal ver van de oever
        as_ = r["y"] + r["bocht"] * np.sin(x / r["golf"] + r.get("fase", 0)) + .3 * r["bocht"] * np.sin(x / r["golf"] * 2.3 + 1); return np.abs(y - as_), r["breed"] / 2 * (1 + .25 * perlin(x / 31, y * 0, 41)) + 1.4 * fbm(x, y, 9., 4, 42)

    def groot(s, x, y, cel=None):
        p = s.p; r = p.get("rivier"); a, b = s.rivier(x, y); v = p.get("vlakte", (0, 0, 5, 70)); vlak = zacht(np.hypot(x - v[0], y - v[1]), v[2], v[3]); dal = 1 - zacht(a, b, b + 130)       # rond het dier en in het dal zijn heuvels zwakker
        z = p["heuvel"] * fbm(x, y, p["heuvelgolf"], 4, p["zaad"], cel) * vlak * (1 - .92 * dal) + p["glooi"] * fbm(x, y, 46., 3, p["zaad"] + 9, cel) * vlak * (1 - .6 * dal); ver = np.hypot(x, y); z += p["voetheuvel"] * zacht(ver, 1200, 6000) * (.6 + .6 * fbm(x, y, 1500., 4, p["zaad"] + 5, cel))
        if not r: return z
        afloop = zacht(y, r["begin"], r["y"] - b * .4) * r["diep"]; ver_oever = zacht(y - r["y"], 30, 200) * r["diep"]; return z - afloop + ver_oever

    def onder(s, x, y, wat):
        """Vlakke, stevige plek onder het dier, 1 in het midden. Komt uit het wezenprofiel (STAND["kern"]); zonder kern verandert er niets."""
        k = s.p.get("kern"); return 0. if not k else 1 - zacht(np.hypot((x - k["x"]) / k["rek"], y - k.get("y", 0)), *k[wat])

    def ijs(s): return -1e6 if not s.p.get("rivier") else -s.p["rivier"]["diep"] - s.p["rivier"]["insnijding"]

    def bodem(s, x, y, cel=None):
        p = s.p; a, b = s.rivier(x, y); z = s.groot(x, y, cel); n = p["bult"] * fbm(x, y, 2.6, 4, p["zaad"] + 20, cel) + p["polvorm"] * np.clip(fbm(x, y, .55, 3, p["zaad"] + 21, cel), -.2, 1) + .012 * fbm(x, y, .12, 3, p["zaad"] + 22, cel); geul = p["geul"] * np.clip(fbm(x + 3 * perlin(x / 7, y / 7, 3), y, 17., 3, p["zaad"] + 23, cel, richel=True) - .35, 0, 1); z = z + n - geul * zacht(np.hypot(x, y), 6, 14)
        w = 1 - zacht(a, b - 1.2, b + 1.6 + .8 * perlin(x / 3, y / 3, 44)); z = z + w * np.minimum(s.ijs() - .9 - z, 0); kern = s.onder(x, y, "bodem"); return z * (1 - kern) + kern * np.minimum(z * .4 - .035, -.012)

    def sneeuwtop(s, x, y, cel=None):
        """Hoogte van het sneeuwoppervlak voordat iemand erop liep."""
        p = s.p; rv = p.get("rivier") or dict(ophoping=0., kaal=0.); a, b = s.rivier(x, y); u = x * s.w[0] + y * s.w[1]; v = -x * s.w[1] + y * s.w[0]; z = s.groot(x, y, cel); D = p["sneeuw"] + p["duin"] * fbm(u / 2.8, v, 3.4, 3, p["zaad"] + 30, cel) + p["plek"] * fbm(u / 1.6, v, 14., 3, p["zaad"] + 31, cel)
        vu = u + .5 * fbm(x, y, 2.2, 2, 33); t = fbm(vu / 4.2, v + .15 * perlin(u / 1.3, v / 1.3, 34), .62, 3, p["zaad"] + 35, cel); t2 = fbm((vu + .10) / 4.2, v + .15 * perlin((u + .1) / 1.3, v / 1.3, 34), .62, 3, p["zaad"] + 35, cel); waar = zacht(fbm(u / 1.5, v, 6.5, 2, p["zaad"] + 36), -.18, .28)
        S = p["sastrugi"] * waar * (zacht(t, -.02, .13) + .55 * np.clip((t - t2) * 5, -.5, 1)); fase = u / p["ribbel"] + 1.5 * perlin(x / .9, y / .9, 37) + .55 * perlin(x / .31, y / .31, 39) + 2.2 * perlin(x / 3.1, y / 3.1, 40); rib = .5 + .5 * np.sin(6.283 * fase + .7 * np.sin(6.283 * fase)); past = 1 if cel is None else 1 - zacht(cel / p["ribbel"], .15, .35); S += p["ribbelhoog"] * rib * past * (1 - .8 * waar) * zacht(fbm(x, y, 3.2, 3, p["zaad"] + 38), .0, .38)
        oever = np.exp(-((a - b - .6) / 1.7) ** 2) * rv["ophoping"] * (.7 + .6 * perlin(x / 6, y / 6, 45)); w = 1 - zacht(a, b - 1.2, b + 1.6 + .8 * perlin(x / 3, y / 3, 44)); D = D * (1 - .55 * w) + oever
        z = z + w * np.minimum(s.ijs() - z, 0) + D + S - w * rv["kaal"]; kern = s.onder(x, y, "sneeuw"); z = z * (1 - kern) + kern * (p["voetdiepte"] + .35 * (z - s.groot(x, y, cel) - p["sneeuw"]))
        for X, Y, r, h in p.get("vrij", ()): w = np.exp(-((x - X) ** 2 + (y - Y) ** 2) / r ** 2); z = z - w * np.maximum(z - h, 0)      # plek waar de sneeuw laag blijft
        for r in s.rotsen:         # opgewaaid tegen steen: hoog aan de loefzijde, lange staart aan de lijzijde, een kuil ernaast
            dx, dy = x - r["x"], y - r["y"]; g = r["straal"]; m = np.hypot(dx, dy) < 9 * g
            if m.any(): du, dv = (dx[m] * s.w[0] + dy[m] * s.w[1]) / g, (-dx[m] * s.w[1] + dy[m] * s.w[0]) / g; z[m] += g * (.20 * np.exp(-((du - 1.6) / 1.5) ** 2 - (dv / .8) ** 2) + .13 * np.exp(-((du + 1.25) / .45) ** 2 - (dv / 1.1) ** 2) - .06 * np.exp(-(du / .9) ** 2 - ((np.abs(dv) - 1.15) / .28) ** 2))
        return z

    def kaal(s, x, y, cel=None):
        """Plekken waar de wind de grond heeft vrijgeblazen, 0 tot 1. Leeg profiel: nergens. Geeft het kale deel en de bredere bult eronder: wind blaast juist verhogingen vrij."""
        w = np.zeros(np.shape(x))
        for X, Y, r in s.p.get("kaal", ()): d = np.hypot(x - X, y - Y) / r; m = d < 2.2; w[m] = np.maximum(w[m], np.clip(1.15 - d[m] + .75 * fbm(x[m], y[m], .75 * r, 4, 61) + .30 * fbm(x[m], y[m], .16, 3, 62), 0, 1))
        return zacht(w, .25, .62), zacht(w, .0, .50)

    def korst(s, x, y, waar):
        """Gebroken korst: platen van ongeveer een hand groot die elk iets kantelen, met een spleet ertussen."""
        c = s.p["korst"]["plaat"]; gx, gy = np.floor(x / c), np.floor(y / c); f1 = np.full(len(x), 9.); f2 = f1.copy(); kx, ky = f1.copy(), f1.copy(); los = lambda i, j, q: np.modf(np.abs(np.sin(i * 127.1 + j * 311.7 + q * 74.7) * 43758.5453))[0]
        for i in (-1, 0, 1):
            for j in (-1, 0, 1): a, b = gx + i, gy + j; px, py = (a + .15 + .7 * los(a, b, 1)) * c, (b + .15 + .7 * los(a, b, 2)) * c; d = np.hypot(x - px, y - py); m = d < f1; f2 = np.where(m, f1, np.minimum(f2, d)); f1 = np.where(m, d, f1); kx, ky = np.where(m, a, kx), np.where(m, b, ky)
        px, py = (kx + .15 + .7 * los(kx, ky, 1)) * c, (ky + .15 + .7 * los(kx, ky, 2)) * c; weg = los(kx, ky, 5) < .22; k = s.p["korst"]["kantel"]; return waar * (((los(kx, ky, 3) - .5) * (x - px) + (los(kx, ky, 4) - .5) * (y - py)) * 2 * k + (los(kx, ky, 6) - .35) * .010 - np.exp(-((f2 - f1) / .007) ** 2) * .010 - weg * .013)

    def alles(s, x, y, cel=None):
        """Eindhoogte en maskers per punt."""
        g = s.bodem(x, y, cel); t = s.sneeuwtop(x, y, cel); z = np.maximum(t, g); ver = np.zeros(z.shape, np.float32); rand = ver.copy()
        if s.p.get("kaal"):
            k, breed = s.kaal(x, y); g = g + .85 * breed * np.maximum(t - g, 0); z = np.maximum(t - k * np.maximum(t - g + .015, 0), g)
            if s.p.get("korst"):
                w = 4 * k * (1 - k); w = np.maximum(w, .9 * np.max([np.exp(-((np.hypot(x - v["midden"][0], y - v["midden"][1]) - v["straal"].max() - .10) / .13) ** 2) for v in s.voeten], 0) if s.voeten else 0); w = w * zacht(fbm(x, y, .8, 2, 63), -.25, .25); w = w if cel is None else w * (1 - zacht(cel, .02, .05)); m = w > .02
                if m.any(): z[m] = np.maximum(z[m] + s.korst(x[m], y[m], w[m]), g[m])
        for v in s.voeten: z, a, b = afdruk.druk(x, y, z, g, v, cel); ver = np.maximum(ver * (1 - .5 * b), a); rand = np.maximum(rand * (1 - a), b)
        z = np.maximum(z, g); a, b = s.rivier(x, y); return dict(z=z, sneeuw=np.maximum(z - g, 0).astype(np.float32), verdicht=ver, rand=rand, rivier=(a - b).astype(np.float32), bodem=g)


def ringen(r0, r1, focus, fijn, groei):
    """Afstanden tot de camera: vast en fijn in het bereik rond het onderwerp, daarbuiten steeds grover."""
    R = [r0]
    while R[-1] < r1: r = R[-1]; stap = max(r * groei, fijn * .8); d = max(focus[0] - r, r - focus[1], 0); R.append(r + min(stap, fijn + d * groei * 1.2))
    return np.array(R)


def net(T, cam, kijk, fov, focus, naam="terrein", fijn=.012, hoekpunten=1500, groei=.012, ver=14000., marge=.12):
    """Poolnet rond de camera. Het deel binnen beeld krijgt de meeste hoeken; de rest is grof maar sluit aan, voor schaduw en terugkaatsing."""
    k = np.arctan2(kijk[1], kijk[0]); h = fov / 2 + marge; binnen = np.linspace(-h, h, hoekpunten); rest = np.linspace(h, 2 * np.pi - h, max(60, hoekpunten // 9) + 1)[1:-1]; H = np.concatenate([binnen, rest]) + k; R = ringen(.35, ver, focus, fijn, groei); n, m = len(R), len(H); dh = np.abs(np.roll(H, -1) - H); dh = np.minimum(dh, 2 * np.pi - dh); dr = np.gradient(R)
    a, r = np.meshgrid(H, R); x = (cam[0] + r * np.cos(a)).ravel(); y = (cam[1] + r * np.sin(a)).ravel(); cel = np.maximum(r * dh[None], dr[:, None] * .7).ravel().astype(np.float32); W = T.alles(x, y, cel); V = np.stack([x, y, W["z"]], 1)
    i = np.arange((n - 1) * m).reshape(n - 1, m); j = np.roll(i, -1, 1); F = np.stack([i, i + m, j + m, j], -1).reshape(-1, 4); c = len(V); F3 = np.stack([np.full(m, c), np.arange(m), np.roll(np.arange(m), -1)], 1); V = np.vstack([V, [cam[0], cam[1], W["z"][:m].mean()]])
    me = bpy.data.meshes.new(naam); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); lus = np.concatenate([F.ravel(), F3.ravel()]).astype(np.int32); me.loops.add(len(lus)); me.loops.foreach_set("vertex_index", lus); me.polygons.add(len(F) + m); me.polygons.foreach_set("loop_start", np.concatenate([np.arange(len(F)) * 4, len(F) * 4 + np.arange(m) * 3]).astype(np.int32)); me.update(calc_edges=True); me.shade_smooth()
    for q in ("sneeuw", "verdicht", "rand", "rivier"): me.attributes.new(q, "FLOAT", "POINT").data.foreach_set("value", np.append(W[q], 0).astype(np.float32))
    o = bpy.data.objects.new(naam, me); return o, W, x, y, cel
