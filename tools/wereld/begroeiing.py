"""Dorre graspollen, gebroken sprieten en dwergstruiken als eigen basisvormen, en het uitstrooien ervan met Geometry Nodes instances."""
import bpy, numpy as np


def mesh(naam, V, F, langs, toeval, stof):
    me = bpy.data.meshes.new(naam); me.from_pydata(V.tolist(), [], F.tolist()); me.shade_smooth(); me.attributes.new("langs", "FLOAT", "POINT").data.foreach_set("value", langs.astype(np.float32)); me.attributes.new("toeval", "FLOAT", "POINT").data.foreach_set("value", toeval.astype(np.float32)); me.materials.append(stof); return bpy.data.objects.new(naam, me)


def linten(B, dik, naar):
    """B (n, k, 3) middellijnen -> platte, licht gevouwen linten."""
    n, k, _ = B.shape; t = np.gradient(B, axis=1); t /= np.maximum(np.linalg.norm(t, axis=2, keepdims=True), 1e-9); z = np.cross(t, naar[:, None]); z /= np.maximum(np.linalg.norm(z, axis=2, keepdims=True), 1e-6); h = np.cross(z, t); V = np.stack([B - z * dik[..., None], B + h * dik[..., None] * .35, B + z * dik[..., None]], 2).reshape(-1, 3); i = (np.arange(n)[:, None, None] * k + np.arange(k - 1)[None, :, None]) * 3 + np.arange(2)[None, None]; F = np.stack([i, i + 1, i + 4, i + 3], -1).reshape(-1, 4); return V, F


def pol(naam, zaad, stof, sprieten=110, hoog=.32, straal=.055, breed=.0016, delen=7, geknakt=.28, pluim=.12, wind=.55):
    """Graspol. De wind waait langs +x: sprieten hellen die kant op, een deel is geknakt, enkele dragen een oude halm met aar."""
    r = np.random.default_rng(zaad); n = sprieten; h = r.uniform(0, 2 * np.pi, n); q = np.sqrt(r.uniform(0, 1, n)); voet = np.stack([q * straal * np.cos(h), q * straal * np.sin(h), np.zeros(n) - .02], 1); L = hoog * np.clip(r.normal(.78, .26, n), .25, 1.45); uit = np.stack([np.cos(h), np.sin(h), 0 * h], 1) * (.10 + .55 * q[:, None]) + np.array([wind * .35, 0, 0]) + r.normal(0, .16, (n, 3)) * [1, 1, 0]; ri = uit + [0, 0, 1.]; ri /= np.linalg.norm(ri, axis=1)[:, None]
    zak = r.uniform(.35, 1.5, n); wd = np.array([wind, 0, 0]) + uit * [1, 1, 0] * .8; s = np.linspace(0, 1, delen); knak = np.where(r.random(n) < geknakt, r.integers(2, delen - 1, n), 99); kr = r.normal(0, 1, (n, 3)) + [.8, 0, -.5]; kr /= np.linalg.norm(kr, axis=1)[:, None]; B = [voet]; d = ri.copy()
    for i in range(1, delen):
        d = d + (wd * .30 + np.array([0, 0, -.42]) * zak[:, None] * s[i]) * (1 / (delen - 1)) * 2.4; d = np.where((knak == i)[:, None], kr, d); d /= np.linalg.norm(d, axis=1)[:, None]; B.append(B[-1] + d * (L / (delen - 1))[:, None])
    B = np.stack(B, 1); B[..., 2] = np.maximum(B[..., 2], -.02); dik = breed * r.uniform(.6, 1.35, n)[:, None] * (1 - s[None] ** 2.2 * .92); V, F = linten(B, dik, np.cross(ri, [0, 0, 1.]) + r.normal(0, .5, (n, 3))); lg = np.repeat(np.tile(s, n), 3); tv = np.repeat(r.random(n), delen * 3)
    m = int(sprieten * pluim)
    if m:        # halmen met een losse aar
        W = []; G = []; A = []; T = []; o = len(V)
        for j in range(m):
            H = hoog * r.uniform(1.0, 1.4); a = r.uniform(0, 6.28); top = np.array([np.cos(a), np.sin(a), 0]) * .22 * H + [wind * .38 * H, 0, 0]; b = np.stack([voet[j] * .6 + top * x ** 1.7 + [0, 0, H * x * (1 - .10 * x)] for x in np.linspace(0, 1, 9)]); aar = []
            for k in range(22): x = r.uniform(.78, 1.); p0 = voet[j] * .6 + top * x ** 1.7 + [0, 0, H * x * (1 - .10 * x)]; e = r.normal(0, .5, 3) + [.7, 0, .7]; e /= np.linalg.norm(e); aar.append(np.stack([p0 + e * .016 * y for y in np.linspace(0, 1, 3)]))
            v, f = linten(b[None], np.full((1, 9), breed * .55), np.array([[0, 1., .1]])); W.append(v); G.append(f + o); A.append(np.repeat(np.linspace(.2, .9, 9), 3)); T.append(np.full(len(v), .6)); o += len(v); v, f = linten(np.array(aar), np.tile([.0005, .0011, .0003], (22, 1)), r.normal(size=(22, 3))); W.append(v); G.append(f + o); A.append(np.full(len(v), .8)); T.append(np.full(len(v), .4)); o += len(v)
        V = np.vstack([V] + W); F = np.vstack([F] + G); lg = np.concatenate([lg] + A); tv = np.concatenate([tv] + T)
    return mesh(naam, V, F, lg, tv, stof)


