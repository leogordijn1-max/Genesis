"""Bouw de mammoet in Blender.

blender -b --factory-startup --python-exit-code 1 -P tools/mammoet/bouw.py -- UIT.blend [opties]
  --fase 1a|1b      losse volumes met gewrichten, of de organische vorm
  --stand neutraal|referentie
  --voxel 0.009     maaswijdte in meters (0.02 = snelle proef)
  --symmetrisch     zonder de kleine asymmetrie, handig voor retopologie
"""
import argparse, sys, time
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import maten as M, sdf, veld
from vorm import Mammoet

LO, HI = np.array([215., -142., -8.]), np.array([890., 142., 462.])
B = 8


def rasteras(lo, hi, h, dichtheid):
    """Rasterlijnen met wisselende afstand: fijn bij kop, slurf en voeten, grover op de flank."""
    p = [lo]
    while p[-1] < hi or len(p) % B: p.append(p[-1] + h * dichtheid(p[-1]))
    return np.array(p)


def assen(h, lo, hi):
    f = lambda q, a, b, v0, v1: v0 + (v1 - v0) * float(sdf.smooth(np.float64(q), a, b))
    return [rasteras(lo[0], hi[0], h, lambda q: f(q, 405, 450, .66, 1.2)),
            rasteras(lo[1], hi[1], h, lambda q: f(abs(q), 74, 100, .84, 1.2)),
            rasteras(lo[2], hi[2], h, lambda q: .84)]


def meet_veld(pool, as_):
    """Reken alleen blokken rond het oppervlak uit. De rest krijgt een teken."""
    n = np.array([len(a) for a in as_]); nb = n // B
    D = np.empty(n, np.float32)
    idx = np.stack(np.meshgrid(*map(np.arange, nb), indexing="ij"), -1).reshape(-1, 3)
    blok = [a.reshape(-1, B) for a in as_]; m_, r_ = [b.mean(1) for b in blok], [np.ptp(b, axis=1) / 2 + .8 for b in blok]
    mid = np.stack([m_[i][idx[:, i]] for i in range(3)], -1)
    half = np.sqrt(sum(r_[i][idx[:, i]] ** 2 for i in range(3)))
    # sorteer in ruimtelijke pakketten zodat ver gelegen lichaamsdelen overgeslagen worden
    orde = np.lexsort(((idx % 4) @ [16, 4, 1], idx[:, 1] // 4, idx[:, 2] // 4, idx[:, 0] // 4)); idx, mid, half = idx[orde], mid[orde], half[orde]
    c = np.concatenate(pool.map(veld.afstand, [mid[i:i + 2048] for i in range(0, len(mid), 2048)], 1))
    actief = np.abs(c) < half * 1.15 + 1.5
    vol = np.repeat(np.where(c < 0, -5., 5.)[:, None], 1, 1)
    lok = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
    for (i, j, k), v, a in zip(idx, vol[:, 0], actief):
        if not a: D[i*B:i*B+B, j*B:j*B+B, k*B:k*B+B] = v
    A = idx[actief]

    def punten(blk):
        I = (blk[:, None] * B + lok[None]).reshape(-1, 3); return np.stack([as_[i][I[:, i]] for i in range(3)], -1)
    delen = [A[i:i + 48] for i in range(0, len(A), 48)]
    for blk, w in zip(delen, pool.imap(veld.afstand, map(punten, delen))):
        for (i, j, k), q in zip(blk, np.clip(w, -5, 5).reshape(len(blk), B, B, B)): D[i*B:i*B+B, j*B:j*B+B, k*B:k*B+B] = q
    return D


def normalen(pool, P):
    orde = np.argsort(P[:, 0] // 24 * 1e6 + P[:, 2] // 24 * 1e3 + P[:, 1] // 24)
    r = pool.map(veld.helling, [P[orde[i:i + 6000]] for i in range(0, len(P), 6000)], 1)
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


def huid(m, h_m, snel=False, venster=None, stand="neutraal"):
    with veld.werkers(stand, m.asym) as pool: return _huid(m, h_m, snel, venster, pool)


def _huid(m, h_m, snel, venster, pool):
    import openvdb as vdb
    h = h_m / M.S
    lo, hi = LO.copy(), HI.copy()
    if venster: lo[0], hi[0], hi[2], lo[2] = venster[0], venster[1], M.GROND - venster[2], M.GROND - venster[3] if venster[3] < 457 else -8
    t0 = time.time(); as_ = assen(h, lo, hi); D = meet_veld(pool, as_); t1 = time.time()
    if venster:                                                   # proefuitsnede: open snijvlakken dichtzetten
        for s in (0, -1): D[s] = 5; D[:, :, s] = 5
    g = vdb.FloatGrid(5.0); g.copyFromArray(D)
    V, F = g.convertToQuads(0.0)
    V, F = np.stack([np.interp(V[:, i], np.arange(len(as_[i])), as_[i]) for i in range(3)], -1), F.astype(np.int64)
    V, F = grootste_deel(V, F)
    E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0)
    if snel: return m.scheef(V), F, None                                       # genoeg voor een silhouetproef
    gr = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)[:, None]

    def gemiddeld(W):
        s = np.zeros_like(W)
        np.add.at(s, E[:, 0], W[E[:, 1]]); np.add.at(s, E[:, 1], W[E[:, 0]])
        return s / gr
    t2 = time.time()
    # punten gelijkmatig verdelen en terugleggen op de exacte vorm
    for _ in range(4):
        V = V + .5 * (gemiddeld(V) - V)
        G, d = normalen(pool, V)
        V = V - (np.clip(d, -1, 1) / np.maximum((G ** 2).sum(1), .25))[:, None] * G
    G, d = normalen(pool, V)
    V = V - (np.clip(d, -1, 1) / np.maximum((G ** 2).sum(1), .25))[:, None] * G
    N = G / np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]
    V = V + N * m.plooien(V)[:, None]
    V = V + .22 * (gemiddeld(V) - V)
    V[:, 2] = np.maximum(V[:, 2], 0)
    print("HUIDTIJD veld %.0f mesh %.0f afwerking %.0f s" % (t1 - t0, t2 - t1, time.time() - t2))
    zij = V[:, 1]; nagel = np.where(V[:, 2] < 30, m._nagelvlak(V[:, 0], np.abs(zij), V[:, 2], zij), 9) < -.3
    return m.scheef(V), F, nagel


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


