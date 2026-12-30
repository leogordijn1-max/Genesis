"""Unreal-stoffen voor een dier uit Blender: huid met doorschijning en ondervacht, hoornvlies, vacht, hemelkoepel en de AgX-kleurweergave van Blender."""
import unreal
from unreal_hulp import EL, AT, ML, MP, zet, bewaar, lees, eis, Stof, variant

ST = unreal.MaterialSamplerType; SM = unreal.MaterialShadingModel; BM = unreal.BlendMode; TC = unreal.TextureCompressionSettings


def kaart(bron, doel, naam, soort):
    t = lees(bron / f"{naam}.png", doel, naam); zet(t, srgb=soort == "kleur", compression_settings={"kleur": TC.TC_BC7, "normaal": TC.TC_NORMALMAP, "orm": TC.TC_MASKS}[soort], flip_green_channel=False, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD, max_texture_size=0); bewaar(t); return t


def profiel(pad, afstand_cm, kleur, albedo):
    doel, naam = pad.rsplit("/", 1); a = EL.load_asset(pad) if EL.does_asset_exist(pad) else AT.create_asset(naam, doel, unreal.SubsurfaceProfile, unreal.SubsurfaceProfileFactory()); s = a.get_editor_property("settings"); L = lambda c: unreal.LinearColor(*c, 1); zet(s, mean_free_path_color=L(kleur), mean_free_path_distance=afstand_cm, surface_albedo=L(albedo), world_unit_scale=.1); a.set_editor_property("settings", s); bewaar(a); return a


def dierhuid(pad, T, ssp):
    """Basis voor huid, ivoor, nagels en oogbol. Hoekpuntkleur R = hemellicht onder de vacht, G = vachtdichtheid."""
    s = Stof(pad, shading_model=SM.MSM_SUBSURFACE_PROFILE, subsurface_profile=ssp); K = s.kaart("kleur", T["kleur"]); N = s.kaart("normaal", T["normaal"], soort=ST.SAMPLERTYPE_NORMAL); O = s.kaart("orm", T["orm"], soort=ST.SAMPLERTYPE_MASKS); V = s.k("VertexColor"); uv = s.k("TextureCoordinate"); mu = s.maal(uv, s.getal("microherhaling", 60.)); M = s.kaart("micro", T["micro"], mu, ST.SAMPLERTYPE_NORMAL)
    vacht = s.maal(s.klem(s.maal(s.plus((V, "G"), s.getal("ondervacht_vanaf", -.45)), s.vast(2.5))), s.getal("ondervacht", 0.)); k = s.lerp(s.maal((K, "RGB"), s.tint("tint", (1, 1, 1))), s.tint("ondervachtkleur", (.040, .025, .014)), vacht); licht = s.lerp(s.vast(1.), (V, "R"), s.getal("vachtschaduw", 0.)); s.uit(MP.MP_BASE_COLOR, s.maal(k, s.lerp(s.vast(1.), licht, s.getal("schaduw_in_kleur", .5))))
    n = s.eigen("return normalize(float3(N.xy + M.xy * S, N.z));", "FLOAT3", N=(N, "RGB"), M=(M, "RGB"), S=s.getal("microsterkte", 0.)); s.uit(MP.MP_NORMAL, n); s.uit(MP.MP_ROUGHNESS, s.klem(s.lerp(s.plus(s.maal((O, "G"), s.getal("ruwheid", 1.)), s.getal("ruwheid_erbij", 0.)), s.vast(.9), vacht))); s.uit(MP.MP_SPECULAR, s.lerp(s.getal("glans", .36), s.vast(.1), vacht)); s.uit(MP.MP_AMBIENT_OCCLUSION, s.maal((O, "R"), licht)); s.uit(MP.MP_OPACITY, s.klem(s.maal((O, "B"), s.getal("doorschijning", 3.)))); return s.klaar("NANITE", "SKELETAL_MESH", "MORPH_TARGETS")


def effen(pad):
    """Natte vliezen en wimpers: een kleur, met een gladde waterlaag."""
    s = Stof(pad, shading_model=SM.MSM_CLEAR_COAT); w = s.k("WorldPosition"); r = s.k("Noise", dict(Position=w), scale=1.3, levels=4, output_min=0., output_max=1.); s.uit(MP.MP_BASE_COLOR, s.lerp(s.tint("kleur", (.08, .04, .03)), s.tint("kleur2", (.03, .019, .016)), r)); s.uit(MP.MP_ROUGHNESS, s.getal("ruwheid", .3)); s.uit(MP.MP_SPECULAR, s.getal("glans", .4)); s.uit(MP.MP_CUSTOM_DATA0, s.getal("nat", .8)); s.uit(MP.MP_CUSTOM_DATA1, s.getal("natruw", .06)); return s.klaar("NANITE", "SKELETAL_MESH", "MORPH_TARGETS")


