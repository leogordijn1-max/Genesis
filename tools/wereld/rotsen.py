"""Eigen rotsblokken: een bol waar vlakken van af gehakt zijn, daarna verweerd. Elke zaadwaarde geeft een andere steen."""
import bpy, bmesh, numpy as np
from ruis import perlin


def ruis3(P, golf, zaad): a = P / golf; return (perlin(a[:, 0] + .37 * a[:, 2], a[:, 1] - .21 * a[:, 2], zaad) + perlin(a[:, 1] + 5 + .3 * a[:, 0], a[:, 2], zaad + 1) + perlin(a[:, 2] - 7, a[:, 0] + .4 * a[:, 1], zaad + 2)) / 2


def rots(naam, zaad, fijn=6, vlakken=22, plat=.68, hoekig=.02, stof=None):
    """Straal ongeveer 1, middelpunt op de grond. fijn 3 = kei, 6 = hoofdrots."""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=fijn, radius=1.); me = bpy.data.meshes.new(naam); b.to_mesh(me); b.free(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); D = V.reshape(-1, 3); r = np.random.default_rng(zaad); n = r.normal(size=(vlakken, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; af = r.uniform(.62, .98, vlakken)
    c = np.maximum(D @ n.T, 1e-3); straal = -hoekig * np.log(np.exp(-np.minimum(af / c, 1.25) / hoekig).sum(1)); straal = np.minimum(straal, 1.25); P = D * straal[:, None] * np.array([1.15, .85, plat]) * r.uniform(.85, 1.15, 3); lagen = np.abs(((P[:, 2] + .25 * P[:, 0] + .05 * ruis3(P, .5, zaad)) * 6 + zaad) % 1 - .5); P += D * (.07 * ruis3(P, .55, zaad + 3) + .030 * ruis3(P, .17, zaad + 6) + .012 * ruis3(P, .055, zaad + 9) - .012 * np.clip(.10 - lagen, 0, 1) / .10 * (ruis3(P, .4, zaad + 12) > 0))[:, None]
    me.vertices.foreach_set("co", P.ravel()); me.shade_smooth(); me.update()
    if stof: me.materials.append(stof)
    return bpy.data.objects.new(naam, me)
