"""Leg renders naast elkaar op één blad. Gebruik de Python van Blender:
python blad.py UIT.jpg KOLOMMEN CELBREEDTE beeld1 beeld2 ...   (beeld@x0,y0,x1,y1 = uitsnede)"""
import sys, OpenImageIO as oiio
from OpenImageIO import ImageBuf, ImageBufAlgo as A, ROI
uit, kol, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); cellen = []
for s in sys.argv[4:]:
    naam, _, u = s.partition("@"); im = ImageBuf(naam)
    if im.has_error: raise SystemExit(im.geterror())
    if u:
        x0, y0, x1, y1 = map(int, u.split(",")); im = A.cut(im, roi=ROI(x0, x1, y0, y1, 0, 1, 0, 3))
    sp = im.spec(); cellen.append(A.resize(im, roi=ROI(0, b, 0, round(b * sp.height / sp.width), 0, 1, 0, 3)))
rijen = [cellen[i:i + kol] for i in range(0, len(cellen), kol)]
hoogtes = [max(c.spec().height for c in r) for r in rijen]
blad = ImageBuf(oiio.ImageSpec(b * kol, sum(hoogtes), 3, "uint8")); A.fill(blad, (.3, .3, .3)); y = 0
for r, h in zip(rijen, hoogtes):
    for i, c in enumerate(r): A.paste(blad, i * b, y, 0, 0, c)
    y += h
blad.specmod().attribute("Compression", "jpeg:88")
if not blad.write(uit): raise SystemExit(blad.geterror())
