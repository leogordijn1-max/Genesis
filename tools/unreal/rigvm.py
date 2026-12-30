"""Vertaalt een beperkte Python-functie naar rekenblokken van een Control Rig (RigVM). Draait binnen Unreal; er is geen C++-compiler nodig.

vertaal(bp, bron, functie, vast={"N": 20}, leden={"P": "V[]", ...}) hangt de functie achter Forwards Solve. Meer dan een functie achter elkaar mag: roep vertaler.functie(...) opnieuw aan.
Taal: f, i, b, V (vector), Q (draaiing) en arrays daarvan; + - * / vergelijken, and, min max abs sqrt sin cos exp en de vectorfuncties uit tools/rig/slurf_kern.py; for i in range(n); if/else; toekennen.
Elke uitdrukking krijgt eigen blokken vlak voor de toekenning, dus de volgorde is precies die van Python. Een naam die van soort wisselt krijgt per soort een eigen variabele. Arrays van getallen zijn dubbel precies: schrijven naar een array van floats gaat in 5.9 zonder melding verloren.
"""
import ast
import unreal

PAD = {"f": "float", "i": "int32", "b": "bool", "V": "/Script/CoreUObject.Vector", "Q": "/Script/CoreUObject.Quat", "T": "/Script/CoreUObject.Transform", "K": "/Script/ControlRig.RigElementKey"}
CPP = {"f": ("float", None), "i": ("int32", None), "b": ("bool", None), "V": ("FVector", PAD["V"]), "Q": ("FQuat", PAD["Q"]), "T": ("FTransform", PAD["T"]), "K": ("FRigElementKey", PAD["K"])}
M = "/Script/RigVM.RigVMFunction_Math"; X = "/Script/RigVM.RigVMFunction_"
# naam: (blok, invoerpinnen, soorten, uitvoersoort, uitvoerpin)
FN = dict(dot=("VectorDot", "A B", "VV", "f"), cross=("VectorCross", "A B", "VV", "V"), lengte=("VectorLength", "Value", "V", "f"), eenheid=("VectorUnit", "Value", "V", "V"), meng=("VectorLerp", "A B T", "VVf", "V"), inv=("QuaternionInverse", "Value", "Q", "Q"), draai=("QuaternionRotateVector", "Transform Vector", "QV", "V"), norm=("QuaternionUnit", "Value", "Q", "Q"),
          tussen_vec=("QuaternionFromTwoVectors", "A B", "VV", "Q"), klem=("FloatClamp", "Value Minimum Maximum", "fff", "f"), sqrt=("FloatSqrt", "Value", "f", "f"), sin=("FloatSin", "Value", "f", "f"), cos=("FloatCos", "Value", "f", "f"), exp=("FloatExponential", "Value", "f", "f"), acos=("FloatAcos", "Value", "f", "f"), V=("VectorMake", "X Y Z", "fff", "V"), Q=("QuaternionMake", "X Y Z W", "ffff", "Q"))


def getal(x, s): return str(int(x)) if s == "i" else (("True" if x else "False") if s == "b" else f"{x:.9f}")


class Vertaler:
    def __init__(s, bp, vast=None, leden=None, grafiek=None):
        s.bp, s.vast, s.leden, s.var = bp, dict(vast or {}), {}, set(); s.c = bp.get_controller_by_name("RigVMModel") or bp.get_controller(); s.n = s.x = 0; s.uit = None; s.lus = {}
        for k, v in (leden or {}).items(): s.lid(k, v)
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
        if naam in s.vast: v = s.vast[naam]; return ("i" if isinstance(v, int) else "f", v)
        if naam in s.lus: return ("i", s.lus[naam])
        v = s.nu.get(naam, naam); k = ("lees", v)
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
        if isinstance(e, ast.Attribute): a = s.u(e.value); return ("f", f"{a[1]}.{e.attr.upper()}")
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
        b, p, so, uit = FN[f]; return (uit, s.reken(M + b, p.split(), [s.naar(q, w) for q, w in zip(a, so)]))
    eigen = {}
    # ---- opdrachten
    def blokken(s, B):
        for r in B: s.regel, s.cache = r.lineno, {}; s.opdracht(r)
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
            a = s.u(r.iter.args[0]); a = ("i", max(a[1], 0)) if not isinstance(a[1], str) else ("i", s.reken(M + "IntMax", ["A", "B"], [a, ("i", 0)])); n = s.blok(X + "ForLoopCount"); s.leg(a, n + ".Count"); s.keten(n, "ExecutePin", "ExecutePin"); oud = s.lus.get(r.target.id); s.lus[r.target.id] = n + ".Index"; s.blokken(r.body); s.uit = n + ".Completed"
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
        f = next(q for q in ast.parse(bron).body if isinstance(q, ast.FunctionDef) and q.name == naam); s.nu = {}; s.blokken(f.body); return s.n
    def begin(s): n = s.blok("/Script/ControlRig.RigUnit_BeginExecution"); s.uit = n + ".ExecuteContext"
