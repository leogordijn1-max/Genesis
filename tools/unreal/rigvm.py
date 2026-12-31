"""Vertaalt een beperkte Python-functie naar rekenblokken van een Control Rig (RigVM). Draait binnen Unreal; er is geen C++-compiler nodig.

vertaal(bp, bron, functie, vast={"N": 20}, leden={"P": "V[]", ...}) hangt de functie achter Forwards Solve. Meer dan een functie achter elkaar mag: roep vertaler.functie(...) opnieuw aan.
Taal: f, i, b, V (vector), Q (draaiing) en arrays daarvan; + - * / vergelijken, and, min max abs sqrt sin cos exp en de vectorfuncties uit tools/rig/slurf_kern.py; for i in range(n); if/else; toekennen. Een eigen functie met alleen een return-regel wordt op de plek zelf uitgewerkt.
Elke uitdrukking krijgt eigen blokken vlak voor de toekenning, dus de volgorde is precies die van Python. Een naam die van soort wisselt krijgt per soort een eigen variabele. Arrays van getallen zijn dubbel precies: schrijven naar een array van floats gaat in 5.9 zonder melding verloren.
"""
import ast, time
import unreal

PAD = {"f": "float", "i": "int32", "b": "bool", "V": "/Script/CoreUObject.Vector", "Q": "/Script/CoreUObject.Quat", "T": "/Script/CoreUObject.Transform", "K": "/Script/ControlRig.RigElementKey"}
CPP = {"f": ("float", None), "i": ("int32", None), "b": ("bool", None), "V": ("FVector", PAD["V"]), "Q": ("FQuat", PAD["Q"]), "T": ("FTransform", PAD["T"]), "K": ("FRigElementKey", PAD["K"])}
M = "/Script/RigVM.RigVMFunction_Math"; X = "/Script/RigVM.RigVMFunction_"
# naam: (blok, invoerpinnen, soorten, uitvoersoort, uitvoerpin)
FN = dict(dot=("VectorDot", "A B", "VV", "f"), cross=("VectorCross", "A B", "VV", "V"), lengte=("VectorLength", "Value", "V", "f"), eenheid=("VectorUnit", "Value", "V", "V"), meng=("VectorLerp", "A B T", "VVf", "V"), inv=("QuaternionInverse", "Value", "Q", "Q"), draai=("QuaternionRotateVector", "Transform Vector", "QV", "V"), norm=("QuaternionUnit", "Value", "Q", "Q"),
          tussen_vec=("QuaternionFromTwoVectors", "A B", "VV", "Q"), klem=("FloatClamp", "Value Minimum Maximum", "fff", "f"), sqrt=("FloatSqrt", "Value", "f", "f"), sin=("FloatSin", "Value", "f", "f"), cos=("FloatCos", "Value", "f", "f"), exp=("FloatExponential", "Value", "f", "f"), acos=("FloatAcos", "Value", "f", "f"), macht=("FloatPow", "A B", "ff", "f"), V=("VectorMake", "X Y Z", "fff", "V"), Q=("QuaternionMake", "X Y Z W", "ffff", "Q"))


def getal(x, s): return str(int(x)) if s == "i" else (("True" if x else "False") if s == "b" else f"{x:.9f}")


