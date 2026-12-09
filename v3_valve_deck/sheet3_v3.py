"""V3 sheet 3 - chip detail (all layers, 5:1), section A-A through one inlet node (5:1), stack elevation."""
from shapely.geometry import box
from shapely.ops import unary_union
from shapely import affinity
from dxfkit import rrect, rect, circ, line, pline, text, mtext, leader, arrow_head, dim_v
from dxfkit3 import frame3, draw_geom, net_color
from sheet2_section import _poly_to_hatch_and_outline
from v2geom import P
from v3geom import P3, Q, CH3, z3, layer_depth, m2_thickness, RISERS
import v3shapes as S

C = CH3[0]                 # chip 01 (A1)
CXc, CYc = C["cx"], C["cy"]


# ------------------------------------------------------------------ detail B (plan, all layers)
def detail_plan(sp, X, Y, s=5.0, half=8.6):
    win = box(CXc - half, CYc - half, CXc + half, CYc + half)

    def tf(g):
        g = g.intersection(win)
        return affinity.affine_transform(g, [s, 0, 0, s, X - s * CXc, Y - s * CYc])

    def put(g, layer, color=None, lt=None):
        g = tf(g)
        if g.is_empty:
            return
        geoms = [g] if g.geom_type == "Polygon" else [x for x in getattr(g, "geoms", []) if x.geom_type == "Polygon"]
        for p in geoms:
            att = {}
            if color is not None:
                att["color"] = color
            if lt:
                att["linetype"] = lt
                att["ltscale"] = 0.3
            pline(sp, list(p.exterior.coords)[:-1], layer, close=True, extra=att)
            for h in p.interiors:
                pline(sp, list(h.coords)[:-1], layer, close=True, extra=att)

    rect(sp, X - s * half, Y - s * half, X + s * half, Y + s * half, "16-CHIP-OUTLINE")
    # F2 compartments + CG holes (reference)
    rs = 13.5 / 2 - P["wall"]
    for r in ("TI", "TO", "BI", "BO"):
        x, y = C["comp"][r]
        put(S.rrect(x, y, rs, rs, P["res_r"]), "04-HIDDEN", 8, "DASHED")
        put(S.circle(x, y, P["cg_hole"]), "CG-CUT", 30)
    # B1 pockets (dashed green)
    for r in ("TI", "BI"):
        put(S.pocket_shape(C, r), "B1-THRU", 3, "DASHED")
    # M1a chambers + node holes
    m1a = S.layer_m1a()
    for net in ("TO-L", "BO-L"):
        u = unary_union([g for n, g, k, *_ in m1a if n == net])
        put(u, "M1A-THRU", net_color(net))
    for n, g, k, *_ in m1a:
        if n.startswith("N01"):
            put(g, "M1A-THRU", 3)
    # M2: L2 supply, L5 base, bosses, fill/bleed holes
    for name, nets in (("L2", ("TI-S", "BI-S")), ("L5", ("TI-B", "BI-B"))):
        F = S.m2_layer(name)
        for net in nets:
            u = unary_union([g for n, g, k, *_ in F if n == net])
            put(u, f"M2{name}-THRU", net_color(net), "DASHED" if name == "L5" else None)
    for r in ("TI", "BI"):
        x, y = C["valve"][r]
        put(S.circle(x, y, 6.76), "M2-CNC-BOSS-AFTER-BONDING", 6)
        put(S.circle(x, y, P3["valve_d"]), "70-VALVE-REF", 8, "PHANTOM")
        put(S.circle(x, y, P3["fill_hole"]), "HOLES-DRILL", 3)
        bx, by = C["bleed"][r]
        put(S.circle(bx, by, P3["bleed_hole"]), "HOLES-DRILL", 3)
        sx, sy = C["sensor"][r]
        put(S.rrect(sx, sy, P3["sensor_wh"][1], P3["sensor_wh"][0], 0), "PCBS-SENSOR-BOTTOM", 3)
    # section line A-A along the TI row
    y = Y + s * Q
    line(sp, (X - s * half - 6, y), (X + s * half + 6, y), "03-CENTER", {"ltscale": 0.4})
    text(sp, "A", X - s * half - 9, y, 3.0, "01-TEXT", "MC")
    text(sp, "A", X + s * half + 9, y, 3.0, "01-TEXT", "MC")

    def L(xl, yl):
        return (X + s * (xl - CXc), Y + s * (yl - CYc))
    R, Lf = X + s * half + 14, X - s * half - 14
    vt, vb = C["valve"]["TI"], C["valve"]["BI"]
    leader(sp, L(vt[0] - 2.4, vt[1] + 2.4), (Lf, Y + 36), "TI valve (Lee 2-port, boss d6.76)", 2.4, side="L")
    leader(sp, L(vb[0] + 2.4, vb[1] - 2.4), (R, Y - 36), "BI valve, sits over the BO compartment", 2.4)
    leader(sp, L(CXc - 6.0, vt[1]), (Lf, Y + 22), "TI-S supply gallery (L2)", 2.4, side="L")
    leader(sp, L(CXc + 6.0, vb[1]), (R, Y - 22), "BI-S supply gallery (L2)", 2.4)
    leader(sp, L(C["sensor"]["TI"][0], C["sensor"]["TI"][1] + 0.6), (R, Y + 40), "TI sensor in the TI pocket", 2.4)
    leader(sp, L(C["bleed"]["TI"][0], C["bleed"]["TI"][1] + 1.6), (R, Y + 27), "TI bleed -> TI-B base gallery (L5)", 2.4)
    leader(sp, L(C["bleed"]["BI"][0], C["bleed"]["BI"][1] - 1.6), (Lf, Y - 27), "BI bleed -> BI-B base gallery (L5)", 2.4, side="L")
    leader(sp, L(C["to_branch"][1][0], C["to_branch"][1][1] - 1.5), (R, Y + 13), "TO branch -> TO spine (M1a, red)", 2.4)
    leader(sp, L(C["bo_branch"][1][0] + 0.4, C["bo_branch"][1][1] - 1.2), (R, Y - 9), "BO branch -> BO spine (M1a, magenta)", 2.4)
    leader(sp, L(C["node_hole"]["BI"][0] - 0.5, C["node_hole"]["BI"][1] - 0.5), (Lf, Y - 40), "BI node passage d1.5 (M1a/M1b)", 2.4, side="L")
    leader(sp, L(C["pocket"]["TI"][0] - 5.6, C["pocket"]["TI"][1] + 2.0), (Lf, Y + 8), "TI buffer pocket 0.81 mL (B1)", 2.4, side="L")
    text(sp, "DETAIL B - CHIP 01 (A1), EVERY V3 LAYER IN PLAN (scale 5:1)", X - s * half, Y + s * half + 8, 3.2, "01-TEXT", "BL")
    text(sp, "dashed = below / hidden layers; phantom = valve body; F2 compartments and CG holes for reference",
         X - s * half, Y - s * half - 7, 2.2, "01-TEXT-NOTE", "BL")