def oogplek(m, x, py, l):
    p = np.array([[x, l, M.GROND - py]]); return naar_wereld(m.scheef(p) if m else p)[0].tolist()


def slagtanden_ogen(m, col, klei, oogmat):
    pad = sdf.spline([(x, l, M.GROND - y, r, r) for x, y, l, r in M.SLAGTAND], 14)
    for zij in "RL":
        links = zij == "L"; q = pad.copy()
        if links and m and m.asym:                                # linkertand iets korter en verder afgesleten
            q = q[:int(len(q) * .972)]; q[-4:, 3:] *= np.array([.93, .82, .66, .42])[:, None]
        n = len(q)
        # niet perfect rond, zachte lengtegroeven en een licht afgesleten punt
        V, F = ringmesh(q, 56, lambda t, a: 1 + .014 * np.sin(2 * a + 4 * t) + .007 * np.sin(5 * a + 7 * t + links)
                        + .006 * np.sin(t * 70 + links) * min(1, 4 * t) - .10 * max(0, (t - .86) / .14) * np.clip(np.cos(a - 2.2), 0, 1))
        if links: V, F = spiegel(V), [f[::-1] for f in F]
        maak("slagtand." + zij, m.scheef(V) if m else V, F, col, klei)
    x, py, l, r = M.OOG
    for zij, s in (("R", 1), ("L", -1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r * M.S, location=oogplek(m, x, py, s * l))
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
    st = sdf.spline([(x, 0, M.GROND - y, r, q) for x, y, r, q in M.STAART], 4); maak("staart", *ringmesh(st, 20), vol, klei)
    slagtanden_ogen(None, vol, klei, klei)


def fase_1b(a, klei, oogmat):
    m = Mammoet(a.stand, 0.0 if a.symmetrisch else 1.0); lijf = collectie("MAMMOET"); gew = collectie("GEWRICHTEN")
    t = time.time(); V, F, nagel = huid(m, a.voxel, a.snel, [float(q) for q in a.venster.split(",")] if a.venster else None, a.stand)
    o = maak("huid", V, F, lijf, klei)
    # nagels als vertexgroep, zodat ze later een eigen materiaal kunnen krijgen
    if nagel is not None: o.vertex_groups.new(name="nagels").add(np.where(nagel)[0].tolist(), 1.0, "ADD")
    slagtanden_ogen(m, lijf, klei, oogmat)
    if a.stand == "neutraal": gewrichten(gew)
    print("HUID %d punten, %d vlakken, %.1f s" % (len(V), len(F), time.time() - t))


def main():
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--fase", default="1b", choices=["1a", "1b"])
    p.add_argument("--stand", default="neutraal", choices=list(M.STAND)); p.add_argument("--voxel", type=float, default=.02); p.add_argument("--snel", action="store_true")
    p.add_argument("--symmetrisch", action="store_true"); p.add_argument("--venster", default="", help="px0,px1,py0,py1: bouw alleen deze uitsnede")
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
