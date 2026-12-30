"""Zelfgemaakte voorwerpen voor de slurfproeven: takje, vrucht, tak en stam, met schors in de vorm zelf, en stenen waar tak en stam op liggen.

blender -b --factory-startup --python-exit-code 1 -P tools/rig/slurf_dingen.py -- UITMAP
Elk voorwerp ligt met zijn hart op de oorsprong en zijn lengte langs x, en past precies in de capsule (a, b, r) uit de proef: de buitenkant van de schors raakt de straal, dus contact in de berekening is contact op het oog.
"""
import math, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector, noise
DINGEN = dict(takje=(.4045, .016), vrucht=(.06, .03), tak=(1.65, .055), stam=(2.4, .11))          # lengte van het hart, straal
STEUN = dict(tak=(.6, .055, .62, .15), stam=(.3, .11, .92, .19))          # stenen waar tak en stam op liggen: hoogte van het hart, straal, afstand uit het midden, halve breedte van een steen


def ruis(p, s): return noise.fractal(Vector(p) * s, .9, 2., 4) * .5


def maak(naam, l, r):
    bol = naam == "vrucht"; nu, nv = (56, 48) if bol else (int(min(max(l / r * 9, 60), 260)), 44); V, F, C = [], [], []; h = l / 2
    for i in range(nu + 1):
        t = i / nu
        if bol: a = math.pi * (t - .5); x, q = (h + r) * math.sin(a), r * math.cos(a) ** .82          # langwerpige bes
        else: x = -h - r * .9 + t * (l + 1.8 * r); q = r * min(1., math.sqrt(max(0., min(t, 1 - t) * nu / 2.2)) if min(t, 1 - t) * nu < 2.2 else 1.)          # gebroken einde: bijna vlak
        for j in range(nv):
            b = 2 * math.pi * j / nv; c, s = math.cos(b), math.sin(b)
            if bol: d = -.03 * abs(math.sin(b * 2.5)) * math.cos(math.pi * (t - .5)) + .012 * ruis((x, c * r, s * r), 60); k = .5 + ruis((x, c * r, s * r), 45); kl = (.30 + .16 * k, .035 + .03 * k, .025)
            else:
                g = ruis((x * .22 / r * .05, c * .05, s * .05), 26 if r < .03 else 34); lang = abs(ruis((x * .9, c * r * 7, s * r * 7), 5.5)); d = -.17 * lang - .05 * abs(g); d -= .02 * (1 - math.cos(b * 3 + x * 4)); k = min(max(.75 - 2.2 * lang + .5 * g, 0), 1); kl = (.075 + .13 * k, .05 + .085 * k, .034 + .05 * k)
                if i in (0, nu): kl = (.34, .25, .15)
            V.append((x, q * (1 + d) * c, q * (1 + d) * s)); C.append((*kl, 1))
    for i in range(nu):
        for j in range(nv): a, b = i * nv + j, i * nv + (j + 1) % nv; F.append((a, b, b + nv, a + nv))
    F += [tuple(range(nv))[::-1], tuple(range(nu * nv, (nu + 1) * nv))]; m = bpy.data.meshes.new(naam); m.from_pydata(V, [], F); m.validate(); m.shade_smooth(); c = m.color_attributes.new("kleur", "BYTE_COLOR", "POINT"); [setattr(c.data[i], "color", q) for i, q in enumerate(C)]; o = bpy.data.objects.new(naam, m); bpy.context.scene.collection.objects.link(o); m.materials.append(bpy.data.materials.get("ding") or bpy.data.materials.new("ding")); return o


def steen(naam, z, r, uit, br):
    """Twee stenen op de vloer, met een kuil bovenin waar het voorwerp precies in past. Oorsprong op de grond onder het midden van het voorwerp."""
    V, F, C = [], [], []; nu, nv = 40, 56; top = z - r * .35
    for kant in (-1, 1):
        k0 = len(V)
        for i in range(nu + 1):
            a = math.pi * i / nu
            for j in range(nv):
                b = 2 * math.pi * j / nv; e = lambda x, m: math.copysign(abs(x) ** m, x); x, y, h = e(math.sin(a), .6) * e(math.cos(b), .8), e(math.sin(a), .6) * e(math.sin(b), .8), e(math.cos(a), .7); g = ruis((x + 7 * kant, y, h + z), 1.6); f = ruis((x + 7 * kant, y, h + z), 7); s = 1 + .30 * g + .025 * f; w = 1.25 - .3 * (h + 1) / 2
                px, py, pz = kant * uit + br * w * x * s, br * 1.35 * w * y * s, top * ((h + 1) / 2 * (1 + .04 * f) + .02 * g * (h > 0)); q = r + .002
                if abs(py) < q: pz = min(pz, z - math.sqrt(q * q - py * py))
                V.append((px, py, max(min(pz, top + .02), -.01))); t = .20 + .16 * g + .10 * f; C.append((t * 1.04, t, t * .93, 1))
        F += [(k0 + i * nv + j, k0 + (i + 1) * nv + j, k0 + (i + 1) * nv + (j + 1) % nv, k0 + i * nv + (j + 1) % nv) for i in range(nu) for j in range(nv)]
    m = bpy.data.meshes.new(naam); m.from_pydata(V, [], F); m.validate(); m.shade_smooth(); c = m.color_attributes.new("kleur", "BYTE_COLOR", "POINT"); [setattr(c.data[i], "color", q) for i, q in enumerate(C)]; o = bpy.data.objects.new(naam, m); bpy.context.scene.collection.objects.link(o); m.materials.append(bpy.data.materials.get("ding") or bpy.data.materials.new("ding")); return o


def main():
    uit = Path(sys.argv[sys.argv.index("--") + 1]); uit.mkdir(parents=True, exist_ok=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    for n in [*DINGEN, *("steun_" + k for k in STEUN)]:
        l, r = DINGEN.get(n, (0, 0)); o = maak(n, l, r) if r else steen(n, *STEUN[n[6:]]); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=str(uit / f"SM_{n}.fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", bake_anim=False); v = np.array([q.co for q in o.data.vertices]); print("DING", n, len(v), "straal", round(float(np.linalg.norm(v[:, 1:], axis=1).max()), 4), "van", r)
    bpy.ops.wm.save_as_mainfile(filepath=str((uit / "dingen.blend").resolve()))


if __name__ == "__main__": main()
