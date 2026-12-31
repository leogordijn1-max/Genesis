# Hervatten

Branch `fase8c/levende-mammoet`. Lees RESULTATEN.md en OPEN_PUNTEN.md. Python is die van Blender: `C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe`.

```
python tools/genesis/toets.py leven gang slurf                                   (kern en gedrag, twee minuten)
python tools/rig/leef_sim.py docs/fase8c/gang.json docs/fase8c/slurf.json zaden=0-7 duur=300      (acht levens)
python tools/unreal/unreal.py script tools/unreal/loop_rig.py cache/8c/rig.json    (rig opnieuw bouwen, 2,5 minuut)
python tools/unreal/leef_films.py 10 proef                                       (film klein bekijken)
python tools/unreal/looplab.py speel_genesis                                     (spelen)
```

- Na elke wijziging in `gang_kern.py` of `slurf_kern.py` moet de rig opnieuw gebouwd worden. Wijzigingen in gedrag niet.
- Rig en level nooit tegelijk bouwen. Niet tegelijk filmen en meten.
- `cache/8c` staat niet in Git. `gang.json` komt uit `gang_gegevens.py cache/8c/gang.json cache/8a5/lijf.npz mammoet mammoet_leeft`.
- Zet `r.HairStrands.Visibility.ComputeRaster` nooit op 1: dat gaf eerder een GPU-hang.
- Lokaal en niet in Git: `models/local/mammoet-rig-v004.blend`, `renders/fase8c`, `/Game/Genesis/MammoetLeeft`, `/Game/Genesis/LeefWereld`.
