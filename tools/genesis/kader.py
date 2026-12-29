"""Camera die vanzelf past: richting en brandpunt kiezen, de afstand volgt uit de punten. Zo hoeft een nieuw dier geen eigen cameralijst om bekeken te worden."""
import numpy as np

RICHTING = {"zij": (0, -1, .03), "driekwart": (-1, -1.05, .10), "voor": (-1, -.12, .02), "achter": (1, -.8, .12), "boven": (-.2, -.4, 1)}      # vanuit het dier naar de camera; het dier kijkt naar -x


def kader(P, richting="driekwart", mm=100., verhouding=.5625, ruimte=1.08):
    """Geeft (plek, doel, mm): kleinste afstand waarop alle punten in beeld zijn, bij een sensor van 36 mm breed."""
    r = np.array(RICHTING.get(richting, richting) if isinstance(richting, str) else richting, float); r /= np.linalg.norm(r); op = np.array([0, 0, 1.]) if abs(r[2]) < .98 else np.array([0, 1., 0]); u = np.cross(op, r); u /= np.linalg.norm(u); v = np.cross(r, u); tx = 18 / mm; ty = tx * verhouding; P = np.asarray(P, float); c = (P.max(0) + P.min(0)) / 2
    for _ in range(4):          # doel in het midden van het beeld leggen
        q = P - c; a, b, d = q @ u, q @ v, q @ r; af = max((d + np.abs(a) * ruimte / tx).max(), (d + np.abs(b) * ruimte / ty).max()); s, t = a / (af - d), b / (af - d); c = c + u * (s.max() + s.min()) / 2 * af + v * (t.max() + t.min()) / 2 * af
    return c + r * af, c, mm


def zet(sc, P, **k):
    import bpy
    from mathutils import Vector
    plek, doel, mm = kader(P, verhouding=sc.render.resolution_y / sc.render.resolution_x, **k); c = bpy.data.cameras.new("kader"); o = bpy.data.objects.new("kader", c); sc.collection.objects.link(o); c.lens = mm; c.clip_end = 1e5; o.location = plek; o.rotation_euler = (Vector(doel) - Vector(plek)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; return o
