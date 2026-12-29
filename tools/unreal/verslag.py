"""Vat meetrondes samen: tabel, spreiding tussen rondes en kosten per wezen.

python tools/unreal/verslag.py METING.json [UIT.json]
Kosten per wezen = helling van een rechte lijn door de tijden bij 1 wezen en meer. Vaste kosten = wat de techniek kost zodra er een staat, boven het lege level.
"""
import json, statistics as st, sys
from pathlib import Path
import numpy as np


def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf8")
    R = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); G = {}
    for r in R: G.setdefault((r["variant"], r["beeld"], r["soort"], r["aantal"]), []).append(r)
    med = lambda L, k: round(st.median([q[k] for q in L if q[k] is not None]), 2) if any(q[k] is not None for q in L) else None; uit = dict(rijen=[], kosten=[]); K = ("fps", "fps_1pct_laag", "beeldtijd_ms", "p99_ms", "langste_ms", "gpu_ms", "spel_ms", "teken_ms", "vram_mb", "ram_mb", "haperingen")
    print("| Variant | Beeld | Fase | Wezens | Fps | 1% laag | GPU ms | Spel ms | Teken ms | VRAM GB | RAM GB | Beelden >16,7 ms | >33 ms | Spreiding fps |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for (v, b, s, n), L in sorted(G.items(), key=lambda q: (q[0][2], q[0][1], q[0][0], q[0][3])):
        m = {k: med(L, k) for k in K}; sp = round(100 * (max(q["fps"] for q in L) / min(q["fps"] for q in L) - 1), 1) if len(L) > 1 else None; m.update({k: sum(q.get(k, 0) for q in L) for k in ("haperingen", "boven_16ms", "boven_33ms")}); uit["rijen"].append(dict(variant=v, beeld=b, soort=s, aantal=n, rondes=len(L), spreiding_pct=sp, **m)); print(f"| {v} | {b} | {s} | {n} | {m['fps']:.0f} | {m['fps_1pct_laag']:.0f} | {m['gpu_ms']} | {m['spel_ms']} | {m['teken_ms']} | {m['vram_mb'] / 1024:.1f} | {m['ram_mb'] / 1024:.1f} | {m['boven_16ms']} | {m['boven_33ms']} | {'' if sp is None else f'{sp}%'} |")
    print("\n| Variant | Beeld | Fase | GPU ms per wezen | Teken ms per wezen | Vaste GPU ms | VRAM MB per wezen |\n|---|---|---|---|---|---|---|")
    for v, b, s in dict.fromkeys((q["variant"], q["beeld"], q["soort"]) for q in uit["rijen"]):
        P = {q["aantal"]: q for q in uit["rijen"] if (q["variant"], q["beeld"], q["soort"]) == (v, b, s)}; n = [k for k in P if k and P[k]["gpu_ms"]]
        if len(n) < 3: continue
        f = {k: np.polyfit(n, [P[a][k] for a in n], 1) for k in ("gpu_ms", "teken_ms", "vram_mb")}; leeg = P.get(0, {}).get("gpu_ms"); k = dict(variant=v, beeld=b, soort=s, gpu_ms_per_wezen=round(f["gpu_ms"][0], 3), teken_ms_per_wezen=round(f["teken_ms"][0], 3), vast_gpu_ms=round(f["gpu_ms"][1] - leeg, 2) if leeg else None, vram_mb_per_wezen=round(f["vram_mb"][0], 1)); uit["kosten"].append(k); print("| " + " | ".join(str(q) for q in k.values()) + " |")
    if len(sys.argv) > 2: Path(sys.argv[2]).write_text(json.dumps(uit, indent=1), encoding="utf8")


if __name__ == "__main__": main()
