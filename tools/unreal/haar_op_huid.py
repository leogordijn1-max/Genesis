"""Zet haren die los boven de huid staan terug op de huid.

python tools/unreal/haar_op_huid.py VACHT.usdc UIT.usdc NET.npz SLEUTEL x0,y0,z0,x1,y1,z1 [marge=.004]

NET.npz[SLEUTEL] = punten van de huid in dezelfde ruststand als de vacht. Alleen haren met hun wortel in de kist worden bekeken: kies een gebied waar het net fijner is dan de marge.
Waarom: een laag die voor een oudere vorm gemaakt is, zweeft een centimeter boven de huid. In rust valt dat niet op; zodra de huid buigt, blijven die haren hangen (slurfpunt, fase 8A.5).
Rafels: een rafelhaar hangt met een onzichtbaar beginstuk aan de wortel van zijn lok (tools/rig/vachtveld.py). In de kist, een kaal gebied, blijft zo'n rafel achter als de huid buigt; die krimpen we in de huid weg.
"""
import shutil, sys
import numpy as np
from pxr import Usd, UsdGeom, Vt


def main(bron, uit, net, sleutel, kist, marge="marge=.004"):
    V = np.load(net)[sleutel].astype(float); k = np.array([float(x) for x in kist.split(",")]); lo, hi = k[:3], k[3:]; m = float(marge.split("=")[1]); shutil.copyfile(bron, uit)
    s = Usd.Stage.Open(uit); c = UsdGeom.BasisCurves(next(p for p in s.Traverse() if p.IsA(UsdGeom.BasisCurves))); a = c.GetPointsAttr(); P = np.array(a.Get(), np.float32); n = np.array(c.GetCurveVertexCountsAttr().Get()); b = np.r_[0, np.cumsum(n)[:-1]]; R = P[b].astype(float); W = V[((V > lo - .03) & (V < hi + .03)).all(1)]; los = 0
    for i in np.flatnonzero(((R > lo) & (R < hi)).all(1)):
        d = W - R[i]; q = (d * d).sum(1); j = q.argmin()
        if q[j] > m * m: P[b[i]:b[i] + n[i]] += d[j].astype(np.float32); los += 1
    B1 = P[b + 1].astype(float); raf = np.flatnonzero(((B1 > lo) & (B1 < hi)).all(1) & (np.linalg.norm(B1 - R, axis=1) > .08))
    for i in raf: d = W - B1[i]; j = (d * d).sum(1).argmin(); q = P[b[i] + 1:b[i] + n[i]]; P[b[i] + 1:b[i] + n[i]] = W[j] + (q - B1[i]) * .02; P[b[i]] = W[j]
    a.Set(Vt.Vec3fArray.FromNumpy(P)); s.Save(); print(f"{uit}: {los} haren teruggezet, {len(raf)} rafels weg")


if __name__ == "__main__": main(*sys.argv[1:]) if len(sys.argv) > 5 else sys.exit(__doc__)