# ------------------------------------------------------------------ section A-A
def section(sp, X, Y, s=5.0, xw=10.0):
    """Section along the TI row (y = cy + 3.375) of chip 01. X, Y = sheet point of (x = cx, z = 0)."""
    z = z3()
    x0, x1 = CXc - xw, CXc + xw

    def T(g):
        return affinity.affine_transform(g, [s, 0, 0, s, X - s * CXc, Y])

    def band(z0, z1):
        return box(x0, z0, x1, z1)

    def hole(xc, d, z0, z1):
        return box(xc - d / 2, z0, xc + d / 2, z1)

    def put(g, kind):
        g = T(g)
        if g.is_empty:
            return
        if kind == "plastic":
            _poly_to_hatch_and_outline(sp, g, "41-SEC-HATCH-PLASTIC", "ANSI31", 0.25 * s / 5, "40-SEC-OUTLINE")
        elif kind == "silicone":
            _poly_to_hatch_and_outline(sp, g, "42-SEC-HATCH-SILICONE", "ANSI37", 0.2 * s / 5, "40-SEC-OUTLINE", color=30)
        elif kind == "pcb":
            _poly_to_hatch_and_outline(sp, g, "41-SEC-HATCH-PLASTIC", "SOLID", 1, "40-SEC-OUTLINE", color=94, solid=True)
        elif kind == "membrane":
            _poly_to_hatch_and_outline(sp, g, "45-SEC-MEMBRANE", "SOLID", 1, "40-SEC-OUTLINE", color=140, solid=True)
        elif kind == "liquid":
            _poly_to_hatch_and_outline(sp, g, "43-SEC-LIQUID", "SOLID", 1, None, color=151, solid=True)
        elif kind == "pin":
            geoms = [g] if g.geom_type == "Polygon" else list(g.geoms)
            for p in geoms:
                pline(sp, list(p.exterior.coords)[:-1], "44-SEC-PIN", close=True)

    xti, xto = CXc - Q, CXc + Q
    # --- below the reservoir floor: V2 parts (schematic, stepped through the pin plane)
    pin_x = [CXc - 4.5 - P["pin_offset"], CXc + 4.5 + P["pin_offset"]]
    pins_cut = unary_union([hole(px, P["pin_od"], z["pin_tip"], z["f2"] + 0.01) for px in pin_x])
    wells = unary_union([hole(xx, P["well_open"], -3.0, 0.01) for xx in (CXc - 4.5, CXc, CXc + 4.5, CXc - 9, CXc + 9)])
    put(band(-3.0, 0).difference(wells), "plastic")
    put(hole(CXc - 4.5, P["well_open"], -3.0, -1.5).union(hole(CXc + 4.5, P["well_open"], -3.0, -2.0)).difference(pins_cut), "liquid")
    put(band(0, z["f0"]).difference(pins_cut), "silicone")
    put(band(z["f0"], z["f1"]).difference(pins_cut), "plastic")
    put(band(z["f1"], z["f2"]).difference(pins_cut), "plastic")
    for px, bore in zip(pin_x, (0.065, 0.25)):
        put(hole(px, P["pin_od"], z["pin_tip"] if z["pin_tip"] > -3 else -3.0, z["f2"]), "pin")
        line(sp, (X + s * (px - bore / 2 - CXc), Y + s * -3.0), (X + s * (px - bore / 2 - CXc), Y + s * z["f2"]), "44-SEC-PIN")
        line(sp, (X + s * (px + bore / 2 - CXc), Y + s * -3.0), (X + s * (px + bore / 2 - CXc), Y + s * z["f2"]), "44-SEC-PIN")
    # F2 walls + liquid
    w = P["wall"] / 2
    walls = unary_union([box(xx - w, z["f2"], xx + w, z["cg"]) for xx in (CXc - 6.75, CXc, CXc + 6.75)])
    put(walls, "plastic")
    put(box(CXc - 6.75 + w, z["f2"], CXc - w, z["f2"] + 10.0), "liquid")
    put(box(CXc + w, z["f2"], CXc + 6.75 - w, z["f2"] + 2.5), "liquid")
    put(box(x0, z["f2"], CXc - 6.75 - w, z["cg"]), "plastic")       # lid edge region left of chip 01
    put(box(CXc + 6.75 + w, z["f2"], x1, z["f2"] + 10.0), "liquid")  # chip 02 TI compartment
    # CG gasket + membrane
    cgh = unary_union([hole(xx, P["cg_hole"], z["cg"] - 0.01, z["mem"] + 0.01) for xx in (xti, xto, CXc + 10.125)])
    put(band(z["cg"], z["mem"]).difference(cgh), "silicone")
    put(band(z["mem"], z["c"]), "membrane")
    # M1a: TI node hole, TO pad + branch (in plane), TO spine (crosses), chip 02 TI node hole
    m1a_void = unary_union([hole(xti, P3["node_hole"], z["m1a"] - 0.01, z["m1b"] + 0.01),
                            box(xto - P3["pad_d"] / 2, z["m1a"] - 0.01, CXc + 2 * Q + P3["slot_w"] / 2, z["m1b"] + 0.01),
                            hole(CXc + 10.125, P3["node_hole"], z["m1a"] - 0.01, z["m1b"] + 0.01)])
    put(band(z["m1a"], z["m1b"]).difference(m1a_void), "plastic")
    m1b_void = unary_union([hole(xti, P3["node_hole"], z["m1b"] - 0.01, z["b1"] + 0.01),
                            hole(CXc + 10.125, P3["node_hole"], z["m1b"] - 0.01, z["b1"] + 0.01)])
    put(band(z["m1b"], z["b1"]).difference(m1b_void), "plastic")
    # B1 pockets (TI pocket of chip 01, TI pocket of chip 02 starts at cx + 7.35)
    pw = P3["pocket_w"] / 2
    pockets = unary_union([box(CXc - pw, z["b1"] - 0.01, CXc + pw, z["g1"] + 0.01),
                           box(CXc + 13.5 - pw, z["b1"] - 0.01, x1 + 1, z["g1"] + 0.01)])
    put(band(z["b1"], z["g1"]).difference(pockets), "plastic")
    for k in range(1, P3["n_b1"]):
        zz = z["b1"] + k * P3["t_b1_layer"]
        line(sp, (X + s * (x0 - CXc), Y + s * zz), (X + s * (CXc - pw - CXc), Y + s * zz), "40-SEC-OUTLINE", {"lineweight": 13})
    pockets_g1 = unary_union([box(CXc - pw, z["g1"] - 0.01, CXc + pw, z["pcbs"] + 0.01),
                              box(CXc + 13.5 - pw, z["g1"] - 0.01, x1 + 1, z["pcbs"] + 0.01)])
    put(band(z["g1"], z["pcbs"]).difference(pockets_g1), "silicone")
    # PCB-S with holes, sensor under it
    pcb_holes = unary_union([hole(xx, P3["pcb_hole"], z["pcbs"] - 0.01, z["g2"] + 0.01) for xx in (xti, xto, CXc + 10.125)])
    put(band(z["pcbs"], z["g2"]).difference(pcb_holes), "pcb")
    put(box(CXc - P3["sensor_wh"][1] / 2, z["pcbs"] - P3["sensor_wh"][2], CXc + P3["sensor_wh"][1] / 2, z["pcbs"]), "pin")
    put(band(z["g2"], z["m2"]).difference(pcb_holes), "silicone")
    # M2
    T2 = m2_thickness()
    ztop = z["m2_top"]
    voids = []
    for xx in (xti, CXc + 13.5 - Q):            # TI bosses of chip 01 and 02 lie on this row
        for (a, b, d) in P3["boss"]:
            voids.append(hole(xx, d, ztop - b, ztop - a + 0.01))
        voids.append(hole(xx, P3["fill_hole"], z["m2"] - 0.01, ztop - P3["boss"][-1][1] + 0.01))
    a, b = layer_depth("L2")
    voids.append(box(x0 - 1, ztop - b, x1 + 1, ztop - a))                       # TI-S runs along the row
    a5, b5 = layer_depth("L5")
    voids.append(hole(xto, P3["slot_w"], ztop - b5, ztop - a5))                  # TI-B stub start
    voids.append(hole(xto, P3["bleed_hole"], z["m2"] - 0.01, ztop - b5 + 0.01))   # bleed capillary bore
    put(box(x0, z["m2"], x1, ztop).difference(unary_union(voids)), "plastic")
    d = 0.0
    for nm, th in P3["m2_layers"][:-1]:
        d += th
        line(sp, (X + s * (x0 - CXc), Y + s * (ztop - d)), (X + s * (x0 - CXc + 1.5), Y + s * (ztop - d)), "40-SEC-OUTLINE")
    # capillaries
    yb = ztop - P3["boss"][-1][1]
    for xx in (xti,):
        put(hole(xx, 0.794, z["m2"], yb), "pin")
    put(hole(xto, 0.794, z["m2"], ztop - b5), "pin")
    # valve (phantom) and board
    for xx in (xti, CXc + 13.5 - Q):
        rect(sp, X + s * (xx - P3["valve_d"] / 2 - CXc), Y + s * ztop, X + s * (xx + P3["valve_d"] / 2 - CXc),
             Y + s * z["valve_top"], "70-VALVE-REF")
        rect(sp, X + s * (xx - 3.05 - CXc), Y + s * (ztop - P3["valve_ins"]), X + s * (xx + 3.05 - CXc), Y + s * ztop, "70-VALVE-REF")
        for sx in (-1, 1):
            px = xx + sx * P3["vpin_sp"] / 2
            line(sp, (X + s * (px - CXc), Y + s * z["valve_top"]), (X + s * (px - CXc), Y + s * (z["pcbv_top"] + P3["vpin_l"])), "70-VALVE-REF")
    pv_holes = unary_union([hole(xx + sx * P3["vpin_sp"] / 2, P3["pcbv_pin_hole"], z["pcbv"] - 0.01, z["pcbv_top"] + 0.01)
                            for xx in (xti, CXc + 13.5 - Q) for sx in (-1, 1)])
    put(band(z["pcbv"], z["pcbv_top"]).difference(pv_holes), "pcb")
    # flow arrows
    def arr(p, q, layer, sz=2.2):
        P1 = (X + s * (p[0] - CXc), Y + s * p[1])
        P2 = (X + s * (q[0] - CXc), Y + s * q[1])
        line(sp, P1, P2, layer, {"lineweight": 35})
        arrow_head(sp, P2, P1, sz, layer)
    zl2 = ztop - (a + b) / 2
    arr((x0 + 0.5, zl2), (xti - 3.6, zl2), "54-PID-INLET")
    arr((xti + 0.15, yb - 0.3), (xti + 0.15, z["m2"] - 1.6), "54-PID-INLET")
    arr((xti + 1.4, z["g1"] - 1.0), (xti + 0.2, z["b1"] + 0.6), "54-PID-INLET")
    arr((xti + 0.2, z["m1b"] + 2.0), (xti + 0.2, z["cg"] - 1.5), "54-PID-INLET")
    arr((xto - 0.9, z["b1"] + 5.0), (xto - 0.2, z["pcbs"] - 0.3), "04-HIDDEN")
    arr((xto + 0.6, z["f2"] + 4.0), (xto + 0.6, z["m1a"] + 0.6), "55-PID-OUTLET")
    arr((xto + 1.0, z["m1a"] + 1.0), (CXc + 2 * Q - 0.2, z["m1a"] + 1.0), "55-PID-OUTLET")
    # labels
    R, Lf = X + s * xw + 12, X - s * xw - 12

    def S_(xl, zl):
        return (X + s * (xl - CXc), Y + s * zl)
    leader(sp, S_(xti, z["valve_top"] - 4), (Lf, S_(0, z["valve_top"] - 2)[1]), "TI valve, Lee LHD 2-port NC (phantom)", 2.4, side="L")
    leader(sp, S_(x0 + 1.0, zl2), (Lf, S_(0, zl2 + 1.5)[1]), "TI-S supply gallery (L2) -> Port A", 2.4, side="L")
    leader(sp, S_(xti, yb - 2.5), (Lf, S_(0, yb - 3.5)[1]), "fill restrictor PEEK 125 um x 5.0", 2.4, side="L")
    leader(sp, S_(xti - 3.0, z["pcbs"] + 0.8), (Lf, S_(0, z["pcbs"] + 0.5)[1]), "PCB-S sensor board", 2.4, side="L")
    leader(sp, S_(CXc - 5.0, z["b1"] + 6.0), (Lf, S_(0, z["b1"] + 6.0)[1]), "TI buffer pocket 0.81 mL (B1)", 2.4, side="L")
    leader(sp, S_(xti, z["m1b"] + 1.0), (Lf, S_(0, z["m1b"] + 0.3)[1]), "node passage d1.5 (M1b / M1a)", 2.4, side="L")
    leader(sp, S_(CXc - 4.0, z["mem"] + 0.08), (Lf, S_(0, z["mem"] - 2.5)[1]), "V2 membrane + cover gasket", 2.4, side="L")
    leader(sp, S_(CXc - 3.0, z["f2"] + 7.0), (Lf, S_(0, z["f2"] + 7.0)[1]), "TI compartment (V2 F2)", 2.4, side="L")
    leader(sp, S_(pin_x[0], -1.5), (Lf, S_(0, -1.5)[1]), "inlet pin = capillary 65 um (V2)", 2.4, side="L")
    leader(sp, S_(CXc + 13.5 - Q, z["valve_top"] - 4), (R, S_(0, z["valve_top"] - 2)[1]), "chip 02 TI valve", 2.4)
    leader(sp, S_(CXc + 1.0, z["pcbv"] + 0.8), (R, S_(0, z["pcbv"] + 4)[1]), "PCB-V valve board on the pins", 2.4)
    leader(sp, S_(xto, ztop - b5 + 0.4), (R, S_(0, ztop - b5 + 2.5)[1]), "TI bleed PEEKsil 25 um x 2.0 -> TI-B (L5)", 2.4)
    leader(sp, S_(CXc + 0.8, z["pcbs"] - 0.6), (R, S_(0, z["pcbs"] - 3.0)[1]), "TI sensor DPS368 inside the pocket", 2.4)
    leader(sp, S_(CXc + 2 * Q, z["m1a"] + 1.0), (R, S_(0, z["m1a"] - 1.0)[1]), "TO pad + branch -> TO-L chamber (M1a)", 2.4)
    leader(sp, S_(xto + 1.5, z["f2"] + 1.5), (R, S_(0, z["f2"] + 3.0)[1]), "TO compartment (effluent)", 2.4)
    leader(sp, S_(pin_x[1], -1.5), (R, S_(0, -1.5)[1]), "outlet pin 0.25 mm (V2)", 2.4)
    text(sp, "SECTION A-A  (along the TI row of chip 01; below the reservoir floor stepped through the pin plane; scale 5:1)",
         X - s * xw - 70, Y + s * z["deck_top"] + 8, 3.0, "01-TEXT", "BL")
    text(sp, "blue arrows: fill gas  supply -> valve -> restrictor -> pocket -> compartment;  dashed: bleed;  red: outlet gas to chamber",
         X - s * xw - 70, Y - s * 3.0 - 8, 2.2, "01-TEXT-NOTE", "BL")


