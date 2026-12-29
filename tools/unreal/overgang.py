"""Zijn wisselingen tussen trappen te zien? Vergelijkt opeenvolgende beelden van een meetreeks achteruit (meting.py ... reeks=1).

python tools/unreal/overgang.py UIT.json LABEL [LABEL ...]

Elk beeld wordt op het wezen uitgesneden en even groot gemaakt. Een wisseling geeft een piek boven het gewone verschil tussen buren.
De maat is het verschil in helderheid (0 tot 255) binnen de uitsnede; piek = verschil gedeeld door de mediaan van de vijf buren aan elke kant.
"""
import json, sys
from pathlib import Path
import numpy as np, OpenImageIO as oiio
sys.path.insert(0, str(Path(__file__).resolve().parent)); from meting import REEKS
M = Path(__file__).resolve().parents[2] / "cache/unreal/meting"; MAAT = 96


def lees(p, d):
    b = oiio.ImageBuf(str(p)); f = 960 / np.tan(np.radians(40)); half = 82 * f / d; x, y = 960, 540 + (110 - 68) * f / d
    r = oiio.ROI(*[int(round(q)) for q in (x - half, x + half, y - half, y + half)], 0, 1, 0, 3); u = oiio.ImageBufAlgo.cut(b, roi=r) if r.xbegin >= 0 and r.ybegin >= 0 and r.yend <= 1080 else None
    if u is None: return None
    return oiio.ImageBufAlgo.resize(u, filtername="box", roi=oiio.ROI(0, MAAT, 0, MAAT, 0, 1, 0, 3)).get_pixels(oiio.FLOAT)[..., :3] @ np.array([.2126, .7152, .0722]) * 255


def main():
    uit = {}
    for lab in sys.argv[2:]:
        B = [(d, lees(M / f"{lab}_reeks{i:03d}.png", d)) for i, d in enumerate(REEKS)]; B = [q for q in B if q[1] is not None]; v = np.array([np.abs(a[1] - b[1]).mean() for a, b in zip(B, B[1:])]); h = np.array([b[1].mean() - a[1].mean() for a, b in zip(B, B[1:])])
        rust = np.array([np.median(np.r_[v[max(0, i - 5):i], v[i + 1:i + 6]]) for i in range(len(v))]); p = v / rust; top = np.argsort(-p)[:5]; uit[lab] = dict(beelden=len(B), gewoon_verschil=round(float(np.median(v)), 2), pieken=[dict(meter=round(B[i + 1][0] / 100, 1), verschil=round(float(v[i]), 2), keer_gewoon=round(float(p[i]), 2), helderheid=round(float(h[i]), 2)) for i in top], per_meter=[[round(b[0] / 100, 2), round(float(q), 2)] for b, q in zip(B[1:], v)]); print(lab, uit[lab]["gewoon_verschil"], uit[lab]["pieken"])
    Path(sys.argv[1]).write_text(json.dumps(uit, indent=1), encoding="utf8")


if __name__ == "__main__": main()
