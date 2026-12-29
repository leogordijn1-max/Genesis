"""Weer als losse, kleine onderdelen: ademcondens, stuifsneeuw en zwevende ijskristallen. Alles volgt dezelfde windrichting.

Adem en stuifsneeuw worden eenmalig uitgerekend en als klein .vdb-bestand in cache/wereld bewaard. Elk onderdeel krijgt een eigen verzameling en kan los uit.
"""
import hashlib, json
from pathlib import Path
import bpy, numpy as np
from ruis import fbm, zacht
from gebergte import vaag
D = bpy.data; CACHE = Path(__file__).resolve().parents[2] / "cache/wereld"; VERSIE = 1


def wervel(n, zaad, helling=1.9):
    """Divergentievrij, herhalend snelheidsveld (n, n, n, 3): grote en kleine wervels, zoals in echte lucht. Gemiddelde sterkte 1."""
    r = np.random.default_rng(zaad); k = np.stack(np.meshgrid(*(np.fft.fftfreq(n) * n,) * 3, indexing="ij"), -1); q = np.sqrt((k ** 2).sum(-1)); q[0, 0, 0] = 1; a = np.fft.fftn(r.normal(size=(n, n, n, 3)), axes=(0, 1, 2)) * (q ** -helling * (q < n / 3))[..., None]; a -= k * ((a * k).sum(-1) / q ** 2)[..., None]; a[0, 0, 0] = 0; v = np.fft.ifftn(a, axes=(0, 1, 2)).real; return (v / np.sqrt((v ** 2).sum(-1).mean())).astype(np.float32)


def proef(V, P):
    """Veld aflezen op posities in roostereenheden, vloeiend en herhalend."""
    n = len(V); i = np.floor(P).astype(int); f = P - i; uit = 0
    for h in np.ndindex(2, 2, 2): h = np.array(h); uit = uit + V[tuple(((i + h) % n).T)] * np.prod(np.where(h, f, 1 - f), 1)[:, None]
    return uit


def vaag3(a, s):
    if s < .3: return a
    k = np.arange(-int(3 * s) - 1, int(3 * s) + 2); w = np.exp(-k ** 2 / (2 * s * s)); w /= w.sum()
    for as_ in range(3): a = np.apply_along_axis(lambda v: np.convolve(v, w, "same"), as_, a) if a.shape[as_] < 8 else sum(w_ * np.roll(a, int(k_), as_) for k_, w_ in zip(k, w))
    return a


def bewaar(pad, veld):
    import openvdb as vdb
    g = vdb.FloatGrid(); g.copyFromArray(np.where(veld < 1e-3 * veld.max(), 0, veld).astype(np.float32), tolerance=0.); g.name = "density"; vdb.write(str(pad), [g])


def wolkje(naam, pad, plek, cel, stof):
    v = D.volumes.new(naam); v.filepath = str(pad); v.materials.append(stof); v.render.space = "WORLD"; o = D.objects.new(naam, v); o.location = plek; o.scale = cel if np.ndim(cel) else (cel,) * 3; return o


def damp(naam, dichtheid, vooruit, kleur=(.93, .96, 1.)):
    m = D.materials.new(naam); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "density"; k = t.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = dichtheid; t.links.new(a.outputs["Fac"], k.inputs[0]); s = t.nodes.new("ShaderNodeVolumeScatter"); s.inputs["Color"].default_value = (*kleur, 1); s.inputs["Anisotropy"].default_value = vooruit; t.links.new(k.outputs[0], s.inputs["Density"]); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(s.outputs[0], o.inputs["Volume"]); return m


def sleutel(naam, p): return CACHE / f"{naam}_{hashlib.md5((str(VERSIE) + json.dumps(p, sort_keys=True, default=str)).encode()).hexdigest()[:10]}.vdb"


