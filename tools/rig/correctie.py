"""Correctievormen automatisch uitrekenen: wat gewone (lineaire) skinning in een gebogen gewricht fout doet, als vormsleutel in rust. Zo'n sleutel werkt in Unreal als morph target.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/correctie.py -- UIT.blend PROFIEL SKELET.npz LAGEN.npz

1. zet een gewricht in zijn zwaarste hoek (de botten van het vervormingsskelet, los van de stuurlaag)
2. doel = zelfde huid met de grove vorm gladgestreken en het fijne detail in de meegedraaide richting teruggelegd (delta mush)
3. duw de streek langs de normaal naar buiten tot het volume weer gelijk is aan rust: vlees verdwijnt niet
4. reken het verschil terug door de skinning heen naar rust (3x3 per punt omgekeerd)
De waarde van de sleutel volgt de gewrichtshoek: hoek / ijkhoek, tussen 0 en 1,25.
"""
import importlib, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Euler
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import gewicht as GW, proef as PF
from net_en_gewicht import normalen


class Skelet:
    """Lineaire skinning zonder Blender-regels: hoeken per bot in, matrices en punten uit."""
    def __init__(s, r, P, namen): s.B = [b.name for b in r.data.bones if not b.name.startswith(("st_", "hlp_"))]; s.M = {b: np.array(r.data.bones[b].matrix_local) for b in s.B}; s.o = {b: r.data.bones[b].parent.name if r.data.bones[b].parent else None for b in s.B}; s.L = {b: (np.linalg.inv(s.M[s.o[b]]) if s.o[b] else np.eye(4)) @ s.M[b] for b in s.B}; s.half, s.namen = P.HALF, namen
    def zet(s, hoeken):
        H = {}
        for b, e in hoeken.items(): H[b] = np.array(Euler(np.radians(e)).to_matrix().to_4x4())
        for h, (_, on) in s.half.items():
            for k in "LR":
                if f"{on}_{k}" in hoeken: H[f"{h}_{k}"] = np.array(Euler(np.radians(hoeken[f"{on}_{k}"])).to_quaternion().slerp(Euler((0, 0, 0)).to_quaternion(), .5).to_matrix().to_4x4())
        W, klaar = {}, []
        for b in s.B: W[b] = (W[s.o[b]] if s.o[b] else np.eye(4)) @ s.L[b] @ H.get(b, np.eye(4))
        return np.stack([W[b] @ np.linalg.inv(s.M[b]) for b in s.namen])


def huid(A, T, V): M = np.einsum("vb,bij->vij", A, T); return np.einsum("vij,vj->vi", M[:, :3, :3], V) + M[:, :3, 3], M[:, :3, :3]


class Mush:
    def __init__(s, net, V, keer=14): s.net, s.keer = net, keer; s.G = net.glad(V, keer); s.d = np.einsum("vji,vj->vi", s.assen(s.G), V - s.G)
    def assen(s, G): n = normalen(G, s.net.F); e = np.zeros_like(G); a, b = s.net.E.T; e[a] = G[b] - G[a]; t = e - (e * n).sum(1, keepdims=True) * n; t /= np.maximum(np.linalg.norm(t, axis=1), 1e-12)[:, None]; return np.stack([t, np.cross(n, t), n], 2)
    def __call__(s, P): G = s.net.glad(P, s.keer); return G + np.einsum("vij,vj->vi", s.assen(G), s.d)


def main():
    uit, prof, skel, lagen = sys.argv[sys.argv.index("--") + 1:]; P = importlib.import_module(prof); Z, G = np.load(skel), np.load(lagen); r = PF.rig(); namen = Z["namen"].tolist(); H = bpy.data.objects["huid"]; i2 = G["i2"]; V = Z["V3"][i2].astype(float); A = Z["A2"].astype(float); F = G["f2"]; net = GW.Net(V, F); mush = Mush(net, V); S = Skelet(r, P, namen); plek = {l: None for l in (1, 0)}
    om = np.full(len(Z["V3"]), -1); om[i2] = np.arange(len(i2))
    for naam, (bot, as_, hoek, (h, straal), vol) in P.CORRECTIES.items():
        for k in "LR":
            z = 1 if k == "R" else -1; e = [0., 0., 0.]; e[as_] = hoek; T = S.zet({f"{bot}_{k}": tuple(e)}); X, M = huid(A, T, V); mid = np.array(r.data.bones[f"{h}_{k}"].head_local); af = np.linalg.norm(V - mid, axis=1); m = (1 - GW.zacht(af, .62 * straal, 1.08 * straal)) * GW.zacht(V[:, 1] * z, .0, .10); D = (mush(X) - X) * m[:, None]; Y = X + D; tekst = ""
            if vol:
                q = PF.Streek(F, (af < straal * .92) & (V[:, 1] * z > .02)); v0, v1 = q.volume(V), q.volume(X); n = normalen(net.glad(Y, 6), F); a = net.glad(m, 4); c = 0.; stap = 1e-3
                for _ in range(6): f0, f1 = q.volume(Y + n * (a * c)[:, None]) - v0, q.volume(Y + n * (a * (c + stap))[:, None]) - v0; c = float(np.clip(c - f0 * stap / (f1 - f0 or 1e-9), -.04, .04))
                Y = Y + n * (a * c)[:, None]; tekst = f"volume {100 * (v1 / v0 - 1):+.1f}% -> {100 * (q.volume(Y) / v0 - 1):+.1f}%, uitzetting {c * 1e3:.1f} mm"
            D = np.linalg.solve(M, (Y - X)[:, :, None])[:, :, 0]; D[np.linalg.norm(D, axis=1) < 1e-4] = 0
            for o, i in ((H, None), (bpy.data.objects["huid_licht1"], om[G["i1"]]), (bpy.data.objects["huid_licht2"], om[G["i0"]])):
                d = D if i is None else D[i]; n_ = f"cor_{naam}_{k}"; b0 = np.empty(len(d) * 3, np.float32); o.data.shape_keys.reference_key.data.foreach_get("co", b0); s = o.data.shape_keys.key_blocks.get(n_) or o.shape_key_add(name=n_, from_mix=False); s.data.foreach_set("co", (b0.reshape(-1, 3) + d).astype(np.float32).ravel()); s.slider_max = 1.25; s.value = 0; s.driver_remove("value"); f = s.driver_add("value").driver; f.type = "SCRIPTED"; w = f.variables.new(); w.name = "h"; w.type = "TRANSFORMS"; t = w.targets[0]; t.id = r; t.bone_target = f"{bot}_{k}"; t.transform_type = "ROT_" + "XYZ"[as_]; t.transform_space = "LOCAL_SPACE"; t.rotation_mode = "XYZ"; f.expression = f"min(max(degrees(h)/{hoek},0),1.25)"
            print("CORRECTIE", naam, k, tekst, "punten", int((np.abs(D).sum(1) > 0).sum()), "max mm", round(float(np.linalg.norm(D, axis=1).max() * 1e3), 1))
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(uit).resolve()), compress=True)


if __name__ == "__main__": main()