# ------------------------------------------------------------------ stack elevation
def stack(sp, X, Y, sz=2.0, w=34.0):
    z = z3()
    rows = [("CB carrier base (V2)", z["cb_bot"], z["cb_bot"] + P["t_cb"], "plastic"),
            ("OrganoPlate", z["plate_bot"], 0.0, "plate"),
            ("FG + F0 + F1 (V2)", 0.0, z["f2"], "plastic"),
            ("F2 reservoir block (V2)", z["f2"], z["cg"], "plastic"),
            ("CG + MEM (V2)", z["cg"], z["c"], "silicone"),
            ("M1a + M1b chambers", z["m1a"], z["b1"], "new"),
            ("B1 buffer block", z["b1"], z["g1"], "new"),
            ("G1 + PCB-S + G2", z["g1"], z["m2"], "new"),
            ("M2 valve manifold", z["m2"], z["m2_top"], "new"),
            ("valves (80)", z["m2_top"], z["valve_top"], "valve"),
            ("PCB-V valve board", z["pcbv"], z["pcbv_top"], "new")]
    zmin = z["cb_bot"]
    for name, z0, z1, kind in rows:
        y0, y1 = Y + sz * (z0 - zmin), Y + sz * (z1 - zmin)
        att = {"color": 5} if kind == "new" else ({"color": 8} if kind != "valve" else {"color": 30})
        if name.startswith("OrganoPlate"):
            rect(sp, X + 3, y0, X + w - 3, y1, "10-PLATE-REF")
        else:
            rect(sp, X, y0, X + w, y1, "40-SEC-OUTLINE", att)
        text(sp, name, X + w + 4, (y0 + y1) / 2, 2.4, "01-TEXT", "ML")
        text(sp, f"{z1 - z0:.2f}", X - 3, (y0 + y1) / 2, 2.0, "01-TEXT-NOTE", "MR")
    for zz, lab in ((0.0, "z 0 = plate top"), (z["m2_top"], f"z {z['m2_top']:.1f} valve datum"),
                    (z["pcbv_top"], f"z {z['pcbv_top']:.1f}")):
        yy = Y + sz * (zz - zmin)
        line(sp, (X + w, yy), (X + w + 2, yy), "05-LEADER")
        text(sp, lab, X + w + 64, yy, 2.0, "01-TEXT-NOTE", "ML")
    text(sp, "STACK ELEVATION (2:1 vertical, thickness in mm; blue = new in V3)", X - 10, Y + sz * (z["deck_top"] - zmin) + 10, 3.0, "01-TEXT", "BL")
    text(sp, f"overall height carrier bottom -> valve board top: {z['pcbv_top'] - zmin:.1f} mm", X - 10,
         Y - 8, 2.4, "01-TEXT", "BL")