def adem(p, wind):
    """Uitademing uit de neusgaten: een straaltje dat snel vertraagt, door de wind wordt meegenomen, opbreekt in wervels en oplost."""
    q = {**p, "wind_": wind}; pad = sleutel("adem", q); c = p["cel"]; maat = np.array(p["doos"]); w = np.array([*wind, 0]) / np.hypot(*wind); laag = np.array(p["neus"]).mean(0) + np.array(p["hoek"])
    if not pad.exists():
        r = np.random.default_rng(p["zaad"]); n = p["deeltjes"]; oud = p["duur"] * r.random(n); vorm = np.interp(oud, *p["puls"]); m = r.random(n) < vorm; oud = oud[m]; n = len(oud); nz = np.array(p["neus"]); ri = np.array(p["richting"], float); ri /= np.linalg.norm(ri); P = nz[r.integers(0, len(nz), n)] + r.normal(0, .007, (n, 3)); d = ri + r.normal(0, .13, (n, 3)); U = d * p["straal"] * r.uniform(.75, 1.15, n)[:, None]; W1, W2 = wervel(48, p["zaad"] + 1), wervel(48, p["zaad"] + 2, 1.5); stappen = 40; dt = oud / stappen; W = w * p["windsnelheid"]
        for s in range(stappen):
            t = dt * s; lucht = W * zacht(t, .0, .5)[:, None] + [0, 0, p["stijgt"]]; U += (lucht - U) * (1 - np.exp(-dt / p["rem"]))[:, None]; ti = (oud - t)[:, None]; F = P + W * ti; g = np.minimum(1, t / .25)[:, None]; P = P + (U + g * (p["wervel"] * proef(W1, F / .035) + .55 * p["wervel"] * proef(W2, F / .012))) * dt[:, None]      # wervels drijven mee met de lucht
        N = np.round(maat / c).astype(int); veld = np.zeros(N); grens = np.linspace(0, p["duur"], 9)
        for a, b in zip(grens[:-1], grens[1:]):
            k = (oud >= a) & (oud < b); I = np.floor((P[k] - laag) / c).astype(int); goed = ((I >= 2) & (I < N - 2)).all(1); h = np.bincount(np.ravel_multi_index(I[goed].T, N), minlength=N.prod()).reshape(N).astype(float); t = (a + b) / 2; veld += vaag3(h, .7 + 2.0 * t) * np.exp(-t / p["lost_op"])
        rand = np.ones(N)
        for as_ in range(3): x = np.linspace(0, 1, N[as_]); rand *= (zacht(x, 0, .06) * (1 - zacht(x, .90, 1.))).reshape([-1 if j == as_ else 1 for j in range(3)])
        veld *= rand; veld /= np.percentile(veld[veld > veld.max() * .01], 97); bewaar(pad, np.minimum(veld, 2.5)); print("ADEM", pad.name, N, round(pad.stat().st_size / 1e6, 1), "MB")
    return [wolkje("adem", pad, laag, c, damp("ademcondens", p["dicht"], .45))]


def stuif(p, wind, TT):
    """Stuifsneeuw: slierten vlak boven het oppervlak, dichtheid neemt met de hoogte snel af. Dichter in de luwte van richels."""
    x0, y0, bx, by = p["vak"]; cx, cz = p["cel"]; nx, ny = int(bx / cx), int(by / cx); x, y = np.meshgrid(x0 + (np.arange(nx) + .5) * cx, y0 + (np.arange(ny) + .5) * cx, indexing="ij"); h = TT.alles(x.ravel(), y.ravel(), np.full(x.size, cx))["z"].reshape(nx, ny); pad = sleutel("stuif", {**p, "wind_": wind, "h": round(float(h.sum()), 1)}); laag = float(h.min()) - .02
    if not pad.exists():
        w = np.array(wind) / np.hypot(*wind); u = x * w[0] + y * w[1]; v = -x * w[1] + y * w[0]; z = p["zaad"]; vb = v + .22 * fbm(u / 2.2, v / 2.2, 1., 3, z); vlaag = zacht(fbm(u / 2.4, v, 5.5, 2, z + 1), -.05, .55); sliert = zacht(fbm(u / 9., vb, .42, 4, z + 2), -.02, .55) ** 1.4; dun = .10 + .9 * zacht(fbm(u / 3.5, vb, .9, 3, z + 3), -.2, .5); D2 = vlaag * (sliert * dun + .10 * dun); H = p["hoog"] * (.5 + 1.3 * vlaag * zacht(fbm(u / 4, vb, 1.3, 2, z + 4), -.2, .6)); nz = int((h.max() - laag + 5 * p["hoog"]) / cz) + 1; Z = laag + (np.arange(nz) + .5) * cz; veld = np.zeros((nx, ny, nz), np.float32)
        for k in range(nz): dh = Z[k] - h; veld[..., k] = np.where(dh > -cz, D2 * np.exp(-np.maximum(dh, 0) / H) * (1 - zacht(dh, 3.2 * p["hoog"], 5 * p["hoog"])), 0)
        a = np.minimum(np.minimum(np.arange(nx), np.arange(nx)[::-1])[:, None] / (nx * .08), np.minimum(np.arange(ny), np.arange(ny)[::-1])[None] / (ny * .08)); veld *= zacht(a, 0, 1)[..., None]; bewaar(pad, veld); print("STUIF", pad.name, veld.shape, round(pad.stat().st_size / 1e6, 1), "MB")
    return [wolkje("stuifsneeuw", pad, (x0, y0, laag), (cx, cx, cz), damp("stuifsneeuw", p["dicht"], .55))]