def vocht(pad):
    """Hoornvlies en traanfilm: doorzichtig met volle spiegeling, zonder eigen kleur."""
    s = Stof(pad, shading_model=SM.MSM_THIN_TRANSLUCENT, blend_mode=BM.BLEND_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING, two_sided=False); s.uit(MP.MP_BASE_COLOR, s.k("Constant3Vector", constant=unreal.LinearColor(0, 0, 0, 1))); s.uit(MP.MP_ROUGHNESS, s.getal("ruwheid", .03)); s.uit(MP.MP_SPECULAR, s.getal("glans", .32)); s.uit(MP.MP_OPACITY, s.getal("dekking", .0)); s.k("ThinTranslucentMaterialOutput", {"TransmittanceColor": s.k("Constant3Vector", constant=unreal.LinearColor(1, 1, 1, 1))}); return s.klaar("SKELETAL_MESH", "MORPH_TARGETS")


def vacht(pad):
    """Kleur en hemellicht komen per haarpunt uit Blender. Unreal rekent uit de kleur dezelfde lichtopname terug als Cycles gebruikte."""
    s = Stof(pad, shading_model=SM.MSM_HAIR); h = s.k("HairAttributes"); toe = s.plus(s.maal((h, "Seed"), s.getal("kleurspreiding", .25)), s.k("OneMinus", {"": s.maal(s.getal("kleurspreiding", .25), s.vast(.5))})); ao = s.lerp(s.vast(1.), s.macht((h, "AO"), s.getal("diepte_macht", 1.)), s.getal("diepte", 1.))
    k = s.maal(s.macht((h, "BaseColor"), s.getal("kleurdiepte", 1.)), toe, s.tint("tint", (1, 1, 1)), s.getal("helderheid", 1.), ao); s.uit(MP.MP_BASE_COLOR, s.klem(k)); s.uit(MP.MP_ROUGHNESS, s.klem(s.plus(s.getal("ruwheid", .38), s.maal((h, "Seed"), s.getal("ruwspreiding", .10))))); s.uit(MP.MP_SPECULAR, s.maal(s.getal("glans", .5), ao)); s.uit(MP.MP_METALLIC, s.getal("strooiing", .6)); s.uit(MP.MP_AMBIENT_OCCLUSION, ao); s.uit(MP.MP_EMISSIVE_COLOR, s.vast(0.)); return s.klaar("HAIR_STRANDS")


def schil(pad):
    """Een laag van een volumetrische ondervacht: de huid iets naar buiten geschoven, met alleen de haardoorsneden zichtbaar. Dichtheid komt uit hoekpuntkleur G."""
    s = Stof(pad, blend_mode=BM.BLEND_MASKED, two_sided=False); V = s.k("VertexColor"); laag = s.getal("laag", .5); s.uit(MP.MP_WORLD_POSITION_OFFSET, s.maal(s.k("VertexNormalWS"), s.maal(laag, s.getal("hoogte", 3.), (V, "G"))))
    m = s.eigen("""float2 p = (UV + float2(.0009, .0021) * H * H) * Cellen; float2 q = floor(p); float2 r = frac(sin(float2(dot(q, float2(127.1, 311.7)), dot(q, float2(269.5, 183.3)))) * 43758.5453); float2 c = .5 + (r - .5) * .5; float lang = .45 + .55 * frac(r.x * 7.31 + r.y * 3.7);
float d = length(frac(p) - c); return (H < lang * D && d < .42 * (1 - H / max(lang, .01) * .8)) ? 1 : 0;""", "FLOAT1", UV=s.k("TextureCoordinate"), H=laag, D=s.klem(s.maal((V, "G"), s.vast(1.4))), Cellen=s.getal("cellen", 1400.)); s.uit(MP.MP_OPACITY_MASK, m); licht = s.lerp(s.vast(.25), s.vast(1.), laag); s.uit(MP.MP_BASE_COLOR, s.maal(s.tint("kleur", (.085, .055, .032)), licht, s.lerp(s.vast(.35), s.vast(1.), (V, "R")))); s.uit(MP.MP_ROUGHNESS, s.vast(.85)); s.uit(MP.MP_SPECULAR, s.vast(.08)); return s.klaar("NANITE")


