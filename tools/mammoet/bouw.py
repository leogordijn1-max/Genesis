"""Bouw de mammoet in Blender.

blender -b --factory-startup --python-exit-code 1 -P tools/mammoet/bouw.py -- UIT.blend [opties]
  --fase 1a|1b      losse volumes met gewrichten, of de organische vorm
  --stand neutraal|referentie
  --voxel 0.008     maaswijdte in meters (0.02 = snelle proef)
"""
import argparse, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import maten as M, sdf
from vorm import Mammoet

LO, HI = np.array([215., -142., -8.]), np.array([890., 142., 462.])
B = 8


def meet_veld(f, h, werkers=8):
    """Reken alleen blokken rond het oppervlak uit. De rest krijgt een teken."""
    nb = np.ceil((HI - LO) / h / B).astype(int); n = nb * B
    D = np.empty(n, np.float32)
    idx = np.stack(np.meshgrid(*map(np.arange, nb), indexing="ij"), -1).reshape(-1, 3)
    mid = LO + (idx * B + (B - 1) / 2) * h
    # sorteer in ruimtelijke pakketten zodat ver gelegen lichaamsdelen overgeslagen worden
    orde = np.lexsort((idx[:, 1], idx[:, 2] // 6, idx[:, 0] // 4)); idx, mid = idx[orde], mid[orde]
    pakket = lambda P: f((P[:, 0], P[:, 1], P[:, 2]))
    with ThreadPoolExecutor(werkers) as ex:
        c = np.concatenate(list(ex.map(pakket, [mid[i:i + 4096] for i in range(0, len(mid), 4096)])))
        half = np.sqrt(3) * B * h / 2
        actief = np.abs(c) < half * 1.25 + 5
        vol = np.repeat(np.where(c < 0, -5., 5.)[:, None], 1, 1)
        lok = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
        for (i, j, k), v, a in zip(idx, vol[:, 0], actief):
            if not a: D[i*B:i*B+B, j*B:j*B+B, k*B:k*B+B] = v
        A = idx[actief]

        def doe(blk):
            P = LO + ((blk[:, None] * B + lok[None]) * h).reshape(-1, 3)
            w = np.clip(f((P[:, 0], P[:, 1], P[:, 2])), -5, 5).reshape(len(blk), B, B, B)
            for (i, j, k), q in zip(blk, w): D[i*B:i*B+B, j*B:j*B+B, k*B:k*B+B] = q
        list(ex.map(doe, [A[i:i + 96] for i in range(0, len(A), 96)]))
    return D


def normalen(f, P, werkers=8, e=.35):
    def deel(Q):
        d = f(tuple(Q.T))
        return np.stack([f(tuple((Q + e * np.eye(3)[i]).T)) - d for i in range(3)], -1) / e, d
    orde = np.argsort(P[:, 0] // 30 * 1000 + P[:, 2] // 40 * 10 + (P[:, 1] > 0))
    with ThreadPoolExecutor(werkers) as ex:
        r = list(ex.map(deel, [P[orde[i:i + 12000]] for i in range(0, len(P), 12000)]))
    G, d = np.empty_like(P), np.empty(len(P))
    G[orde], d[orde] = np.concatenate([a for a, _ in r]), np.concatenate([b for _, b in r])
    return G, d


def grootste_deel(V, F):
    """Houd de grootste samenhangende huid over."""
    lab = np.arange(len(V))
    while True:
        m = lab[F].min(1); nieuw = lab.copy()
        for c in range(4): np.minimum.at(nieuw, F[:, c], m)
        nieuw = nieuw[nieuw]
        if (nieuw == lab).all(): break
        lab = nieuw
    top = np.bincount(lab).argmax(); houd = lab == top
    kaart = np.cumsum(houd) - 1
    return V[houd], kaart[F[houd[F].all(1)]]


def huid(m, h_m, snel=False):
    import openvdb as vdb
    h = h_m / M.S
    D = meet_veld(m, h)
    g = vdb.FloatGrid(5.0); g.copyFromArray(D)
    V, F = g.convertToQuads(0.0)
    V, F = LO + V.astype(float) * h, F.astype(np.int64)
    V, F = grootste_deel(V, F)
    E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0)
    if snel: return V, F                                       # genoeg voor een silhouetproef
    gr = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)[:, None]

    def gemiddeld(W):
        s = np.zeros_like(W)
        np.add.at(s, E[:, 0], W[E[:, 1]]); np.add.at(s, E[:, 1], W[E[:, 0]])
        return s / gr
    # punten gelijkmatig verdelen en terugleggen op de exacte vorm
    for _ in range(3):
        V = V + .5 * (gemiddeld(V) - V)
        G, d = normalen(m, V)
        V = V - (np.clip(d, -1, 1) / np.maximum((G ** 2).sum(1), .25))[:, None] * G
    G, _ = normalen(m, V)
    N = G / np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]
    V = V + N * m.plooien(V)[:, None]
    V = V + .35 * (gemiddeld(V) - V)
    V[:, 2] = np.maximum(V[:, 2], 0)
    return V, F