def punten(naam, P, R, stof):
    c = D.pointclouds.new(naam); c.resize(len(P)); (c.attributes.get("position") or c.attributes.new("position", "FLOAT_VECTOR", "POINT")).data.foreach_set("vector", P.astype(np.float32).ravel()); (c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", R.astype(np.float32)); c.materials.append(stof); return D.objects.new(naam, c)


def glans(naam, helder):
    """Ijskorrel: laat licht door en vangt soms de zon. 'helder' is de kans op een glinstering."""
    m = D.materials.new(naam); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; t.nodes.clear(); a = N("ShaderNodeBsdfTranslucent"); a.inputs[0].default_value = (.9, .94, 1, 1); b = N("ShaderNodeBsdfDiffuse"); b.inputs[0].default_value = (.88, .92, 1, 1); g = N("ShaderNodeBsdfGlossy"); g.inputs[0].default_value = (1, 1, 1, 1); g.inputs["Roughness"].default_value = .45; i = N("ShaderNodePointInfo"); r = N("ShaderNodeMath"); r.operation = "LESS_THAN"; r.inputs[1].default_value = helder; L(i.outputs["Random"], r.inputs[0]); x = N("ShaderNodeMixShader"); x.inputs[0].default_value = .6; L(b.outputs[0], x.inputs[1]); L(a.outputs[0], x.inputs[2]); y = N("ShaderNodeMixShader"); L(r.outputs[0], y.inputs[0]); L(x.outputs[0], y.inputs[1]); L(g.outputs[0], y.inputs[2]); o = N("ShaderNodeOutputMaterial"); L(y.outputs[0], o.inputs[0]); return m


def kristallen(p, cam, doel, fov, TT, wind):
    """Zwevende ijskristallen in de lucht en springende korrels vlak boven de sneeuw. Heel klein, dus alleen zichtbaar als ze licht vangen."""
    r = np.random.default_rng(p["zaad"]); k = np.array(doel) - np.array(cam); az = np.arctan2(k[1], k[0]); stof = glans("ijskristal", p["glinster"])
    def plek(n, a, b, macht): d = (a ** macht + (b ** macht - a ** macht) * r.random(n)) ** (1 / macht); h = az + r.uniform(-fov / 2 - .05, fov / 2 + .05, n); return cam[0] + d * np.cos(h), cam[1] + d * np.sin(h)
    x, y = plek(p["lucht"], 4.5, p["ver"], 2.); g = TT.alles(x, y, np.full(len(x), .05))["z"]; z = g + r.exponential(p["hoogte"], len(x)); A = punten("ijskristallen", np.stack([x, y, z], 1), np.exp(r.normal(np.log(p["maat"]), .35, len(x))) / 2, stof)
    x, y = plek(p["spring"], 3., p["ver"], 2.); w = np.array(wind) / np.hypot(*wind); u = x * w[0] + y * w[1]; v = -x * w[1] + y * w[0]; m = r.random(len(x)) < zacht(fbm(u / 6., v, .5, 3, p["zaad"] + 2), 0., .5); x, y = x[m], y[m]; g = TT.alles(x, y, np.full(len(x), .03))["z"]; z = g + r.exponential(.028, len(x)) + .002; return [A, punten("springsneeuw", np.stack([x, y, z], 1), np.exp(r.normal(np.log(p["maat"] * .8), .3, len(x))) / 2, stof)]