def haarkaart(pad, t):
    """Haarkaart met het haarmodel van Unreal: de normaal is hier de richting van het haar."""
    s = Stof(pad, shading_model=SM.MSM_HAIR, blend_mode=BM.BLEND_MASKED, two_sided=True, opacity_mask_clip_value=.33); K = s.kaart("lokken", t, soort=ST.SAMPLERTYPE_LINEAR_COLOR); V = s.k("VertexColor"); s.uit(MP.MP_OPACITY_MASK, (K, "A")); s.uit(MP.MP_BASE_COLOR, s.klem(s.maal(V, V, s.lerp(s.vast(.6), s.vast(1.4), (K, "R")), s.lerp(s.vast(.45), s.vast(1.), (K, "G")), s.tint("tint", (1, 1, 1)), s.getal("helderheid", 1.)))); s.uit(MP.MP_ROUGHNESS, s.vast(.45)); s.uit(MP.MP_SPECULAR, s.getal("glans", .15)); s.uit(MP.MP_METALLIC, s.vast(.6)); s.uit(MP.MP_NORMAL, s.eigen("return float3(0, 1, 0);", "FLOAT3", A=(K, "R"))); return s.klaar("NANITE")


AGX = """
float3 c = max(SceneTextureLookup(GetDefaultSceneTextureUV(Parameters, 14), 14, false).rgb, 0) * Belichting;
float3x3 A = float3x3(0.842479062253094, 0.0784335999999992, 0.0792237451477643, 0.0423282422610123, 0.878468636469772, 0.0791661274605434, 0.0423756549057051, 0.0784336, 0.879142973793104);
c = mul(A, c); c = clamp(log2(max(c, 1e-10)), -12.47393, 4.026069); c = (c + 12.47393) / (4.026069 + 12.47393); float3 x2 = c * c; float3 x4 = x2 * x2;
c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + 0.4298 * x2 + 0.1191 * c - 0.00232;
float luma = dot(c, float3(0.2126, 0.7152, 0.0722)); c = pow(max(c, 0), Contrast); c = luma + Verzadiging * (c - luma);
float3x3 B = float3x3(1.19687900512017, -0.0980208811401368, -0.0990297440797205, -0.0528968517574562, 1.15190312990417, -0.0989611768448433, -0.0529716355144438, -0.0980434501171241, 1.15107367264116);
c = saturate(mul(B, c)); float r = frac(sin(dot(Parameters.SvPosition.xy, float2(12.9898, 78.233))) * 43758.5453); return saturate(c + (r - .5) / 255.);
"""


def agx(pad):
    """Vervangt de tonemapper. Uitgang is al weergavewaarde (sRGB), net als AgX Base in Blender. Zo zijn beide beelden met dezelfde kleurweergave te vergelijken."""
    s = Stof(pad, material_domain=unreal.MaterialDomain.MD_POST_PROCESS, blendable_location=unreal.BlendableLocation.BL_REPLACING_TONEMAPPER); ref = s.k("SceneTexture", scene_texture_id=unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0); n = s.eigen(AGX, "FLOAT3", Belichting=s.getal("belichting", 1.), Contrast=s.getal("contrast", 1.), Verzadiging=s.getal("verzadiging", 1.), Anker=(ref, "Color")); s.uit(MP.MP_EMISSIVE_COLOR, n); return s.klaar()


def koepel(pad):
    """Hemel als lichtgevende koepel: egaal voor vergelijkingen, met verloop en wolken voor bewolkt winterlicht."""
    s = Stof(pad, shading_model=SM.MSM_UNLIT, two_sided=True, is_sky=True); r = s.k("Normalize", {"VectorInput": s.k("CameraVectorWS")}); n = s.eigen("""
float3 d = -R; float h = saturate(d.z); float3 basis = lerp(Horizon.rgb, Top.rgb, pow(h, .55)); if (d.z < 0) basis = lerp(Horizon.rgb, Grond.rgb, saturate(-d.z * 6)); if (Wolken <= 0) return basis;
float2 p = d.xy / (max(d.z, 0) + .18) * 1.1; float f = 0, a = .5; for (int i = 0; i < 6; i++) { float2 q = floor(p), w = frac(p); w = w * w * (3 - 2 * w); float4 k = frac(sin(float4(dot(q, float2(127.1, 311.7)), dot(q + float2(1, 0), float2(127.1, 311.7)), dot(q + float2(0, 1), float2(127.1, 311.7)), dot(q + 1, float2(127.1, 311.7)))) * 43758.5453); f += a * lerp(lerp(k.x, k.y, w.x), lerp(k.z, k.w, w.x), w.y); a *= .5; p = p * 2.03 + 17.3; }
return basis * lerp(1, .55 + f * .95, Wolken * smoothstep(-.02, .25, d.z));""", "FLOAT3", R=r, Top=s.tint("top", (.5, .6, .74)), Horizon=s.tint("horizon", (.5, .6, .74)), Grond=s.tint("grond", (.3, .3, .3)), Wolken=s.getal("wolken", 0.)); s.uit(MP.MP_EMISSIVE_COLOR, n); return s.klaar()


