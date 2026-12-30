"""Kleine hulpen voor scripts die in Unreal draaien: eigenschappen zetten, stil mislukt opslaan opmerken, toetsen bijhouden, stoffen in code bouwen."""
import json, time
import unreal
ML = unreal.MaterialEditingLibrary; EL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; NIET, UITSLAG = [], []


def eis(naam, goed, extra=""): UITSLAG.append(dict(toets=naam, goed=bool(goed), waarde=str(extra))); print(("GOED  " if goed else "FOUT  ") + naam + f"  ({extra})")


def zet(o, **k):
    for n, w in k.items(): o.set_editor_property(n, w)
    return o


def bewaar(a):
    if not EL.save_loaded_asset(a, False): NIET.append(a.get_name())


def lees(bestand, doel, naam):
    t = zet(unreal.AssetImportTask(), filename=str(bestand), destination_path=doel, destination_name=naam, replace_existing=True, automated=True, save=False); AT.import_asset_tasks([t]); a = EL.load_asset(f"{doel}/{naam}")
    if a is None: raise RuntimeError(f"Import mislukt: {bestand}")
    return a


def schrijf_toets(pad, t0): eis("alles opgeslagen", not NIET, ", ".join(NIET)); pad.write_text(json.dumps(dict(unreal=unreal.SystemLibrary.get_engine_version(), seconden=round(time.time() - t0, 1), uitslag=UITSLAG), indent=1, ensure_ascii=False), encoding="utf8"); print("KLAAR", round(time.time() - t0), "s")


class Stof:
    """Materiaal in code. Een ingang is een knoop of (knoop, uitgang)."""
    def __init__(s, pad, **eigen):
        doel, naam = pad.rsplit("/", 1); s.m = EL.load_asset(pad) if EL.does_asset_exist(pad) else AT.create_asset(naam, doel, unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(s.m); zet(s.m, **eigen); s.y = 0
    def k(s, soort, _in=None, **e):
        s.y += 90; n = zet(ML.create_material_expression(s.m, getattr(unreal, "MaterialExpression" + soort), -1400 + (s.y // 1800) * 260, s.y % 1800), **e)
        for i, q in (_in or {}).items(): s.l(q, n, i)
        return n
    def l(s, a, b, i):
        a, au = a if isinstance(a, tuple) else (a, ""); namen = [str(x) for x in ML.get_material_expression_input_names(b)]; kaal = lambda t: t.lower().replace(" ", ""); wie = [i] + [n for n in namen if kaal(n) == kaal(i)] + [n for n in namen if i and kaal(i) in kaal(n)] + ([""] + namen if len(namen) == 1 else [])
        if not any(ML.connect_material_expressions(a, q, b, j) for j in wie for q in ([au] if au else ["", "XYZ", "RGB"])): raise RuntimeError(f"Verbinding mislukt: {a.get_name()}.{au} -> {b.get_name()}.{i}; ingangen {namen}")
    def uit(s, prop, a):
        a, au = a if isinstance(a, tuple) else (a, "")
        if not ML.connect_material_property(a, au, prop): raise RuntimeError(f"Uitgang mislukt: {a.get_name()}.{au} -> {prop}")
    def getal(s, naam, w): return s.k("ScalarParameter", parameter_name=naam, default_value=w)
    def tint(s, naam, w): return s.k("VectorParameter", parameter_name=naam, default_value=unreal.LinearColor(*w, 1))
    def vast(s, w): return s.k("Constant", r=w)
    def maal(s, *q):
        a = q[0]
        for b in q[1:]: a = s.k("Multiply", dict(A=a, B=b))
        return a
    def plus(s, a, b): return s.k("Add", dict(A=a, B=b))
    def lerp(s, a, b, f): return s.k("LinearInterpolate", dict(A=a, B=b, Alpha=f))
    def macht(s, a, b): return s.k("Power", {"Base": a, "Exp": b})
    def klem(s, a): return s.k("Saturate", {"": a})
    def kaart(s, naam, t, uv=None, soort=None): return s.k("TextureSampleParameter2D", dict(UVs=uv) if uv else None, parameter_name=naam, texture=t, sampler_type=soort or unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    def eigen(s, code, uitsoort, **ing):
        n = s.k("Custom", code=code, output_type=getattr(unreal.CustomMaterialOutputType, "CMOT_" + uitsoort), inputs=[zet(unreal.CustomInput(), input_name=i) for i in ing])
        for i, q in ing.items(): s.l(q, n, i)
        return n
    def klaar(s, *gebruik):
        for g in gebruik: ML.set_material_usage(s.m, getattr(unreal.MaterialUsage, "MATUSAGE_" + g))
        ML.recompile_material(s.m); bewaar(s.m); return s.m


def variant(pad, ouder, kaarten={}, getallen={}, tinten={}, **eigen):
    doel, naam = pad.rsplit("/", 1); m = EL.load_asset(pad) if EL.does_asset_exist(pad) else AT.create_asset(naam, doel, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, ouder)
    for k, w in kaarten.items(): ML.set_material_instance_texture_parameter_value(m, k, w)
    for k, w in getallen.items(): ML.set_material_instance_scalar_parameter_value(m, k, w)
    for k, w in tinten.items(): ML.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(*w, 1))
    zet(m, **eigen); ML.update_material_instance(m); bewaar(m); return m
