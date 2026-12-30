"""Herhalende microstructuur van huid als normaalkaart (celpatroon met fijne lijnen), geheel zelf gerekend. python micro.py UIT.png [maat]"""
import sys, numpy as np, OpenImageIO as oiio


def main():
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1024; r = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n] / n; H = np.zeros((n, n), np.float32)
    for cel, sterk in ((22, 1.), (47, .45)):
        P = r.random((cel, cel, 2)); gx, gy = (x * cel).astype(int), (y * cel).astype(int); d1 = np.full((n, n), 9.); d2 = d1.copy()
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = P[(gy + j) % cel, (gx + i) % cel]; d = np.hypot(gx + i + q[..., 0] - x * cel, gy + j + q[..., 1] - y * cel); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d, d1)
        H += sterk * np.clip((d2 - d1) * 2.2, 0, 1) ** .6 / cel
    H = H / H.std(); dx = np.roll(H, -1, 1) - np.roll(H, 1, 1); dy = np.roll(H, -1, 0) - np.roll(H, 1, 0); N = np.stack([-dx * 1.1, -dy * 1.1, np.ones_like(H)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); A = ((N * .5 + .5) * 255 + .5).astype(np.uint8); b = oiio.ImageBuf(oiio.ImageSpec(n, n, 3, "uint8")); b.set_pixels(oiio.ROI(), A); b.write(sys.argv[1]) or sys.exit(b.geterror())


main()
