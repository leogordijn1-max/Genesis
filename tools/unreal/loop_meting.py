"""Buitenkant van de locomotiemeting: start het spel, leest de tellers van Unreal en schrijft per stand beeldtijd, 1% laag, rekentijd en geheugen. Aangeroepen door looplab.py meet."""
import json, sys, time
from pathlib import Path
import looplab as LL, unreal as U, gpuwacht, meting as M, dier_meting as DM
# naam: wat verandert er. v = snelheid, rig = kwaliteitsstand van de slurf of "uit", dieren, vacht, net (lod), veer = naveren aan, beeld = camera
REEKS = [dict(naam="stil", v=0.), dict(naam="normaal", v=1.3), dict(naam="snel", v=3.4), dict(naam="normaal-kaal", v=1.3, vacht="geen"), dict(naam="normaal-zonder-besturing", v=1.3, rig="uit"), dict(naam="normaal-zonder-naveren", v=1.3, veer=0.), dict(naam="normaal-zonder-haarsimulatie", v=1.3, zwaai=False), dict(naam="normaal-dicht", v=1.3, beeld="schouder"), dict(naam="normaal-midden", v=1.3, rig="midden", beeld="ver"), dict(naam="normaal-ver", v=1.3, rig="ver", beeld=((-22, -30, 9), (0, 0, 1), 40), vacht="200000", net=2),
         *[dict(naam=f"kudde{n}-{s}", v=1.3, dieren=n, vacht="geen", rig=s, net=2, beeld=((-14, -20, 6), (0, 0, 1), 32)) for n in (4, 8) for s in ("midden", "ver")], dict(naam="vachtkudde3", v=1.3, dieren=3, vacht="200000", rig="midden", net=2, beeld=((-14, -20, 6), (0, 0, 1), 32))]


def meet(doel, *k):
    k = dict(q.split("=", 1) for q in k); lab = k.get("label", "loop"); duur = float(k.get("duur", 9)); uit = U.UIT / "loop_meet"; P = json.loads(LL.PROFIEL.read_text(encoding="utf8")); vast = DM.VAST + [f"r.HairStrands.Voxelization.DensityScale.{q} {w}" for q, w in P["vacht"]["schaduwdichtheid"].items()] + [q for q in k.get("extra", "").split(";") if q]
    R = [{**dict(rig="dichtbij", dieren=1, vacht="400000", net=1, veer=1., zwaai=True, beeld="schuin"), **q, "naam": f"{lab}_{q['naam']}"} for q in REEKS if not k.get("kies") or q["naam"] in k["kies"].split(",")]; [q.unlink() for q in M.CSVMAP.glob(f"{lab}_*.csv*")]; G = []
    def start(p): G.append(M.Geheugen(p.pid)); G[0].start()
    with gpuwacht.Wacht(): LL.spel("meet", uit, ["-NoVSync", "-ini:Engine:[/Script/Engine.Engine]:bSmoothFrameRate=False"], 90 + len(R) * (duur + 14), 1920, start, extra=vast, duur=duur, reeks_meting=R)
    G[0].p and G[0].p.kill(); rij = [dict(**{x: q[x] for x in ("naam", "v", "rig", "dieren", "vacht", "python_ms")}, **M.vat(q["dt"], M.lees_csv(q["naam"]), G[0].tussen(q["begin"], q["eind"]))) for q in json.loads((uit / "meet.json").read_text(encoding="utf8"))]; f = Path(doel); al = [r for r in (json.loads(f.read_text(encoding="utf8")) if f.is_file() else []) if r["naam"] not in {q["naam"] for q in rij}] + rij; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(al, indent=1), encoding="utf8")
    for r in rij: print(f"  {r['naam']:>30} fps {r['fps']:>6} laag {r['fps_1pct_laag']:>6} beeld {r['beeldtijd_ms']} gpu {r['gpu_ms']} spel {r['spel_ms']} teken {r['teken_ms']} python {r['python_ms']} vram {r['vram_mb']} ram {r['ram_mb']} hap {r['haperingen']}")
