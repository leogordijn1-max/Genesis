"""Overstappen tussen IK en FK zonder sprong. In Blender: open dit script in de teksteditor en voer het uit; daarna staat in het paneel N > Genesis een knop per poot en voor de slurf.

De nieuwe besturing krijgt eerst precies de houding die het dier nu heeft, daarna pas gaat de schakelaar om.
"""
import bpy, numpy as np
from mathutils import Matrix


def leg(r, bot, M):
    """Zet een stuurbot op een wereldstand (in skeletruimte) en werk bij, zodat het volgende bot op de nieuwe ouder rekent."""
    r.pose.bones[bot].matrix = M; bpy.context.view_layer.update()


def poot(r, s, naar_fk, namen):
    """s = 'voor_L'; namen = (boven, onder, voet, tenen) zonder kant."""
    k = s[-1]; B = [f"{n}_{k}" for n in namen]; v = r.pose.bones[f"st_voet_{s}"]; B0 = r.pose.bones[f"st_blad_{k}"].matrix.copy() if s.startswith("voor") else None; M = [r.pose.bones[b].matrix.copy() for b in B]
    if naar_fk:
        for b, m in zip(B, M): leg(r, f"st_fk_{b}", m)
        v["fk"] = 1.
    else:          # voet neerzetten waar hij is, rol en hand op nul, knie of elleboog via het richtpunt
        v["rol"] = 0.; h, t = r.pose.bones[f"st_hand_{s}"], r.pose.bones[f"st_tenen_{s}"]
        for q in (h, t): q.matrix_basis = Matrix()
        bpy.context.view_layer.update(); leg(r, v.name, M[2] @ h.matrix.inverted() @ v.matrix); leg(r, h.name, M[2]); leg(r, t.name, M[3])
        if B0 is not None: leg(r, f"st_blad_{k}", B0)          # het schouderblad draait vanzelf met de voet mee en moet hier blijven staan
        p = r.pose.bones[f"st_pool_{s}"]; b0 = r.data.bones[B[1]].matrix_local; m = p.matrix.copy(); m.translation = M[1] @ (b0.inverted() @ p.bone.matrix_local.translation); leg(r, p.name, m); v["fk"] = 0.; r.update_tag(); bpy.context.view_layer.update(); h0, as_ = M[0].translation, (M[2].translation - M[0].translation).normalized(); plat = lambda x: (x - h0) - as_ * (x - h0).dot(as_)
        for _ in range(6):          # richtpunt om de as schouder-pols draaien tot elleboog of knie in hetzelfde vlak ligt
            a, b = plat(r.pose.bones[B[1]].matrix.translation), plat(M[1].translation); hoek = np.arctan2(a.cross(b).dot(as_), a.dot(b)); m = p.matrix.copy(); m.translation = h0 + Matrix.Rotation(hoek, 3, as_) @ (m.translation - h0); leg(r, p.name, m)
    r.update_tag(); bpy.context.view_layer.update()


def slurf(r, naar_ik, segs, stuks=6):
    """Kromme op de huidige slurf leggen (kleinste kwadraten), of de FK-stukken op de huidige kromme."""
    M = [r.pose.bones[b].matrix.copy() for b in segs]; h = r.pose.bones["st_slurf"]
    if naar_ik:
        from besturing import basis
        X = np.array([m.translation for m in M] + [r.pose.bones[segs[-1]].tail]); X0 = np.array([r.data.bones[b].head_local for b in segs] + [r.data.bones[segs[-1]].tail_local]); B = basis(len(X), stuks + 1); K = r.pose.bones["st_kop"]; T = np.array(K.matrix @ K.bone.matrix_local.inverted()); C0 = np.linalg.lstsq(B, X0, rcond=None)[0]; C = C0 @ T[:3, :3].T + T[:3, 3]; doel = X - X0 @ T[:3, :3].T - T[:3, 3]; D = np.zeros_like(C); D[1:] = np.linalg.lstsq(B[:, 1:], doel, rcond=None)[0]
        for i in range(1, stuks + 1): p = r.pose.bones[f"st_slurf_ik_{i}"]; m = K.matrix @ K.bone.matrix_local.inverted() @ p.bone.matrix_local; m.translation = (C + D)[i]; leg(r, p.name, m)
        h["ik"] = 1.
    else: h["ik"] = 0.
    r.update_tag(); bpy.context.view_layer.update()


class GENESIS_OT_wissel(bpy.types.Operator):
    bl_idname = "genesis.wissel"; bl_label = "Wissel IK en FK"; bl_options = {"REGISTER", "UNDO"}; bl_description = "Neemt de huidige houding over in de andere besturing, zonder sprong"
    deel: bpy.props.StringProperty()
    def execute(s, c): r = c.object; v = r.pose.bones[f"st_voet_{s.deel}"]; poot(r, s.deel, v["fk"] < .5, r["genesis_" + s.deel[:-2]].split(",")); return {"FINISHED"}


class GENESIS_PT_rig(bpy.types.Panel):
    bl_label = "Genesis-rig"; bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "Genesis"
    @classmethod
    def poll(k, c): return c.object and c.object.type == "ARMATURE" and "genesis_voor" in c.object
    def draw(s, c):
        r = c.object
        for w in ("voor", "achter"):
            for k in "LR": v = r.pose.bones[f"st_voet_{w}_{k}"]; q = s.layout.row(align=True); q.operator("genesis.wissel", text=f"{w} {k}: nu {'FK' if v['fk'] > .5 else 'IK'}").deel = f"{w}_{k}"; q.prop(v, '["rol"]', text="rol")
        v = r.pose.bones["st_slurf"]; k = s.layout.column(align=True); [k.prop(v, f'["{e}"]', text=e) for e in ("ik", "krul", "krul_punt", "zwaai", "draai", "rek")]; s.layout.prop(r.pose.bones["st_blik"], '["knipper"]', text="knipper", slider=True)


def register(): [bpy.utils.register_class(k) for k in (GENESIS_OT_wissel, GENESIS_PT_rig)]
if __name__ == "__main__": register()
