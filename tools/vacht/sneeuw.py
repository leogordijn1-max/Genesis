"""Verwering van een gebakken vacht: sneeuw op de haren, aangevroren korrels en vochtige haren bij de voeten. Werkt op elke gebakken vacht van bak.py.

blender -b --factory-startup --python-exit-code 1 -P tools/vacht/sneeuw.py -- BAK.blend UIT.blend [--zaad 7] [--sneeuw 1] [--korrels 90000] [--wind .93,-.36] [--warm x,y,z,straal;...] [--wezen mammoet|auto]

De haren zelf veranderen niet: aantal, vorm en dikte blijven gelijk. Per haar komen er drie getallen bij: hoeveel sneeuw, waar langs de haar, en hoe nat.
Hoogten en kaartmaat komen uit VERWERING van het wezenprofiel (tools/genesis/profielen/creatures). auto leidt ze af van de afmetingen van het dier.
Maskers: naar boven gericht, wind, beschutting tussen lokken, hoogte boven de grond, contact met de sneeuw en plaatselijke variatie.
"""
import argparse, sys, time
from pathlib import Path
import bpy, numpy as np
T = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(T / "wereld"), str(T / "dier"), str(T)]
import genesis
from ruis import perlin, zacht
from gebergte import vaag
D = bpy.data


def ruis3(P, golf, zaad): a = P / golf; return (perlin(a[:, 0] + .37 * a[:, 2], a[:, 1] - .21 * a[:, 2], zaad) + perlin(a[:, 1] + 5 + .3 * a[:, 0], a[:, 2], zaad + 1) + perlin(a[:, 2] - 7, a[:, 0] + .4 * a[:, 1], zaad + 2)) / 2


def verwering(naam, laag=None, hoog=None):
    """Maten in meters: cel en vakken van de kaarten, beginhoek, en de hoogten voor sneeuw onderaan, contact, kop en natte haren."""
    if naam != "auto": return genesis.creature(naam).VERWERING
    h = float(hoog[2]); r = 1.05 * float(np.hypot(*np.maximum(np.abs(laag[:2]), np.abs(hoog[:2])))); z0 = float(laag[2]) - .05 * h; f = h / 3.35; return dict(cel=max(2 * r, 1.05 * h - z0) / 460, vakken=460, hoek=(-r, -r, z0), laag=(.12 * f, .55 * f), contact=(.10 * f, .24 * f), kop=(.63 * h, .87 * h), nat=(.06 * f, .42 * f))


class Kaarten:
    """Buitenkant van de vacht vanuit vier richtingen: van boven, van links, van rechts en tegen de wind in. Elke kaart bewaart het verste punt per vakje."""
    def __init__(s, lagen, wind, V):
        s.V = V; CEL = V["cel"]; w = np.array(wind) / np.hypot(*wind); s.as_ = {"boven": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "links": ((1, 0, 0), (0, 0, 1), (0, -1, 0)), "rechts": ((1, 0, 0), (0, 0, 1), (0, 1, 0)), "wind": ((-w[1], w[0], 0), (0, 0, 1), (-w[0], -w[1], 0))}; s.n = V["vakken"]; s.k = {q: np.full(s.n * s.n, -9., np.float32) for q in s.as_}
        for P in lagen:
            for q in s.as_: i, d = s.vak(P, q); np.maximum.at(s.k[q], i, d)
        s.glad = {}; s.hel = {}
        for q, k in s.k.items():
            k = k.reshape(s.n, s.n); vol = (k > -8).astype(float); g = vaag(np.where(vol > 0, k, 0), 3) / np.maximum(vaag(vol, 3), 1e-3); g = np.where(vol > 0, g, k); hh = vaag(np.where(vol > 0, k, 0), 1) / np.maximum(vaag(vol, 1), 1e-3); s.glad[q] = g.ravel(); s.hel[q] = np.stack(np.gradient(hh, CEL), -1).reshape(-1, 2)      # helling langs (rij, kolom)

    def vak(s, P, q): u, v, d = (P @ np.array(a, np.float32) for a in s.as_[q]); return (np.clip(((v - s.V["hoek"][1 if q == "boven" else 2]) / s.V["cel"]).astype(int), 0, s.n - 1) * s.n + np.clip(((u - s.V["hoek"][0]) / s.V["cel"]).astype(int), 0, s.n - 1)), d.astype(np.float32)