def strooisel(naam, zaad, stof, aantal=26):
    """Losse afgebroken sprieten, plat op de sneeuw."""
    r = np.random.default_rng(zaad); a = r.uniform(0, 6.28, aantal); L = r.uniform(.04, .16, aantal); p = np.concatenate([r.normal(0, .16, (aantal, 2)), np.full((aantal, 1), .003)], 1); s = np.linspace(-.5, .5, 5); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); B = p[:, None] + d[:, None] * (s[None] * L[:, None])[..., None]; B[..., 2] += (s[None] ** 2) * r.uniform(0, .05, aantal)[:, None]; V, F = linten(B, np.tile([.0007, .0014, .0015, .0012, .0005], (aantal, 1)), np.tile([0, 0, 1.], (aantal, 1)) + r.normal(0, .3, (aantal, 3))); return mesh(naam, V, F, np.repeat(np.tile(s + .5, aantal), 3), np.repeat(r.random(aantal), 15), stof)


def struik(naam, zaad, stof, hoog=.42, stammen=11):
    """Kale dwergwilg of dwergberk: lage, door de wind geknauwde takken die zich vertakken."""
    r = np.random.default_rng(zaad); V, F, A, T = [], [], [], []; o = 0
    def buis(P, R, a0, a1, tt):
        nonlocal o; k = 5; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, [.31, .2, .93]); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(t, u); h = np.arange(k) * 2 * np.pi / k; v = (P[:, None] + (u[:, None] * np.cos(h)[None, :, None] + w[:, None] * np.sin(h)[None, :, None]) * R[:, None, None]).reshape(-1, 3); i = np.arange(len(P) - 1)[:, None] * k + np.arange(k)[None]; j = np.arange(len(P) - 1)[:, None] * k + (np.arange(k)[None] + 1) % k; V.append(v); F.append(np.stack([i, j, j + k, i + k], -1).reshape(-1, 4) + o); A.append(np.repeat(np.linspace(a0, a1, len(P)), k)); T.append(np.full(len(v), tt)); o += len(v)
    def tak(p, d, L, dik, diep):
        n = 7; P = [p]; e = d
        for _ in range(n - 1): e = e + r.normal(0, .20, 3) + np.array([.05, 0, .07]); e /= np.linalg.norm(e); P.append(P[-1] + e * L / (n - 1))
        P = np.array(P); buis(P, np.linspace(dik, dik * .5, n), 1 - diep / 4, 1 - diep / 4 + .25, r.random())
        if diep:
            for _ in range(r.integers(3, 6)): i = r.integers(2, n); q = r.normal(0, .75, 3) + e + [.15, 0, .25]; q /= np.linalg.norm(q); tak(P[i], q, L * r.uniform(.42, .72), dik * .55, diep - 1)
    for _ in range(stammen): a = r.uniform(0, 6.28); d = np.array([np.cos(a), np.sin(a), r.uniform(.35, 1.1)]); tak(np.array([np.cos(a), np.sin(a), 0]) * .05, d / np.linalg.norm(d), hoog * r.uniform(.4, .75), .0055, 3)
    return mesh(naam, np.vstack(V), np.vstack(F), np.concatenate(A), np.concatenate(T), stof)


def strooi(naam, P, draai, schaal, soort, soorten, kantel=None):
    """Geometry Nodes: elk punt krijgt een exemplaar uit 'soorten'. De vormen zelf staan maar een keer in het geheugen."""
    n = len(P); me = bpy.data.meshes.new(naam); me.vertices.add(n); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); R = np.zeros((n, 3), np.float32); R[:, 2] = draai
    if kantel is not None: R[:, :2] = kantel
    me.attributes.new("draai", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", R.ravel()); me.attributes.new("maat", "FLOAT", "POINT").data.foreach_set("value", schaal.astype(np.float32)); me.attributes.new("soort", "INT", "POINT").data.foreach_set("value", soort.astype(np.int32)); o = bpy.data.objects.new(naam, me); c = bpy.data.collections.new("bron_" + naam)
    for s in soorten: c.objects.link(s)
    t = bpy.data.node_groups.new("GEN_Strooi_" + naam, "GeometryNodeTree"); t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N = t.nodes.new; L = t.links.new; gi, go = N("NodeGroupInput"), N("NodeGroupOutput"); mp = N("GeometryNodeMeshToPoints"); ip = N("GeometryNodeInstanceOnPoints"); ci = N("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = c; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; ip.inputs["Pick Instance"].default_value = True
    def at(q, d): a = N("GeometryNodeInputNamedAttribute"); a.data_type = d; a.inputs[0].default_value = q; return a.outputs[0]
    e = N("FunctionNodeEulerToRotation"); L(at("draai", "FLOAT_VECTOR"), e.inputs[0]); L(e.outputs[0], ip.inputs["Rotation"]); L(at("maat", "FLOAT"), ip.inputs["Scale"]); L(at("soort", "INT"), ip.inputs["Instance Index"]); L(gi.outputs[0], mp.inputs[0]); L(mp.outputs[0], ip.inputs["Points"]); L(ci.outputs[0], ip.inputs["Instance"]); L(ip.outputs[0], go.inputs[0]); o.modifiers.new("strooi", "NODES").node_group = t; return o