def grond(pad, T):
    s = Stof(pad); w = s.k("WorldPosition"); f = s.k("Noise", dict(Position=w), scale=.018, levels=5, output_min=-1., output_max=1.); g = s.k("Noise", dict(Position=w), scale=.6, levels=4, output_min=-1., output_max=1.); v = s.plus(s.maal(f, s.getal("vlekken", 0.)), s.maal(g, s.getal("korrel", 0.))); s.uit(MP.MP_BASE_COLOR, s.klem(s.maal(s.tint("kleur", (.32, .31, .30)), s.plus(s.vast(1.), v)))); s.uit(MP.MP_ROUGHNESS, s.getal("ruwheid", .9)); s.uit(MP.MP_SPECULAR, s.getal("glans", .1)); mu = s.maal(s.k("ComponentMask", {"": w}, r=True, g=True), s.vast(1 / 90.)); M = s.kaart("micro", T["micro"], mu, ST.SAMPLERTYPE_NORMAL); s.uit(MP.MP_NORMAL, s.eigen("return normalize(float3(M.xy * S, 1));", "FLOAT3", M=(M, "RGB"), S=s.getal("relief", 0.))); return s.klaar("NANITE")


SOORTEN = ("kleur", "normaal", "orm")


def kaarten(bron, doel, tegels):
    T = {n: [kaart(bron, doel, f"T_{n}_{s}", s) for s in SOORTEN] for n in tegels}; eis("alle kaarten ingelezen", all(t.blueprint_get_size_x() > 0 for q in T.values() for t in q), {n: q[0].blueprint_get_size_x() for n, q in T.items()})


def stoffen(bron, doel, P, tegels):
    mi = kaart(bron, doel, "T_micro", "normaal"); T = {n: {s: EL.load_asset(f"{doel}/T_{n}_{s}") for s in SOORTEN} for n in tegels}; eerste = {**T[tegels[0]], "micro": mi}
    sh = profiel(f"{doel}/SSP_huid", .35, (1, .38, .22), (.55, .38, .30)); si = profiel(f"{doel}/SSP_ivoor", .40, (1, .72, .42), (.75, .65, .48)); G = "/Game/Genesis/Stoffen"; mh = dierhuid(f"{G}/M_dierhuid", eerste, sh); me, mv, mw, mg, mt, mk = effen(f"{G}/M_nat"), vocht(f"{G}/M_vocht"), vacht(f"{G}/M_vacht"), grond(f"{G}/M_grond", eerste), agx(f"{G}/M_agx"), koepel(f"{G}/M_koepel")
    for n in tegels: v = {**P.get("stofwaarden", {}).get(n.split("_")[0], {}), **P.get("stofwaarden", {}).get(n, {})}; ivoor = n.startswith("tand"); variant(f"{doel}/MI_{n}", mh, {**T[n], "micro": mi}, v, P.get("tinten", {}).get(n.split("_")[0], {}), override_subsurface_profile=True, subsurface_profile=si if ivoor else sh)
    for n, k, k2, g in (("slijmvlies", (.105, .052, .042), (.050, .030, .026), dict(ruwheid=.34, nat=.5, natruw=.12)), ("bindvlies", (.082, .038, .031), (.030, .019, .016), dict(ruwheid=.30, nat=.8, natruw=.06)), ("wimpers", (.018, .012, .009), (.018, .012, .009), dict(ruwheid=.38, nat=0., glans=.5))): variant(f"{doel}/MI_{n}", me, {}, g, dict(kleur=k, kleur2=k2))
    variant(f"{doel}/MI_hoornvlies", mv, {}, dict(ruwheid=.02, glans=.14)); variant(f"{doel}/MI_traanfilm", mv, {}, dict(ruwheid=.05, glans=.07)); variant(f"{doel}/MI_vacht", mw, {}, P.get("stofwaarden", {}).get("vacht", {}), P.get("tinten", {}).get("vacht", {}))
    for n, l in P["licht"].items():          # per lichtstand een vaste hemel, grond en belichting, zodat een speler alleen hoeft te wisselen
        r = l["zonrichting"]; c = r[2] / sum(q * q for q in r) ** .5; terug = [a * (l["zon"] * z * c / 3.14159 + h) * .7 for a, z, h in zip(l["grond"], l["zonkleur"], l["hemel"])]
        variant(f"{doel}/MI_koepel_{n}", mk, {}, dict(wolken=l.get("koepel", {}).get("wolken", 0.)), dict(top=l.get("koepel", l).get("top", l["hemel"]), horizon=l.get("koepel", l).get("horizon", l["hemel"]), grond=terug)); variant(f"{doel}/MI_grond_{n}", mg, {}, {}, dict(kleur=l["grond"])); variant(f"{doel}/MI_agx_{n}", mt, {}, dict(belichting=2 ** l["belichting"]))
    if "schillen" in P: q = P["schillen"]; ms = schil(f"{G}/M_schil"); [variant(f"{doel}/MI_schil_{i}", ms, {}, dict(laag=(i + 1) / q["aantal"], hoogte=q["hoogte_cm"])) for i in range(q["aantal"])]
