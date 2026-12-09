"""3D model of the V3 valve-deck lid (CadQuery) -> STEP assembly.

Below the membrane the V2 parts are reused unchanged (build_step.py); above it every V3 part is built from
the same 2D shapes as the drawings (v3shapes.py).
    python build_step_v3.py OrganoPlate3L40_PressureLid_V3_3D.step
"""
import sys
import cadquery as cq
from shapely.ops import unary_union
import build_step as v2
from v2geom import P
from v3geom import P3, CH3, RISERS, PURGE, z3, layer_depth, m2_thickness
import v3shapes as S

OUT = sys.argv[1] if len(sys.argv) > 1 else "OrganoPlate3L40_PressureLid_V3_3D.step"
Z = z3()


def poly_solid(g, z0, t):
    """Extrude a shapely polygon (with holes) to a solid."""
    geoms = [g] if g.geom_type == "Polygon" else list(g.geoms)
    solids = []
    for p in geoms:
        p = p.simplify(0.01)
        wp = cq.Workplane("XY").workplane(offset=z0).polyline(list(p.exterior.coords)[:-1]).close().extrude(t)
        for h in p.interiors:
            hw = cq.Workplane("XY").workplane(offset=z0 - 0.1).polyline(list(h.coords)[:-1]).close().extrude(t + 0.2)
            wp = wp.cut(hw)
        solids.append(wp.val())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def cyls(pts, d, z0, h):
    return v2.cyls(pts, d, z0, h)


def rboxes(pts, w, h, r, z0, t):
    return v2.rboxes(pts, w, h, r, z0, t)


def plate(z0, t, tab=False):
    if tab:
        return poly_solid(S.outline_tab(), z0, t)
    return v2.plate_box(P3["L"], P3["W"], z0, t, P3["r"])


def cut_features(base, feats, z0, t, d_override=None):
    """Cut every feature of a layer through the plate (holes, slots, pockets)."""
    circles, others = {}, []
    for net, g, kind, *_ in feats:
        prim = S.prim_of(g)
        if prim and prim[0] == "circle":
            d = d_override.get(kind, prim[3]) if d_override else prim[3]
            circles.setdefault(round(d, 3), []).append((prim[1], prim[2]))
        else:
            others.append(g)
    for d, pts in circles.items():
        base = base.cut(cyls(pts, d, z0 - 1, t + 2))
    if others:
        base = base.cut(poly_solid(unary_union(others).buffer(0), z0 - 1, t + 2))
    return base