def maskers(P, K, zaad):
    """Per punt: dict met losse maskers van 0 tot 1."""
    i, d = K.vak(P, "boven"); diep = K.k["boven"][i] - d; steil = np.hypot(*K.hel["boven"][i].T); op = (1 - zacht(diep, .006, .040)) * (1 - zacht(steil, .75, 1.7)); kuil = np.clip(K.glad["boven"][i] - K.k["boven"][i], 0, .05) / .03; beschut = np.clip(kuil, 0, 1) * (1 - zacht(diep, .01, .05)) * (1 - zacht(steil, 1.2, 2.4)); rand = np.zeros(len(P), np.float32)
    for q in ("links", "rechts"):       # lokken die naar buiten steken vormen een richel: daar wijkt de buitenkant naar boven toe terug
        i, d = K.vak(P, q); rand = np.maximum(rand, (1 - zacht(K.k[q][i] - d, .008, .035)) * zacht(-K.hel[q][i][:, 0], .45, 1.5))
    i, d = K.vak(P, "wind"); wind = 1 - zacht(K.k["wind"][i] - d, .010, .045); z = P[:, 2]; laag = 1 - zacht(z, *K.V["laag"]); contact = 1 - zacht(z, *K.V["contact"]); groot = ruis3(P, .34, zaad); klein = ruis3(P, .045, zaad + 9); return dict(op=op, beschut=beschut, rand=rand, wind=wind, laag=laag, contact=contact, vlek=zacht(groot + .55 * klein, -.25, .55), pluk=zacht(klein + .35 * ruis3(P, .016, zaad + 20), .02, .55))


def samen(m, z, V):
    """Weging van de maskers tot een sneeuwhoeveelheid. Pas deze getallen aan voor een ander dier of weer."""
    kop = zacht(z, *V["kop"]); s = m["op"] * (.35 + .65 * m["vlek"]) * .95 + m["beschut"] * .55 * m["vlek"] + m["rand"] * m["pluk"] * .50 * (.35 + .65 * m["vlek"]) + m["wind"] * m["pluk"] * m["vlek"] * (.32 + .10 * kop); s += (m["laag"] * .42 + m["contact"] * .55) * m["pluk"] * (.3 + .7 * m["vlek"]); return np.clip(s * (.45 + .55 * m["pluk"]), 0, 1)


