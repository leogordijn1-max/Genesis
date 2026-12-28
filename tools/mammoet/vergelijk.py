"""Leg het silhouet van het model over blad 01 en meet de overlap. Python van Blender:
python vergelijk.py UITMAP SILMAP     SILMAP bevat zij_links.png (900 breed) en voor.png (510 breed) uit beeld.py --silhouet
Oranje = alleen referentie, blauw = alleen model, grijs = beide."""
import sys, json
from pathlib import Path
import numpy as np, OpenImageIO as oiio
hier = Path(__file__).resolve().parents[2]; uit, sil = Path(sys.argv[1]), Path(sys.argv[2]); uit.mkdir(parents=True, exist_ok=True)
def lees(f): return oiio.ImageBuf(str(f)).get_pixels(oiio.FLOAT)[:, :, :3]
ref = lees(hier / "references/mammoet/01-basis.jpg")
def dicht(m):
    """Vul gaten: alles wat niet vanaf de rand bereikbaar is hoort bij het dier... behalve grote openingen."""
    vrij = ~m; buiten = np.zeros_like(m); buiten[0], buiten[:, 0], buiten[:, -1] = vrij[0], vrij[:, 0], vrij[:, -1]
    while True:
        n = buiten.copy(); n[1:] |= buiten[:-1]; n[:-1] |= buiten[1:]; n[:, 1:] |= buiten[:, :-1]; n[:, :-1] |= buiten[:, 1:]; n &= vrij
        if (n == buiten).all(): return ~buiten
        buiten = n
def masker(x0, x1, y0, y1):
    c = np.pad(ref[max(y0, 0):y1, x0:x1], ((max(-y0, 0), 0), (0, 0), (0, 0)), mode="edge")
    ach = (c[:, :6].mean(1) + c[:, -6:].mean(1))[:, None] / 2
    d = c - ach; kleur = np.abs(d - d.mean(2, keepdims=True)).sum(2); licht = -d.mean(2)
    m = (licht > .16) | (kleur > .075)
    for _ in range(1):                                  # losse jpeg-punten weg
        b = np.pad(m, 1).astype(int); s = sum(np.roll(b, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1))[1:-1, 1:-1]; m = s >= 5
    return m
uitslag = {}
# zijaanzicht: beeld is gecentreerd op px 470, py 229. Vooraanzicht: px 1245, py 231
for naam, cx, cy in (("zij_links", 470, 229), ("voor", 1245, 231)):
    M = lees(sil / (naam + ".png")).mean(2) < .5; h, b = M.shape
    R = masker(cx - b // 2, cx + b // 2, cy - h // 2, min(cy + h // 2, 500)); n = min(len(R), h, 457 - (cy - h // 2)); R, M = R[:n], M[:n]
    open_ = np.ones((n, b, 3)); open_[R & M] = (.55, .55, .55); open_[R & ~M] = (1, .5, .1); open_[M & ~R] = (.1, .4, 1)
    im = oiio.ImageBuf(oiio.ImageSpec(b, n, 3, "uint8")); im.set_pixels(oiio.ROI(0, b, 0, n), open_.astype(np.float32)); im.write(str(uit / ("overlap_" + naam + ".png")))
    uitslag[naam] = dict(overlap=round(float((R & M).sum() / (R | M).sum()), 4), alleen_ref=int((R & ~M).sum()), alleen_model=int((M & ~R).sum()))
print(json.dumps(uitslag)); (uit / "overlap.json").write_text(json.dumps(uitslag, indent=2))
