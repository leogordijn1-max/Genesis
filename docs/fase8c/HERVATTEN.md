# Hervatten

Branch `fase8c/levende-mammoet`. Lees PLAN.md en PROGRESS.md. Tussenbestanden staan in `cache/8c` (niet in git) en zijn opnieuw te maken:

```
python tools/rig/gang_gegevens.py cache/8c/gang.json cache/8a5/lijf.npz mammoet mammoet_leeft
python tools/rig/gang_zwaai.py cache/8c/gang.json gang=A        (of B, C)
python tools/rig/gang_bots.py cache/8c/gang.json n=200          (botsing tussen poten, vaste zaden)
```

Python is die van Blender: `C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe`.
Zet r.HairStrands.Visibility.ComputeRaster nooit op 1: dat gaf eerder een GPU-hang.