def stof(m, sterk):
    """Bestaand haarmateriaal uitbreiden: natte haren nemen meer licht op en glanzen strakker, sneeuw ligt als dof wit op een stuk van de haar."""
    t = m.node_tree; N = t.nodes.new; L = t.links.new
    def r(op, a, b, klem=False):
        n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = klem
        for i, x in enumerate((a, b)): L(x, n.inputs[i]) if isinstance(x, bpy.types.NodeSocket) else setattr(n.inputs[i], "default_value", x)
        return n.outputs[0]
    def attr(q): n = N("ShaderNodeAttribute"); n.attribute_name = q; return n.outputs["Fac"]
    def bereik(x, a, b, c, d):
        q = N("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; L(x, q.inputs[0]); [setattr(q.inputs[i + 1], "default_value", v) for i, v in enumerate((a, b, c, d))]; return q.outputs[0]
    h = next(n for n in t.nodes if n.type == "BSDF_HAIR_PRINCIPLED"); nat = attr("vacht_nat"); ab = h.inputs["Absorption Coefficient"].links[0].from_socket; sc = N("ShaderNodeVectorMath"); sc.operation = "SCALE"; L(ab, sc.inputs[0]); L(r("ADD", 1., r("MULTIPLY", nat, .9)), sc.inputs[3]); L(sc.outputs[0], h.inputs["Absorption Coefficient"]); ru = h.inputs["Roughness"].default_value; L(r("SUBTRACT", ru, r("MULTIPLY", nat, ru * .5)), h.inputs["Roughness"])
    k = N("ShaderNodeHairInfo").outputs["Intercept"]; band = bereik(r("ABSOLUTE", r("SUBTRACT", k, attr("vacht_sneeuwplek")), 0.), .16, .42, 1., 0.); geo = N("ShaderNodeNewGeometry"); ns = N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 170.; ns.inputs["Detail"].default_value = 3.; L(geo.outputs["Position"], ns.inputs["Vector"]); f = r("MULTIPLY", bereik(r("ADD", r("MULTIPLY", attr("vacht_sneeuw"), band), r("MULTIPLY", r("SUBTRACT", ns.outputs[0], .5), .55)), .16, .62, 0., 1.), sterk, True); f = r("MULTIPLY", f, bereik(attr("vacht_sneeuw"), .01, .08, 0., 1.))
    o = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL" and n.target == "CYCLES"); oud = o.inputs[0].links[0].from_socket; d = N("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (.80, .835, .885, 1); tr = N("ShaderNodeBsdfTranslucent"); tr.inputs[0].default_value = (.80, .84, .90, 1); w = N("ShaderNodeMixShader"); w.inputs[0].default_value = .30; L(d.outputs[0], w.inputs[1]); L(tr.outputs[0], w.inputs[2]); x = N("ShaderNodeMixShader"); L(f, x.inputs[0]); L(oud, x.inputs[1]); L(w.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])


def korrelstof():
    m = D.materials.new("vachtsneeuw"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.84, .87, .915, 1); b.inputs["Roughness"].default_value = .62; b.inputs["Specular IOR Level"].default_value = .4; b.inputs["Transmission Weight"].default_value = .18; b.inputs["IOR"].default_value = 1.2; return m


