"""Profiel van de mammoet vanaf fase 8C. Alles uit mammoet_gang.py (fase 8B), met een rustiger zwaai en poten die elkaar ontwijken. De drie gangvarianten staan hier naast elkaar.

A = fase 8B, ongewijzigd. B = zelfde steunduur als 8B, eerder afrollen en gelijkmatiger zwaaien. C = ook een kortere steun, dus een langere en tragere zwaai. C is de standaard.
De getallen van B en C komen uit een zoektocht (kleinste versnelling en pieksnelheid van de enkel bij vijf snelheden, met de olifanthoeken van Ren e.a. 2008 als grens). [K] tenzij anders vermeld.
"""
from mammoet_gang import *
import mammoet_gang as _g

RUIMTE = dict(vrij_a=.64, vrij_v=.64, vrij_l=.62, smal=.10, voorlast=.022, wacht=.55)          # voorlast: m opzij leunen voordat een poot loskomt; wacht: s tussen willen lopen en de eerste poot los; vrij: m tussen de harten van twee voeten; een voet is 0,54 m breed
VARIANTEN = {"A": {}, 
    "B": {**RUIMTE, **dict(vorm=1, duur=0, Pf=0.15, Pl=-0.03, Px=0.07, op_v=0.301, neer_v=0.411, op_a=0.28, neer_a=0.34, af_t=0.619, af_p=2.308, zr_a=0.478, zr_b=0.263, zr_c=0.929, rol_top_v=0.639, rol_top_a=0.413, rol_af=0.95, zak1=0.113, zak0=0.06)}, 
    "C": {**RUIMTE, **dict(vorm=1, duur=0.05, Pf=0.12, Pl=0, Px=0.08, op_v=0.3, neer_v=0.353, op_a=0.38, neer_a=0.344, af_t=0.674, af_p=1.611, zr_a=0.45, zr_b=0.251, zr_c=0.924, rol_top_v=0.669, rol_top_a=0.464, rol_af=0.941, zak1=0.108, zak0=0.06)}}
WACHT = .40          # s, zie Koers
SAMEN = .7          # zie Koers in gang_regie.py
LIJF = "mammoet"          # het profiel met botten en correctievormen
GANG = {**_g.GANG, **VARIANTEN["C"]}

# vormen op de huid voor het leven: naam: (hart (x, |y|, z), stralen, dikte in m). De ribben gaan minder ver uit dan de flank. [K, dikte geschat]
LEEFVORMEN = {"adem_borst": ((-.30, .72, 2.00), (.80, .55, .80), .024), "adem_buik": ((.48, .74, 1.62), (.80, .65, .70), .038), "kauw": ((-1.68, .32, 2.24), (.24, .26, .30), .016)}
SPIERSTERK = 1.45          # maal de bolling van fase 8B: daar was hij met 2 tot 3,5 cm te bescheiden om te zien
ADEM = dict(in_=3.1, uit=1.9, rust=5.1)          # s: gemeten aan een rustende Afrikaanse olifant van 4 ton (Gale, SICB, een dier), 5,8 keer per minuut [O]
ADEM["sneller"] = 2.2          # volle inspanning: ongeveer 22 keer per minuut [K]
BLIK = dict(kop_z=.55, kop_x=(-.55, .30), snel=.75, oog=(.40, .26))          # rad, rad/s: binnen het bereik van nek, kop en oog uit mammoet.py
LEVEN = dict(knipper=7., kauw=.85, v_max=3.4, op=22., neer=45.)          # s tussen knipperen, kauwslagen per s, s tot inspanning stijgt en daalt [K, geen metingen gevonden]
