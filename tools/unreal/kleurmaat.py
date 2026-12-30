"""Meet hoe ver Unreal-beelden van het Blender-beeld af liggen op vaste vlakken. python kleurmaat.py REF.png profiel.json BEELDNAAM beeld1.png beeld2.png ...

Vlakken staan in het profiel onder 'plekken' als [x0, y0, x1, y1] in delen van het beeld. Gemiddelde weergavekleur (0-255) en contrast (standaardafwijking) per vlak.
"""
import json, sys
import numpy as np, OpenImageIO as oiio


def lees(p):
    b = oiio.ImageBuf(p); a = np.asarray(b.get_pixels(oiio.FLOAT))[..., :3]; return a


def main():
    ref, prof, naam, *bs = sys.argv[1:]; V = json.load(open(prof, encoding="utf8"))["plekken"][naam]
    def maat(p): a = lees(p); h, w = a.shape[:2]; return {n: ((s := a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3)).mean(0) * 255, s.mean(1).std() * 255) for n, (x0, y0, x1, y1) in V.items()}
    R = maat(ref); print(f"{'':28}" + "".join(f"{n:>21}" for n in V)); toon = lambda n, M: print(f"{n[-28:]:28}" + "".join(f"  {q[0][0]:4.0f}{q[0][1]:4.0f}{q[0][2]:4.0f} s{q[1]:4.1f}" for q in M.values())); toon("BLENDER", R)
    for b in bs: Q = maat(b); toon(b, Q); print(f"{'':28}afstand {np.mean([np.linalg.norm(Q[n][0] - R[n][0]) for n in V]):.1f}")


main()