def build_parts():
    parts = {}
    v2parts = v2.build_parts()
    for k in list(v2parts):
        if k in ("CVR_pneumatic_cover", "COUPLER_18G"):
            continue
        parts["V2_" + k] = v2parts[k]
    acr = cq.Color(0.80, 0.85, 0.95, 0.55)
    sil = cq.Color(0.95, 0.55, 0.15)
    # M1a / M1b
    parts["V3_M1a_chamber_layer"] = (cut_features(plate(Z["m1a"], P3["t_m1a"]), S.layer_m1a(), Z["m1a"], P3["t_m1a"]), acr)
    parts["V3_M1b_chamber_cap"] = (cut_features(plate(Z["m1b"], P3["t_m1b"]), S.layer_m1b(), Z["m1b"], P3["t_m1b"]), acr)
    # B1 (3 bonded sheets modelled as one block)
    tb = P3["t_b1_layer"] * P3["n_b1"]
    b1 = plate(Z["b1"], tb)
    pk = [c["pocket"][r] for c in CH3 for r in ("TI", "BI")]
    b1 = b1.cut(rboxes(pk, P3["pocket_w"], P3["pocket_h"], P3["pocket_r"], Z["b1"] - 1, tb + 2))
    b1 = b1.cut(cyls([(x, y) for (x, y, s_, n) in RISERS.values() if s_ == "M1A"], P3["riser_d"], Z["b1"] - 1, tb + 2))
    b1 = b1.cut(cyls(P3["screws"], P3["screw_clear"], Z["b1"] - 1, tb + 2))
    parts["V3_B1_buffer_block_3x4mm"] = (b1, cq.Color(0.75, 0.88, 0.80, 0.5))
    g1 = plate(Z["g1"], P3["t_g"]).cut(rboxes(pk, P3["pocket_w"], P3["pocket_h"], P3["pocket_r"], Z["g1"] - 1, 3))
    g1 = g1.cut(cyls([(x, y) for (x, y, s_, n) in RISERS.values() if s_ == "M1A"], P3["riser_d"], Z["g1"] - 1, 3))
    g1 = g1.cut(cyls(P3["screws"], P3["screw_clear"], Z["g1"] - 1, 3))
    parts["V3_G1_pocket_gasket"] = (g1, sil)
    # PCB-S + sensors
    parts["V3_PCBS_sensor_board"] = (cut_features(plate(Z["pcbs"], P3["t_pcbs"], tab=True), S.layer_pcbs(), Z["pcbs"], P3["t_pcbs"]),
                                    cq.Color(0.10, 0.45, 0.25))
    w, h, t = P3["sensor_wh"]
    sens = [c["sensor"][r] for c in CH3 for r in ("TI", "BI")] + [(0.0, -P3["W"] / 2 - P3["tab"][1] / 2)]
    parts["V3_SENSOR_DPS368_x81"] = (rboxes(sens, h, w, 0.1, Z["pcbs"] - t, t), cq.Color(0.85, 0.85, 0.85))
    parts["V3_G2_manifold_gasket"] = (cut_features(plate(Z["g2"], P3["t_g"]), S.layer_g2(), Z["g2"], P3["t_g"]), sil)
    # M2 (all six bonded layers as one body)
    T = m2_thickness()
    m2 = plate(Z["m2"], T)
    ztop = Z["m2_top"]
    vpts = [c["valve"][r] for c in CH3 for r in ("TI", "BI")]
    for (a, b, d) in P3["boss"]:
        m2 = m2.cut(cyls(vpts, d, ztop - b, b - a + (0.5 if a == 0 else 0.0)))
    m2 = m2.cut(cyls(vpts, P3["fill_hole"], Z["m2"] - 1, T - P3["boss"][-1][1] + 1.01))
    for lname in ("L2", "L5"):
        d0, d1 = layer_depth(lname)
        feats = [f for f in S.m2_layer(lname) if S.prim_of(f[1]) and S.prim_of(f[1])[0] == "slot"]
        u = unary_union([g for _, g, *_ in feats]).buffer(0)
        m2 = m2.cut(poly_solid(u, ztop - d1, d1 - d0))
    d5 = layer_depth("L5")
    bpts = [c["bleed"][r] for c in CH3 for r in ("TI", "BI")]
    m2 = m2.cut(cyls(bpts, P3["bleed_hole"], Z["m2"] - 1, T - d5[1] + 1.01))
    order = [nm for nm, _ in P3["m2_layers"]]
    t1 = layer_depth("L1")[1]
    for name, (x, y, src, net) in RISERS.items():
        if src == "M1A":
            m2 = m2.cut(cyls([(x, y)], P3["riser_d"], Z["m2"] - 1, T + 1 - t1))
        else:
            d0, d1 = layer_depth(src)
            m2 = m2.cut(cyls([(x, y)], P3["riser_d"], ztop - d1, d1 - t1))
        m2 = m2.cut(cyls([(x, y)], P3["coupler_hole"], ztop - t1 - 0.01, t1 + 1))   # coupler press fit in L1
    d2 = layer_depth("L2")
    m2 = m2.cut(cyls([b for (b, _) in PURGE.values()], P3["bleed_hole"], ztop - d2[1], d2[1] + 1))
    m2 = m2.cut(cyls(P3["screws"], P3["screw_clear"], Z["m2"] - 1, T + 2))
    parts["V3_M2_valve_manifold_6_layers"] = (m2, cq.Color(0.55, 0.65, 0.85, 0.6))
    # capillaries
    yb = ztop - P3["boss"][-1][1]
    parts["V3_FILL_restrictor_PEEK125um_x80"] = (cyls(vpts, 0.794, Z["m2"], yb - Z["m2"]), cq.Color(0.85, 0.70, 0.45))
    parts["V3_BLEED_restrictor_PEEKsil25um_x80"] = (cyls(bpts, 0.794, Z["m2"], P3["bleed"]["L"]), cq.Color(0.80, 0.40, 0.75))
    parts["V3_PURGE_capillaries_x6"] = (cyls([b for (b, _) in PURGE.values()], 0.794, ztop - d2[1], d2[1] + 6.5),
                                       cq.Color(0.85, 0.70, 0.45))
    cpl = cyls([(x, y) for (x, y, s_, n) in RISERS.values()], 1.27, ztop - 2.5, 14.0)
    cpl = cpl.cut(cyls([(x, y) for (x, y, s_, n) in RISERS.values()], 0.84, ztop - 3.0, 15.0))
    parts["V3_COUPLER_18G_x8"] = (cpl, cq.Color(0.6, 0.6, 0.6))
    # valves (envelope)
    body = cyls(vpts, P3["valve_d"], ztop, P3["valve_h"])
    nose = cyls(vpts, 6.05, ztop - P3["valve_ins"], P3["valve_ins"])
    pins = cyls([(x + s * P3["vpin_sp"] / 2, y) for (x, y) in vpts for s in (-1, 1)], P3["vpin_d"], Z["valve_top"],
                P3["t_pcbv"] + P3["vpin_l"])
    parts["V3_VALVE_Lee_LHD_2port_x80_envelope"] = (body.union(nose).union(pins), cq.Color(0.15, 0.15, 0.17))
    # valve board
    parts["V3_PCBV_valve_board"] = (cut_features(plate(Z["pcbv"], P3["t_pcbv"], tab=True), S.layer_pcbv(), Z["pcbv"], P3["t_pcbv"]),
                                   cq.Color(0.10, 0.45, 0.25))
    # studs + spacers
    z_ins = Z["f2"] + P["t_f2"] - 6.0
    parts["V3_STUD_M3_x8"] = (cyls(P3["screws"], 3.0, z_ins, Z["pcbv_top"] + 4 - z_ins), cq.Color(0.5, 0.5, 0.5))
    parts["V3_SPACER_17p8_x8"] = (cyls(P3["screws"], 5.0, ztop + 2.4, P3["spacer"] - 2.4).cut(cyls(P3["screws"], 3.2, ztop, 30)),
                                 cq.Color(0.7, 0.7, 0.72))
    return parts


def main():
    parts = build_parts()
    assy = cq.Assembly(name="OrganoPlate3L40_PressureLid_V3_valve_deck")
    for name, (wp, col) in parts.items():
        assy.add(wp, name=name, color=col)
    assy.export(OUT)
    print("saved", OUT)
    for name, (wp, col) in parts.items():
        v = sum(s.Volume() for s in wp.vals() if hasattr(s, "Volume"))
        print(f"{name:45s} vol {v:10.1f} mm3")
    return parts


if __name__ == "__main__":
    main()