def naar_wereld(V):
    return np.stack([(V[:, 0] - M.X0) * M.S, V[:, 1] * M.S, V[:, 2] * M.S], -1)


def maak(naam, V, F, col, mat, wereld=True):
    me = bpy.data.meshes.new(naam)
    me.from_pydata((naar_wereld(np.asarray(V, float)) if wereld else np.asarray(V)).tolist(), [], np.asarray(F).tolist() if isinstance(F, np.ndarray) else F)
    me.validate(); me.shade_smooth()
    o = bpy.data.objects.new(naam, me); col.objects.link(o); me.materials.append(mat)
    return o


def ringmesh(pts, n=40, groei=None):
    """Geveegde ringen langs een pad met parallel transport, dus zonder verdraaiing."""
    P, R = pts[:, :3], pts[:, 3:5]
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], [0, 1, 0]); u /= np.linalg.norm(u)
    V, F = [], []
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for i in range(len(P)):
        u = u - (u @ T[i]) * T[i]; u /= np.linalg.norm(u); w = np.cross(T[i], u)
        r = np.ones(n) if groei is None else groei(i / (len(P) - 1), a)
        V.append(P[i] + (np.cos(a) * r)[:, None] * u * R[i, 0] + (np.sin(a) * r)[:, None] * w * R[i, 1])
        if i:
            for j in range(n):
                k = (j + 1) % n; F.append([(i-1)*n+j, (i-1)*n+k, i*n+k, i*n+j])
    F += [list(range(n))[::-1], [(len(P) - 1) * n + j for j in range(n)]]
    return np.concatenate(V), F


def materiaal(naam, kleur, ruw=.75):
    m = bpy.data.materials.new(naam); m.diffuse_color = (*kleur, 1)
    if not m.node_tree: m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*kleur, 1); b.inputs["Roughness"].default_value = ruw
    return m


def spiegel(V):
    W = np.array(V, float); W[:, 1] *= -1; return W


def slagtanden_ogen(m, col, klei, oogmat):
    pad = sdf.spline([(x, l, M.GROND - y, r, r) for x, y, l, r in M.SLAGTAND], 14)
    V, F = ringmesh(pad, 48, lambda t, a: 1 + .012 * np.sin(3 * a + 5 * t))   # niet perfect rond
    for zij, W, G in (("R", V, F), ("L", spiegel(V), [f[::-1] for f in F])):
        maak("slagtand." + zij, W, G, col, klei)
    x, py, l, r = M.OOG
    for zij, s in (("R", 1), ("L", -1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r * M.S, location=M.wereld(x, py, s * l))
        o = bpy.context.object; o.name = "oog." + zij; o.data.materials.append(oogmat); o.data.shade_smooth()
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)


def gewrichten(col):
    punten = {}
    for naam, (px, py, lat) in M.GEWRICHTEN.items():
        for zij, s in ([("", 1)] if naam in M.MIDDEN else [(".R", 1), (".L", -1)]):
            o = bpy.data.objects.new("GEW_" + naam + zij, None); o.empty_display_type = "SPHERE"
            o.empty_display_size = .06; o.location = M.wereld(px, py, s * lat); o.show_in_front = True
            col.objects.link(o); punten[naam + zij] = o.location.copy()
    return punten


def collectie(naam):
    c = bpy.data.collections.new(naam); bpy.context.scene.collection.children.link(c); return c