class Vertaler:
    def __init__(s, bp, vast=None, leden=None, grafiek=None):
        s.bp, s.vast, s.leden, s.var = bp, dict(vast or {}), {}, set(); s.c = bp.get_controller_by_name("RigVMModel") or bp.get_controller(); s.n = s.x = 0; s.uit = None; s.lus = {}; s.hulp = {}; s.lokaal = []; s.klok = {}
        if not isinstance(bp, Droog): s.c = Klokker(s.c, s.klok)
        for k, v in (leden or {}).items(): s.lid(k, v)
        s.kosten, s.prijs, s.delen, s.fn = {}, {}, 0, ""
    # ---- delen: elke verbinding laat Unreal de hele graaf op kringen nalopen, dus een graaf van 3000 blokken kost tien minuten en vijftien van 200 een halve
    LIM = 220
    def deel(s, B):
        """Zet opdrachten in een eigen graaf met een eigen gebeurtenis en roept die hier aan."""
        s.delen += 1; naam = f"deel_{s.delen}"; i = s.c.add_invoke_entry_node(naam, s.plek(), "", False).get_node_path(); e = s.uitvoer(i); s.keten(i, e, e); oud = s.c, s.uit, s.x; s.c = Klokker(s.bp.get_controller(s.bp.add_model(naam, False, False)), s.klok); s.x = 0; n = s.blok(X + "UserDefinedEvent"); assert s.c.set_pin_default_value(n + ".EventName", naam, True, False); s.uit = n + ".ExecutePin"; s.rij(B); s.c, s.uit, s.x = oud
    def uitvoer(s, n): return "ExecuteContext" if isinstance(getattr(s.c, "_c", s.c), Droog) else next(p.get_name() for p in s.c.get_graph().find_node_by_name(n).get_pins() if "ExecuteContext" in p.get_cpp_type() or "ExecutePin" in p.get_cpp_type())
    def prijs_van(s, B): return sum(s.prijs.get((s.fn, r.lineno, r.col_offset), 0) for r in B)
    # ---- variabelen
    def lid(s, naam, soort, waarde="", publiek=True):
        if naam in s.leden: return
        if naam.lower() in (k.lower() for k in s.leden): raise NameError(f"{naam}: Unreal ziet geen verschil tussen hoofd- en kleine letters")
        p = "double" if soort == "f[]" else PAD[soort.removesuffix("[]")]; p = f"TArray<{p}>" if soort.endswith("[]") else p; r = s.bp.add_member_variable(naam, p, publiek, False, waarde)
        if str(r) in ("", "None"): raise RuntimeError(f"variabele {naam} {p}")
        s.leden[naam] = soort
    def plek(s): s.x += 1; return unreal.Vector2D(260 * (s.x % 60), 170 * (s.x // 60))
    def blok(s, pad, methode="Execute"): n = s.c.add_unit_node_from_struct_path(pad, methode, s.plek(), "", False); assert n, pad; s.n += 1; return n.get_node_path()
    def sjabloon(s, t): n = s.c.add_template_node(t, s.plek(), "", False); assert n, t; s.n += 1; return n.get_node_path()
    def variabele(s, naam, lees):
        so = s.leden[naam]; c, o = CPP[so.removesuffix("[]")]; c = "double" if so == "f[]" else c; c = f"TArray<{c}>" if so.endswith("[]") else c; n = s.c.add_variable_node_from_object_path(naam, c, o or "", lees, "", s.plek(), "", False); assert n, naam; s.n += 1; return n.get_node_path()
    def leg(s, w, pin):          # w = (soort, pin) of (soort, getal)
        so, v = w
        if isinstance(v, str): r = s.c.add_link(v, pin, False)
        else: r = s.c.set_pin_default_value(pin, getal(v, so), True, False)
        if not r: raise RuntimeError(f"leggen mislukt {w} -> {pin}")
    def keten(s, n, inn="ExecuteContext", uit="ExecuteContext"):
        if s.uit: assert s.c.add_link(s.uit, f"{n}.{inn}", False), (s.uit, n)
        s.uit = f"{n}.{uit}"
    # ---- uitdrukkingen
    def reken(s, pad, pins, args, uit="Result"):
        k = (pad, tuple(args))
        if k in s.cache: return s.cache[k]
        n = s.blok(pad); [s.leg(a, f"{n}.{p}") for a, p in zip(args, pins)]; s.cache[k] = f"{n}.{uit}"; return s.cache[k]
    def naar(s, w, so):
        if w[0] == so: return w
        if w[0] == "i" and so == "f": return ("f", float(w[1])) if not isinstance(w[1], str) else ("f", s.reken(M + "IntToFloat", ["Value"], [w]))
        raise TypeError(f"{w} is geen {so}, regel {s.regel}")
    def lees(s, naam):
        if s.lokaal and naam in s.lokaal[-1]: return s.lokaal[-1][naam]
        if naam in s.vast: v = s.vast[naam]; return ("i" if isinstance(v, int) else "f", v)
        if naam in s.lus and not s.lus[naam].startswith("lus_"): return ("i", s.lus[naam])
        v = s.lus.get(naam) or s.nu.get(naam, naam); k = ("lees", v)
        if v not in s.leden: raise NameError(f"{naam}, regel {s.regel}")
        if k not in s.cache: s.cache[k] = s.variabele(v, True) + ".Value"
        return (s.leden[v], s.cache[k])
    def u(s, e):
        if isinstance(e, ast.Constant): return ("i" if isinstance(e.value, int) else "f", e.value)
        if isinstance(e, ast.Name): return s.lees(e.id)
        if isinstance(e, ast.UnaryOp):
            a = s.u(e.operand)
            if not isinstance(a[1], str): return (a[0], -a[1])
            return (a[0], s.reken(M + "FloatNegate", ["Value"], [a])) if a[0] == "f" else (a[0], s.reken(M + "VectorNegate", ["Value"], [a]))
        if isinstance(e, ast.Attribute):
            a = s.u(e.value)
            if a[0] != "Q": return ("f", f"{a[1]}.{e.attr.upper()}")
            k = ("deel", a, e.attr)          # een draaiing heeft geen losse pinnen; het inproduct met een eenheidsdraaiing geeft hetzelfde getal
            if k not in s.cache: n = s.blok(M + "QuaternionDot"); s.leg(a, n + ".A"); assert s.c.set_pin_default_value(n + ".B", "(X=%d,Y=%d,Z=%d,W=%d)" % tuple(int(e.attr == q) for q in "xyzw"), True, False); s.cache[k] = n + ".Result"
            return ("f", s.cache[k])
        if isinstance(e, ast.Subscript):
            a, i = s.u(e.value), s.u(e.slice); k = ("[]", a, i)
            if k not in s.cache: n = s.sjabloon("DISPATCH_RigVMDispatch_ArrayGetAtIndex(in Array,in Index,out Element)"); s.leg(a, n + ".Array"); s.leg(i, n + ".Index"); s.cache[k] = n + ".Element"
            return (a[0][:-2], s.cache[k])
        if isinstance(e, ast.BinOp):
            a, b, o = s.u(e.left), s.u(e.right), type(e.op).__name__
            if not isinstance(a[1], str) and not isinstance(b[1], str): v = {"Add": lambda x, y: x + y, "Sub": lambda x, y: x - y, "Mult": lambda x, y: x * y, "Div": lambda x, y: x / y}[o](a[1], b[1]); return ("i" if isinstance(v, int) else "f", v)
            if a[0] == "V": return ("V", s.reken(M + "VectorScale", ["Value", "Factor"], [a, s.naar(b, "f")])) if o == "Mult" else ("V", s.reken(M + {"Add": "VectorAdd", "Sub": "VectorSub"}[o], ["A", "B"], [a, b]))
            if a[0] == "Q": return ("Q", s.reken(M + "QuaternionMul", ["A", "B"], [a, b]))
            if a[0] == b[0] == "i" and o != "Div": return ("i", s.reken(M + {"Add": "IntAdd", "Sub": "IntSub", "Mult": "IntMul", "Mod": "IntMod"}[o], ["A", "B"], [a, b]))
            return ("f", s.reken(M + {"Add": "FloatAdd", "Sub": "FloatSub", "Mult": "FloatMul", "Div": "FloatDiv"}[o], ["A", "B"], [s.naar(a, "f"), s.naar(b, "f")]))
        if isinstance(e, ast.Compare):
            a, b, o = s.u(e.left), s.u(e.comparators[0]), type(e.ops[0]).__name__; so = "f" if "f" in (a[0], b[0]) else "i"; return ("b", s.reken(M + {"f": "Float", "i": "Int"}[so] + {"Lt": "Less", "Gt": "Greater", "GtE": "GreaterEqual", "LtE": "LessEqual", "Eq": "Equals"}[o], ["A", "B"], [s.naar(a, so), s.naar(b, so)]))
        if isinstance(e, ast.BoolOp): a = s.u(e.values[0]); n = "Bool" + {"And": "And", "Or": "Or"}[type(e.op).__name__]; [a := ("b", s.reken(M + n, ["A", "B"], [a, s.u(q)])) for q in e.values[1:]]; return a
        if isinstance(e, ast.Call): return s.roep(e.func.id, [s.u(a) for a in e.args])
        raise SyntaxError(f"{ast.dump(e)[:80]} regel {s.regel}")
    def roep(s, f, a):
        if f in ("min", "max"): so = "f" if any(q[0] == "f" for q in a) else "i"; return (so, s.reken(M + {"f": "Float", "i": "Int"}[so] + f.capitalize(), ["A", "B"], [s.naar(q, so) for q in a]))
        if f == "abs": return ("f", s.reken(M + "FloatAbs", ["Value"], a))
        if f == "as_hoek": h = s.roep("lengte", a); return ("Q", s.reken(M + "QuaternionFromAxisAndAngle", ["Axis", "Angle"], [s.roep("eenheid", a), h]))
        if f == "zacht":
            x, lo, hi = (s.naar(q, "f") for q in a); R = lambda o, p, q: ("f", s.reken(M + "Float" + o, ["A", "B"], [p, q])); br = ("f", hi[1] - lo[1]) if not isinstance(lo[1], str) and not isinstance(hi[1], str) else R("Sub", hi, lo); t = s.roep("klem", [R("Div", R("Sub", x, lo), br), ("f", 0.), ("f", 1.)]); return R("Mul", R("Mul", t, t), R("Sub", ("f", 3.), R("Mul", t, ("f", 2.))))
        if f == "kies":
            so = "V" if a[1][0] == "V" else ("Q" if a[1][0] == "Q" else "f"); c, o = CPP[so]; n = s.c.add_if_node(c, o or "", s.plek(), "", False).get_node_path(); s.n += 1; s.leg(a[0], n + ".Condition"); s.leg(s.naar(a[1], so), n + ".True"); s.leg(s.naar(a[2], so), n + ".False"); return (so, n + ".Result")
        if f in s.eigen: return s.eigen[f](s, a)
        if f in s.hulp:          # functie van een regel: uitwerken op de plek zelf, met de argumenten als namen
            h = s.hulp[f]; s.lokaal.append(dict(zip((q.arg for q in h.args.args), a)))
            try: return s.u(h.body[0].value)
            finally: s.lokaal.pop()
        b, p, so, uit = FN[f]; return (uit, s.reken(M + b, p.split(), [s.naar(q, w) for q, w in zip(a, so)]))
    eigen = {}
    # ---- opdrachten
    def blokken(s, B):
        if s.prijs_van(B) <= s.LIM: return s.rij(B)
        groep = []
        for r in [*B, None]:
            p = s.prijs_van([r]) if r else 0
            if groep and (r is None or s.prijs_van(groep) + p > s.LIM): s.deel(groep); groep = []
            if r and p > s.LIM and isinstance(r, (ast.For, ast.If)): s.rij([r])
            elif r: groep.append(r)
    def rij(s, B):
        for r in B: s.regel, s.cache = r.lineno, {}; n = s.n; s.opdracht(r); s.kosten[(s.fn, r.lineno, r.col_offset)] = s.n - n
    def opdracht(s, r):
        if isinstance(r, ast.Assign):
            w = s.u(r.value); d = r.targets[0]
            if isinstance(d, ast.Subscript):
                i = s.u(d.slice); a = s.lees(d.value.id); n = s.sjabloon("DISPATCH_RigVMDispatch_ArraySetAtIndex(io Array,in Index,in Element)"); s.leg(a, n + ".Array"); s.leg(i, n + ".Index"); s.leg(s.naar(w, a[0][:-2]), n + ".Element"); s.keten(n); return
            naam = d.id
            if naam not in s.leden:
                v = f"l_{naam}_{w[0]}"; s.lid(v, w[0], publiek=False); s.nu[naam] = v; naam = v
            n = s.variabele(naam, False); s.leg(s.naar(w, s.leden[naam]), n + ".Value"); s.keten(n)
        elif isinstance(r, ast.For):
            a = s.u(r.iter.args[0]); a = ("i", max(a[1], 0)) if not isinstance(a[1], str) else ("i", s.reken(M + "IntMax", ["A", "B"], [a, ("i", 0)])); n = s.blok(X + "ForLoopCount"); s.leg(a, n + ".Count"); s.keten(n, "ExecutePin", "ExecutePin"); oud = s.lus.get(r.target.id); s.lus[r.target.id] = n + ".Index"
            if s.prijs_van(r.body) > s.LIM: v = "lus_" + r.target.id; s.lid(v, "i", publiek=False); w = s.variabele(v, False); s.leg(("i", n + ".Index"), w + ".Value"); s.keten(w); s.lus[r.target.id] = v          # de teller moet ook in de andere grafen te lezen zijn
            s.blokken(r.body); s.uit = n + ".Completed"
            if oud: s.lus[r.target.id] = oud
            else: del s.lus[r.target.id]
        elif isinstance(r, ast.If):
            c = s.u(r.test); n = s.blok(X + "ControlFlowBranch"); s.leg(c, n + ".Condition"); s.keten(n, uit="True"); voor = dict(s.nu); s.blokken(r.body)
            if r.orelse: s.nu = {**s.nu, **voor}; s.uit = n + ".False"; s.blokken(r.orelse)
            s.uit = n + ".Completed"
        elif isinstance(r, ast.Expr) and isinstance(r.value, ast.Call): s.u(r.value)
        elif isinstance(r, (ast.Return, ast.Pass, ast.Expr)): pass
        else: raise SyntaxError(f"regel {r.lineno}: {type(r).__name__}")
    def functie(s, bron, naam):
        B = [q for q in ast.parse(bron).body if isinstance(q, ast.FunctionDef)]; s.hulp.update({q.name: q for q in B if len(q.body) == 1 and isinstance(q.body[0], ast.Return) and q.name not in FN}); f = next(q for q in B if q.name == naam); s.nu = {}; s.fn = naam; s.blokken(f.body); return s.n
    def begin(s): n = s.blok("/Script/ControlRig.RigUnit_BeginExecution"); s.uit = n + ".ExecuteContext"


class Droog:
    """Doet alsof hij een Control Rig is. Zo is een kern in een tel te controleren en zijn alle hulpvariabelen bekend voordat de echte graaf groeit (een variabele toevoegen aan een grote graaf duurt lang)."""
    def __init__(s, bp=None): s.hierarchy = getattr(bp, "hierarchy", None); s.n = 0
    def get_controller_by_name(s, n): return s
    def add_member_variable(s, naam, *a): return naam
    def _nieuw(s, *a): s.n += 1; k = s.n; return type("Knoop", (), dict(get_node_path=lambda q: f"K{k}"))()
    def get_controller(s, g=None): return s
    def add_model(s, *a): return s
    add_invoke_entry_node = add_unit_node_from_struct_path = add_template_node = add_variable_node_from_object_path = add_if_node = _nieuw
    def add_link(s, *a): return True
    set_pin_default_value = add_link


class Klokker:
    """Geeft alles door aan de graaf en telt de seconden per soort bewerking."""
    def __init__(s, c, klok): s._c, s._k = c, klok
    def __getattr__(s, n):
        f = getattr(s._c, n)
        def g(*a): t = time.perf_counter(); r = f(*a); s._k[n] = s._k.get(n, 0) + time.perf_counter() - t; return r
        return g