def main():
    p = argparse.ArgumentParser(); p.add_argument("bak"); p.add_argument("uit"); p.add_argument("--zaad", type=int, default=7); p.add_argument("--sneeuw", type=float, default=1.); p.add_argument("--korrels", type=int, default=90000); p.add_argument("--wind", default=".93,-.36"); p.add_argument("--wezen", default="mammoet"); p.add_argument("--warm", default="", help="x,y,z,straal;... plekken waar sneeuw smelt, zoals het oog"); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve(); t0 = time.time(); r = np.random.default_rng(a.zaad); warm = [np.array([float(x) for x in q.split(",")], np.float32) for q in a.warm.split(";") if q]
    if uit.exists() and "winter" not in uit.stem: raise SystemExit(f"{uit.name} bestaat al")
    with D.libraries.load(str(Path(a.bak).resolve()), link=False) as (q, b): b.collections = [q.collections[0]]
    c = b.collections[0]; bpy.context.scene.collection.children.link(c); L = [o for o in c.objects if o.type == "CURVES"]
    def punten(o): n = len(o.data.points); P = np.empty(n * 3, np.float32); o.data.attributes["position"].data.foreach_get("vector", P); return P.reshape(-1, 3)
    if a.wezen == "auto": g = [(q.min(0), q.max(0)) for q in map(punten, L)]; V = verwering("auto", np.min([q[0] for q in g], 0), np.max([q[1] for q in g], 0))
    else: V = verwering(a.wezen)
    K = Kaarten((punten(o)[r.integers(0, 3)::3] for o in L), [float(x) for x in a.wind.split(",")], V); print("KAARTEN", f"{time.time() - t0:.0f}s", flush=True); kand = []; stat = {}
    for o in L:
        P = punten(o); n = len(o.data.curves); k = len(P) // n; S = np.zeros((n, k), np.float32); som = {}
        for i in range(0, n, 200000):
            Q = P[i * k:(i + 200000) * k]; m = maskers(Q, K, a.zaad); s_ = samen(m, Q[:, 2], V)
            for w in warm: s_ *= zacht(np.linalg.norm(Q - w[:3], axis=1), w[3] * .7, w[3] * 1.4)
            S[i:i + 200000] = s_.reshape(-1, k)
            for q, w in m.items(): som[q] = som.get(q, 0) + float(w.sum())
        S[:, 0] = 0; w = np.linspace(0, 1, k, dtype=np.float32); v = S.max(1); plek = (S ** 2 @ w) / np.maximum((S ** 2).sum(1), 1e-6); z = P.reshape(n, k, 3)[:, k // 2, 2]; mid = P.reshape(n, k, 3)[:, k // 2]; nat = (1 - zacht(z, *V["nat"])) * zacht(ruis3(mid, .12, a.zaad + 40), -.45, .35) * .95
        for naam, w_ in (("vacht_sneeuw", np.clip(v * a.sneeuw, 0, 1)), ("vacht_sneeuwplek", plek), ("vacht_nat", nat)): o.data.attributes.new(naam, "FLOAT", "CURVE").data.foreach_set("value", w_.astype(np.float32))
        stat[o.name] = dict(haren=n, met_sneeuw=round(float((v * a.sneeuw > .25).mean()), 3), nat=round(float((nat > .4).mean()), 3), **{q: round(x / len(P), 3) for q, x in som.items()}); print("LAAG", o.name, stat[o.name], f"{time.time() - t0:.0f}s", flush=True); stof(o.data.materials[0], min(a.sneeuw, 1.))
        s = S.ravel(); j = np.nonzero(s > .30)[0]; kand.append((P[j], s[j], np.gradient(P.reshape(n, k, 3), axis=1).reshape(-1, 3)[j] if len(j) else P[:0])); del P, S, s
    P, s, R = (np.concatenate([x[i] for x in kand]) for i in range(3)); aantal = min(int(a.korrels * a.sneeuw), len(P))
    if aantal:
        i = r.choice(len(P), aantal, replace=False, p=(s ** 2.2) / (s ** 2.2).sum()); n = 2 + r.poisson(3.5, aantal); n[r.random(aantal) < .035] += r.integers(12, 26); w = np.repeat(np.arange(aantal), n); R = R[i] / np.maximum(np.linalg.norm(R[i], axis=1), 1e-6)[:, None]; maat = np.where(n > 12, .0052, .0026); C = P[i][w] + R[w] * (r.normal(0, 1.5, len(w)) * maat[w])[:, None] + r.normal(0, .75, (len(w), 3)) * maat[w][:, None]; rad = np.exp(r.normal(-6.75, .38, len(w))).clip(.0005, .0027)
        pc = D.pointclouds.new("vachtsneeuw"); pc.resize(len(w)); (pc.attributes.get("position") or pc.attributes.new("position", "FLOAT_VECTOR", "POINT")).data.foreach_set("vector", C.astype(np.float32).ravel()); (pc.attributes.get("radius") or pc.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", rad.astype(np.float32)); pc.materials.append(korrelstof()); c.objects.link(D.objects.new("vachtsneeuw", pc)); print("KORRELS", len(w), "in", aantal, "plukjes")
    D.libraries.write(str(uit), {c}, fake_user=True, compress=False); print("VERWEERD", uit.name, round(uit.stat().st_size / 1e6), "MB", f"{time.time() - t0:.0f}s"); import json; js = T.parent / f"cache/wereld/vachtsneeuw_{uit.stem}.json"; js.parent.mkdir(parents=True, exist_ok=True); js.write_text(json.dumps(stat, indent=1))


if __name__ == "__main__": main()