def fase_1a(klei, bot):
    """Losse volumes: elk lichaamsdeel een eigen object, plus staven tussen de gewrichten."""
    vol, skel, gew = collectie("VOLUMES"), collectie("CONSTRUCTIE"), collectie("GEWRICHTEN")
    P = gewrichten(gew)
    for a, b in M.BOTTEN:
        for zij in ("", ".R", ".L"):
            A, C = P.get(a + zij, P.get(a) if not zij else None), P.get(b + zij, P.get(b) if not zij else None)
            if A is None or C is None: continue
            t = np.linspace(0, 1, 9)[:, None]
            r = .030 + .022 * np.abs(2 * t - 1) ** 2.5
            V, F = ringmesh(np.hstack([np.array(A) + t * (np.array(C) - np.array(A)), r, r]), 14)
            maak("staaf_" + a + zij, V, F, skel, bot, wereld=False)
    ballen = {   # px, py, lat, halve maten (px, lat, py), kanteling
        "borstkas": (570, 168, 0, (150, 118, 140), 8), "lende": (680, 160, 0, (96, 98, 96), 8), "bekken": (776, 176, 0, (76, 88, 86), -25),
        "schoudermassa": (500, 118, 0, (72, 104, 112), 0), "buik": (648, 214, 0, (112, 112, 108), 6),
        "hals": (432, 118, 0, (58, 66, 92), 0), "koepel": (367, 50, 0, (50, 53, 44), 0),
        "kopblok": (352, 105, 0, (56, 54, 62), 0), "kaakblok": (362, 160, 0, (30, 32, 32), 30),
        "schouder": (488, 160, 82, (52, 38, 95), -14), "bil": (788, 185, 66, (58, 44, 88), -10),
        "oor": (402, 92, 64, (17, 5, 32), 0)}
    for n, (px, py, lat, r, hoek) in ballen.items():
        for zij, s in ([("", 1)] if not lat else [(".R", 1), (".L", -1)]):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=M.wereld(px, py, s * lat),
                                                 rotation=(0, -np.radians(hoek), s * np.radians(40) if n == "oor" else 0))
            o = bpy.context.object; o.scale = [q * M.S for q in r]; o.name = n + zij; o.data.shade_smooth(); o.data.materials.append(klei)
            for c in o.users_collection: c.objects.unlink(o)
            vol.objects.link(o)
    seg = {"bovenarm": ("schouder", "elleboog", 46, 38), "onderarm": ("elleboog", "pols", 38, 32), "voorvoet": ("pols", "voorvoet", 32, 44),
           "dij": ("heup", "knie", 60, 42), "onderbeen": ("knie", "enkel", 42, 33), "achtervoet": ("enkel", "achtervoet", 33, 42)}
    for n, (a, b, r0, r1) in seg.items():
        for zij in (".R", ".L"):
            A, C = np.array(P[a + zij]), np.array(P[b + zij]); voet = "voet" in n
            if voet: A[:2] = C[:2]; C[2] = 0            # voet recht op de grond
            s = np.linspace(0, np.pi, 25)[:, None]; e = .22                  # ronde uiteinden die in elkaar grijpen
            t = -e + (1 + 2 * e) * (1 - np.cos(s)) / 2; r = (r0 + (r1 - r0) * np.clip(t, 0, 1)) * M.S * np.sin(s) ** .45
            if voet: t, r = np.linspace(-.1, 1, 9)[:, None], (r0 + (r1 - r0) * np.linspace(0, 1, 9)[:, None]) * M.S
            r = np.maximum(r, .01)
            V, F = ringmesh(np.hstack([A + t * (C - A), r, r * .88]), 28)
            maak(n + zij, V, F, vol, klei, wereld=False)
    sl = sdf.spline([(x, 0, M.GROND - y, r, q) for x, y, r, q in M.SLURF], 5)
    maak("slurf", *ringmesh(sl, 28), vol, klei)
    st = sdf.spline([(x, 0, M.GROND - y, r, r) for x, y, r in M.STAART], 4); maak("staart", *ringmesh(st, 20), vol, klei)
    slagtanden_ogen(None, vol, klei, klei)


def fase_1b(a, klei, oogmat):
    m = Mammoet(a.stand); lijf = collectie("MAMMOET"); gew = collectie("GEWRICHTEN")
    t = time.time(); V, F = huid(m, a.voxel, a.snel)
    o = maak("huid", V, F, lijf, klei)
    # nagels als vertexgroep, zodat ze later een eigen materiaal kunnen krijgen
    laag = np.where(V[:, 2] < 26)[0]; Q = V[laag].copy(); zij = Q[:, 1].copy(); Q[:, 1] = np.abs(Q[:, 1])
    n = m.nagels(tuple(Q.T), zij); vg = o.vertex_groups.new(name="nagels"); vg.add(laag[n < .9].tolist(), 1.0, "ADD")
    slagtanden_ogen(m, lijf, klei, oogmat)
    if a.stand == "neutraal": gewrichten(gew)
    print("HUID %d punten, %d vlakken, %.1f s" % (len(V), len(F), time.time() - t))


def main():
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--fase", default="1b", choices=["1a", "1b"])
    p.add_argument("--stand", default="neutraal", choices=list(M.STAND)); p.add_argument("--voxel", type=float, default=.02); p.add_argument("--snel", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    uit = Path(a.uit).resolve()
    if uit.exists(): raise SystemExit("Bestaat al, kies een nieuwe versie: %s" % uit)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.unit_settings.system = "METRIC"; sc.unit_settings.length_unit = "METERS"
    klei, oogmat, bot = materiaal("klei", (.36, .335, .31)), materiaal("klei_oog", (.16, .14, .13), .2), materiaal("constructie", (.75, .62, .38))
    fase_1a(klei, bot) if a.fase == "1a" else fase_1b(a, klei, oogmat)
    # meetlat op schouderhoogte, buiten de renders
    e = bpy.data.objects.new("MAAT_schouder_3.20m", None); e.empty_display_type = "SINGLE_ARROW"; e.empty_display_size = 3.2
    e.location = (M.wereld(520, 0)[0], -1.4, 0); collectie("MATEN").objects.link(e)
    uit.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); print("OPGESLAGEN", uit)


main()