def build(doc, ox, oy, n_sheets=5):
    sp = doc.modelspace()
    frame3(sp, ox, oy, "Sheet 3 - Chip detail, section A-A through an inlet node, stack", 3, n_sheets, "5:1 / 2:1 as noted")
    detail_plan(sp, ox + 150, oy + 400)
    section(sp, ox + 470, oy + 160)
    stack(sp, ox + 650, oy + 285)
    mtext(sp, "HOW THE VALVE DECK WORKS\\P"
              "Each inlet compartment (TI, BI) is one pressure node: its headspace plus a 0.81 mL buffer pocket. "
              "A Lee 2-port valve on the lid opens for 4-30 ms to let a small dose of gas in from the supply gallery "
              "through the fill restrictor; a 25 um bleed lets gas out slowly into the base gallery. The node sensor "
              "sits inside the pocket. Liquid leaving the compartment lowers the node pressure, so the valve fires about "
              "once a second at 1 dyn/cm2 (0.6/s for the bottom lane).\\P"
              "The outlet compartments of a zone (20 chips) share one chamber, held by a node in the control box "
              "through one tube. The lid end of every reference tube has a purge bleed, so gas always flows towards "
              "the lid and no humid gas reaches the cold part of a tube.\\P"
              "Supply galleries sit a little above, base galleries a little below the node set points (sheet 5). "
              "Dropping a base gallery to 0 vents its 40 nodes (tau ~ 40 s): used for zeroing the sensors, for lowering "
              "set points fast and for Mode R return pulses.",
          ox + 22, oy + 330, 2.4, 255, "01-TEXT")
