"""Sheet 2 - plate/chip map (2:1), chip detail (5:1), section A-A (5:1), operating modes."""
import ezdxf
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
from dxfkit import (rrect, rect, circ, hslot, line, pline, text, mtext, frame, leader, arrow_head)
from v2geom import P, chips, well_xy, well_name, well_roles, res_size, z_stack, ROWS

CH = chips()
ROLE_LAYER = {"TI": "11-WELL-INLET", "BI": "11-WELL-INLET", "TO": "12-WELL-OUTLET",
              "BO": "12-WELL-OUTLET", "GEL": "13-WELL-GEL-SEALED", "OBS": "14-WELL-OBS",
              "UNUSED": "15-WELL-UNUSED"}


# ----------------------------------------------------------------- plate map
def plate_map_block(doc):
    blk = doc.blocks.new("V2_PLATE_MAP_1TO1")
    rrect(blk, 0, 0, P["plate_L"], P["plate_W"], 1.0, "10-PLATE-REF")
    roles = well_roles()
    s = P["well_open"]
    for (r, c), role in roles.items():
        x, y = well_xy(r, c)
        rrect(blk, x, y, s, s, 0.3, ROLE_LAYER[role])
        if role in ("TI", "BI", "TO", "BO"):
            h = blk.add_hatch(dxfattribs={"layer": ROLE_LAYER[role]})
            h.set_solid_fill(color=5 if role in ("TI", "BI") else 1)
            h.paths.add_polyline_path([(x - s / 2 + 0.6, y - s / 2 + 0.6), (x + s / 2 - 0.6, y - s / 2 + 0.6),
                                       (x + s / 2 - 0.6, y + s / 2 - 0.6), (x - s / 2 + 0.6, y + s / 2 - 0.6)],
                                      is_closed=True)
        if role == "GEL":
            line(blk, (x - s / 2, y - s / 2), (x + s / 2, y + s / 2), ROLE_LAYER[role])
            line(blk, (x - s / 2, y + s / 2), (x + s / 2, y - s / 2), ROLE_LAYER[role])
    for c in CH:
        rect(blk, c["cx"] - 6.75, c["cy"] - 6.75, c["cx"] + 6.75, c["cy"] + 6.75, "16-CHIP-OUTLINE")
        text(blk, f"{c['num']:02d}", c["cx"], c["cy"] - 0.0, 1.1, "01-TEXT", "MC")
    for r in range(16):
        x, y = well_xy(r, 0)
        text(blk, ROWS[r], x - 4.2, y, 1.6, "01-TEXT", "MC")
    for cc in range(24):
        x, y = well_xy(0, cc)
        text(blk, str(cc + 1), x, y + 3.9, 1.4, "01-TEXT", "MC")
    return blk.name


# ----------------------------------------------------------------- chip detail
def chip_detail_block(doc):
    blk = doc.blocks.new("V2_CHIP_DETAIL_1TO1")
    c = CH[0]
    ox, oy = -c["cx"], -c["cy"]
    rect(blk, -6.75, -6.75, 6.75, 6.75, "16-CHIP-OUTLINE")
    roles = well_roles()
    s = P["well_open"]
    for dr in range(3):
        for dc in range(3):
            r, cc = dr, dc
            x, y = well_xy(r, cc)
            rrect(blk, x + ox, y + oy, s, s, 0.3, ROLE_LAYER[roles[(r, cc)]],
                  {"linetype": "DASHED", "ltscale": 0.15})
            text(blk, well_name(r, cc), x + ox - 1.6, y + oy + 1.45, 0.45, "01-TEXT-NOTE", "TL")
    rs = res_size()
    for n in c["nodes"].values():
        rx, ry = n["res"]
        rrect(blk, rx + ox, ry + oy, rs, rs, P["res_r"], "F2-THRU")
        circ(blk, rx + ox, ry + oy, P["cg_hole"], "CG-CUT")
        circ(blk, rx + ox, ry + oy, P["port_hole"], "CVR-THRU")
        px, py = n["pin"]
        circ(blk, px + ox, py + oy, P["pin_hole"], "44-SEC-PIN")
        sx, sy = (-1 if n["side"] == "IN" else 1), (1 if n["role"][0] == "T" else -1)
        text(blk, n["role"], rx + ox - sx * 1.6, ry + oy + sy * 2.0, 0.75, "01-TEXT", "MC")
    for lp in c["loops"]:
        vx, vy = lp["valve"]
        dx, dy = lp["drain"]
        hslot(blk, lp["ch_from"][0] + ox, lp["ch_to"][0] + ox, vy + oy, P["ch_w"], "F1-POCKET-0.5-BOTTOM")
        circ(blk, vx + ox, vy + oy, P["valve_seat_d"], "F1-POCKET-0.3-TOP")
        circ(blk, vx + ox, vy + oy, P["stem_hole"], "F1-THRU")
        circ(blk, vx + ox, vy + oy, P["stem_recess_d"], "04-HIDDEN", {"ltscale": 0.15})
        for fx, fy in lp["flow_holes"]:
            circ(blk, fx + ox, fy + oy, P["flow_hole"], "F1-THRU")
        circ(blk, dx + ox, dy + oy, P["drain_hole"], "F1-THRU")
    # section line A-A at y_local = +5.0
    line(blk, (-8.0, 5.0), (8.0, 5.0), "03-CENTER", {"ltscale": 0.2})
    text(blk, "A", -8.6, 5.0, 0.9, "01-TEXT", "MC")
    text(blk, "A", 8.6, 5.0, 0.9, "01-TEXT", "MC")
    return blk.name


# ----------------------------------------------------------------- section A-A
def _poly_to_hatch_and_outline(blk, geom, hatch_layer, pattern, scale, outline_layer, color=None, solid=False):
    geoms = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    for g in geoms:
        if g.is_empty or g.area < 1e-6:
            continue
        h = blk.add_hatch(dxfattribs={"layer": hatch_layer})
        if solid:
            h.set_solid_fill(color=color if color is not None else 256)
        else:
            h.set_pattern_fill(pattern, scale=scale, color=color if color is not None else 256)
        h.paths.add_polyline_path(list(g.exterior.coords)[:-1], is_closed=True, flags=1)
        for hole in g.interiors:
            h.paths.add_polyline_path(list(hole.coords)[:-1], is_closed=True, flags=0)
        if outline_layer:
            pline(blk, list(g.exterior.coords)[:-1], outline_layer, close=True)
            for hole in g.interiors:
                pline(blk, list(hole.coords)[:-1], outline_layer, close=True)


def section_block(doc):
    blk = doc.blocks.new("V2_SECTION_AA_1TO1")
    z = z_stack()
    X0, X1 = -8.5, 8.5
    pin_r = P["pin_od"] / 2
    pinx = [-4.5 - P["pin_offset"], 4.5 + P["pin_offset"]]   # TI (A1) and TO (A3) pins
    vc = P["valve_c"]
    # --- plate (schematic) ---
    wells = [box(x - P["well_open"] / 2, -P["well_depth"], x + P["well_open"] / 2, 0.01)
             for x in (-9.0, -4.5, 0.0, 4.5, 9.0)]
    plate = box(X0, -P["well_depth"], X1, 0).difference(unary_union(wells))
    _poly_to_hatch_and_outline(blk, plate, "41-SEC-HATCH-PLASTIC", "ANSI31", 0.2, "40-SEC-OUTLINE")
    chan_z0, chan_z1 = -P["well_depth"] - 0.22, -P["well_depth"]
    mf = box(X0, chan_z0, X1, chan_z1).difference(box(-4.5 - 1.2, chan_z0, 4.5 + 1.2, chan_z1))
    _poly_to_hatch_and_outline(blk, mf, "41-SEC-HATCH-PLASTIC", "ANSI37", 0.12, "40-SEC-OUTLINE")
    glass = box(X0, chan_z0 - 0.15, X1, chan_z0)
    _poly_to_hatch_and_outline(blk, glass, "45-SEC-MEMBRANE", "SOLID", 1, "40-SEC-OUTLINE", color=140, solid=True)
    # liquid: wells, channel
    lvl = -5.7
    liq = [box(x - P["well_open"] / 2, -P["well_depth"], x + P["well_open"] / 2, lvl) for x in (-9.0, -4.5, 4.5, 9.0)]
    liq.append(box(-4.5 - 1.2, chan_z0, 4.5 + 1.2, chan_z1))
    pins_cut = unary_union([box(x - pin_r, z["pin_tip"], x + pin_r, 40) for x in pinx])
    for b in liq:
        g = b.intersection(box(X0, -20, X1, 40)).difference(pins_cut)
        _poly_to_hatch_and_outline(blk, g, "43-SEC-LIQUID", "SOLID", 1, None, color=151, solid=True)
    # --- face gasket ---
    holes = unary_union([box(x - pin_r, -1, x + pin_r, 30) for x in pinx])
    fg = box(X0, 0, X1, z["f0"]).difference(holes)
    _poly_to_hatch_and_outline(blk, fg, "42-SEC-HATCH-SILICONE", "ANSI37", 0.15, "40-SEC-OUTLINE", color=30)
    # --- F0 (stem recess, stepped from y=+2.7) ---
    rec = box(-vc - P["stem_recess_d"] / 2, z["f1"] - P["stem_recess_depth"], -vc + P["stem_recess_d"] / 2, z["f1"] + 0.01)
    f0 = box(X0, z["f0"], X1, z["f1"]).difference(holes).difference(rec)
    _poly_to_hatch_and_outline(blk, f0, "41-SEC-HATCH-PLASTIC", "ANSI31", 0.2, "40-SEC-OUTLINE")
    # --- F1 ---
    ch = box(-vc - P["flow_hole_r"] - P["ch_w"] / 2, z["f1"] - 0.01, vc + P["ch_w"] / 2, z["f1"] + P["ch_depth"])
    drain = box(vc - P["drain_hole"] / 2, z["f1"], vc + P["drain_hole"] / 2, z["f2"] + 0.01)
    stem = box(-vc - P["stem_hole"] / 2, z["f1"] - 0.01, -vc + P["stem_hole"] / 2, z["f2"] + 0.01)
    flows = unary_union([box(fx - P["flow_hole"] / 2, z["f1"], fx + P["flow_hole"] / 2, z["f2"])
                         for fx in (-vc - P["flow_hole_r"], -vc + P["flow_hole_r"])])
    seat = box(-vc - P["valve_seat_d"] / 2, z["f2"] - P["valve_seat_depth"], -vc + P["valve_seat_d"] / 2, z["f2"] + 0.01)
    f1 = box(X0, z["f1"], X1, z["f2"]).difference(unary_union([holes, ch, drain, stem, flows, seat]))
    _poly_to_hatch_and_outline(blk, f1, "41-SEC-HATCH-PLASTIC", "ANSI31", 0.2, "40-SEC-OUTLINE")
    # --- F2 walls ---
    w = P["wall"] / 2
    walls = unary_union([box(-w, z["f2"], w, z["cg"]), box(6.75 - w, z["f2"], 6.75 + w, z["cg"]),
                         box(-6.75 - w, z["f2"], -6.75 + w, z["cg"])])
    _poly_to_hatch_and_outline(blk, walls, "41-SEC-HATCH-PLASTIC", "ANSI31", 0.2, "40-SEC-OUTLINE")
    pline(blk, [(X0, z["f2"]), (X1, z["f2"])], "40-SEC-OUTLINE")
    # reservoir liquid
    liq_boxes = [box(-6.75 + w, z["f2"], -w, z["f2"] + 11.0),        # TI ~330 uL
                 box(w, z["f2"], 6.75 - w, z["f2"] + 2.3),            # TO ~70 uL
                 box(X0, z["f2"], -6.75 - w, z["f2"] + 2.3),          # neighbour TO
                 box(6.75 + w, z["f2"], X1, z["f2"] + 11.0),          # neighbour TI
                 ch, drain, stem, seat] + list(getattr(flows, "geoms", [flows]))
    for b in liq_boxes:
        _poly_to_hatch_and_outline(blk, b, "43-SEC-LIQUID", "SOLID", 1, None, color=151, solid=True)
    # --- cover gasket, membrane, cover ---
    q = 13.5 / 4
    cgh = unary_union([box(x - P["cg_hole"] / 2, z["cg"] - 0.01, x + P["cg_hole"] / 2, z["mem"] + 0.01) for x in (-q, q)])
    cg = box(X0, z["cg"], X1, z["mem"]).difference(cgh)
    _poly_to_hatch_and_outline(blk, cg, "42-SEC-HATCH-SILICONE", "ANSI37", 0.15, "40-SEC-OUTLINE", color=30)
    mem = box(X0, z["mem"], X1, z["c"])
    _poly_to_hatch_and_outline(blk, mem, "45-SEC-MEMBRANE", "SOLID", 1, "40-SEC-OUTLINE", color=140, solid=True)
    ports = unary_union([box(x - P["port_hole"] / 2, z["c"] - 0.01, x + P["port_hole"] / 2, z["top"] + 0.01) for x in (-q, q)])
    cvr = box(X0, z["c"], X1, z["top"]).difference(ports)
    _poly_to_hatch_and_outline(blk, cvr, "41-SEC-HATCH-PLASTIC", "ANSI31", 0.2, "40-SEC-OUTLINE")
    # couplers + tubing
    for x in (-q, q):
        rect(blk, x - 0.635, z["top"] - 4.0, x + 0.635, z["top"] + 8.0, "44-SEC-PIN")
        line(blk, (x - 0.42, z["top"] - 4.0), (x - 0.42, z["top"] + 8.0), "44-SEC-PIN")
        line(blk, (x + 0.42, z["top"] - 4.0), (x + 0.42, z["top"] + 8.0), "44-SEC-PIN")
        rect(blk, x - 1.2, z["top"] + 3.0, x + 1.2, z["top"] + 11.0, "50-PID-GAS")
    # pins
    for i, x in enumerate(pinx):
        rect(blk, x - pin_r, z["pin_tip"], x + pin_r, z["pin_top"], "44-SEC-PIN")
        bore = 0.065 if i == 0 else 0.25
        line(blk, (x - bore / 2, z["pin_tip"]), (x - bore / 2, z["pin_top"]), "44-SEC-PIN")
        line(blk, (x + bore / 2, z["pin_tip"]), (x + bore / 2, z["pin_top"]), "44-SEC-PIN")
    # umbrella valve (Mode R)
    um = [(-vc - 1.9, z["f2"]), (-vc - 1.2, z["f2"] + 0.45), (-vc, z["f2"] + 0.6), (-vc + 1.2, z["f2"] + 0.45),
          (-vc + 1.9, z["f2"])]
    pline(blk, um, "42-SEC-HATCH-SILICONE", extra={"color": 30, "lineweight": 50})
    rect(blk, -vc - 0.35, z["f1"] - 0.9, -vc + 0.35, z["f2"] + 0.6, "42-SEC-HATCH-SILICONE", {"color": 30})
    rect(blk, -vc - 0.75, z["f1"] - 0.95, -vc + 0.75, z["f1"] - 0.35, "42-SEC-HATCH-SILICONE", {"color": 30})
    # flow arrows
    def arr(p, q2, layer="05-LEADER", s=0.6):
        line(blk, p, q2, layer, {"lineweight": 35})
        arrow_head(blk, q2, p, s, layer)
    arr((pinx[0], z["f2"] + 6), (pinx[0], z["f2"] + 0.4), "54-PID-INLET")
    arr((-2.5, chan_z0 - 0.7), (2.5, chan_z0 - 0.7), "51-PID-LIQUID")
    arr((pinx[1], z["f2"] + 0.3), (pinx[1], z["f2"] + 4.5), "55-PID-OUTLET")
    arr((pinx[1] - 0.9, -7.5), (pinx[1] - 0.9, -3.0), "55-PID-OUTLET")
    arr((2.2, z["f1"] + 0.25), (-0.9, z["f1"] + 0.25), "04-HIDDEN", 0.4)
    # gas arrows
    arr((-q, z["top"] + 14), (-q, z["top"] + 11.5), "54-PID-INLET")
    arr((q, z["top"] + 14), (q, z["top"] + 11.5), "55-PID-OUTLET")
    # break lines / ends
    for x in (X0, X1):
        line(blk, (x, -12.5), (x, z["top"]), "03-CENTER", {"ltscale": 0.1})
    return blk.name


def build(doc, ox, oy):
    sp = doc.modelspace()
    frame(sp, ox, oy, "Sheet 2 - Plate map, chip detail, section A-A", 2, 4, "2:1 / 5:1 as noted")
    z = z_stack()
    # plate map 2:1
    pm = plate_map_block(doc)
    PX, PY = ox + 200, oy + 405
    sp.add_blockref(pm, (PX, PY), dxfattribs={"xscale": 2, "yscale": 2, "layer": "10-PLATE-REF"})
    text(sp, "ORGANOPLATE 3-LANE 40 - WELL ROLES & CHIP NUMBERS (scale 2:1, top view, A1 top-left)",
         ox + 72, oy + 503, 3.2, "01-TEXT", "BL")
    leg = [("11-WELL-INLET", "TI / BI  perfusion INLET wells (cols 1,4,...,22) -> inlet compartments IN-xx"),
           ("12-WELL-OUTLET", "TO / BO  perfusion OUTLET wells (cols 3,6,...,24) -> outlet compartments OUT-xx"),
           ("13-WELL-GEL-SEALED", "Gel inlet/outlet B1/B3 - sealed blind by face gasket (no pressure-driven ECM wash-out)"),
           ("14-WELL-OBS", "Observation window B2 - sealed blind"),
           ("15-WELL-UNUSED", "Unused wells (A2, C2, row P) - sealed blind")]
    for i, (lay, s) in enumerate(leg):
        yy = oy + 300 - i * 6
        rrect(sp, ox + 76, yy, 4, 4, 0.4, lay)
        text(sp, s, ox + 81, yy, 2.4, "01-TEXT", "ML")
    text(sp, "Chip numbers 01-40 row-major. Chip ID = its top-inlet well (01 = A1, 08 = A22, 40 = M22).",
         ox + 76, oy + 268, 2.4, "01-TEXT-NOTE", "ML")
    # chip detail 5:1
    cd = chip_detail_block(doc)
    CX, CY = ox + 175, oy + 160
    sp.add_blockref(cd, (CX, CY), dxfattribs={"xscale": 5, "yscale": 5})
    text(sp, "DETAIL B - ONE CHIP, LID FEATURES IN PLAN (scale 5:1)", ox + 60, oy + 235, 3.2, "01-TEXT", "BL")
    c = CH[0]

    def L(xl, yl):
        return (CX + 5 * xl, CY + 5 * yl)
    vc = P["valve_c"]
    leader(sp, L(-3.375, 3.375 + 2.5), (CX - 52, CY + 40), "TI compartment (inlet, top channel)", 2.4, side="L")
    leader(sp, L(-3.375, -3.375 - 2.5), (CX - 52, CY - 40), "BI compartment (inlet, bottom channel)", 2.4, side="L")
    leader(sp, L(3.375, 3.375 + 2.5), (CX + 52, CY + 40), "TO compartment (outlet, top channel)", 2.4)
    leader(sp, L(3.375, -3.375 - 2.5), (CX + 52, CY - 40), "BO compartment (outlet, bottom channel)", 2.4)
    leader(sp, L(-5.0, 5.0), (CX - 52, CY + 26), "inlet pin = capillary resistor (A1)", 2.4, side="L")
    leader(sp, L(-vc, vc + 2.0), (CX - 52, CY + 13), "check-valve seat d4.0 (Mode R)", 2.4, side="L")
    leader(sp, L(1.5, vc), (CX + 52, CY + 13), "return channel 0.6x0.5 (F1 underside)", 2.4)
    leader(sp, L(vc, -vc), (CX + 52, CY - 13), "drain d0.8 - plug for Mode S", 2.4)
    leader(sp, L(5.0, 5.0), (CX + 52, CY + 26), "outlet pin (A3)", 2.4)
    leader(sp, L(-4.5, 0), (CX - 52, CY - 13), "gel well B1 sealed", 2.4, side="L")
    leader(sp, L(-3.375 + 0.5, -3.375 + 0.5), (CX - 52, CY - 26), "gas port d1.25 / CG hole d2.0", 2.4, side="L")
    # section A-A 5:1
    sb = section_block(doc)
    SX, SY = ox + 480, oy + 215
    sp.add_blockref(sb, (SX, SY), dxfattribs={"xscale": 5, "yscale": 5})
    text(sp, "SECTION A-A  (stepped: pins/wells y=+5.0, ports y=+3.375, return path y=+2.7; scale 5:1)",
         ox + 360, oy + 420, 3.2, "01-TEXT", "BL")

    def S(xl, zl):
        return (SX + 5 * xl, SY + 5 * zl)
    R, Lft = SX + 60, SX - 60
    leader(sp, S(-3.375, z["top"] + 12), (R, S(0, z["top"] + 12)[1]), "IN-01 gas line: sets P_TI (flow)", 2.4)
    leader(sp, S(3.375, z["top"] + 7), (R, S(0, z["top"] + 6)[1]), "OUT-01 gas line: sets P_TO (chip pressure)", 2.4)
    leader(sp, S(3.375, z["top"] - 2), (R, S(0, z["top"] - 1)[1]), "CVR cover + 18G coupler", 2.4)
    leader(sp, S(5.0, z["mem"] + 0.1), (R, S(0, z["mem"] - 1.5)[1]), "MEM PTFE 0.2 um (sterile)", 2.4)
    leader(sp, S(5.5, z["cg"] + 0.25), (R, S(0, z["cg"] - 3.5)[1]), "CG cover gasket", 2.4)
    leader(sp, S(4.5, z["f2"] + 1.0), (R, S(0, z["f2"] + 6)[1]), "TO compartment (effluent, sampled)", 2.4)
    leader(sp, S(vc, z["f2"] - 0.5), (R, S(0, z["f2"] + 1.5)[1]), "drain -> return channel", 2.4)
    leader(sp, S(5.0 - 0.3, z["f1"]), (R, S(0, z["f1"] - 2.5)[1]), "outlet pin 0.25 mm ID", 2.4)
    leader(sp, S(7.5, 0.4), (R, S(0, -1.5)[1]), "FG face gasket (seals each well)", 2.4)
    leader(sp, S(4.5, -8.0), (R, S(0, -6.5)[1]), "outlet well A3 (sealed, air cushion)", 2.4)
    leader(sp, S(1.0, -P["well_depth"] - 0.11), (R, S(0, -11.5)[1]), "top perfusion channel (schematic)", 2.4)
    leader(sp, S(-3.375, z["f2"] + 9), (Lft, S(0, z["f2"] + 13)[1]), "TI compartment (fresh medium)", 2.4, side="L")
    leader(sp, S(-vc, z["f2"] + 0.5), (Lft, S(0, z["f2"] + 4)[1]), "umbrella check valve (Mode R)", 2.4, side="L")
    leader(sp, S(-vc, z["f1"] - 0.6), (Lft, S(0, z["f1"] - 2.5)[1]), "stem recess in F0", 2.4, side="L")
    leader(sp, S(-5.0, -2.0), (Lft, S(0, -3.5)[1]), "capillary resistor 65 um ID", 2.4, side="L")
    leader(sp, S(-4.5, -9.0), (Lft, S(0, -9.0)[1]), "inlet well A1 (sealed)", 2.4, side="L")
    text(sp, "Liquid shown blue. Pin tips 8.0 below plate top: fill perfusion wells with >= ~70 uL so tips stay submerged.",
         SX - 115, oy + 120, 2.4, "01-TEXT-NOTE", "ML")
    text(sp, "Plate internals (channel layer, glass) are schematic only - not to scale.",
         SX - 115, oy + 114, 2.4, "01-TEXT-NOTE", "ML")
    # operating principle / modes
    modes = (
        "HOW IT WORKS (per chip, per channel)\\P"
        "Gas pressure P_IN on the inlet compartment pushes medium through the inlet pin. That pin is a "
        "PEEK capillary resistor whose resistance is ~750-2000x the chip channel, so it sets the flow:\\P"
        "    Q = (P_IN - P_OUT + rho*g*dh) / R_cap\\P"
        "Gas pressure P_OUT on the outlet compartment sets the absolute pressure inside the chip channel:\\P"
        "    P_chip ~ P_OUT + rho*g*h_out\\P"
        "Top and bottom channels have their own nodes, so the transmural / interstitial pressure across "
        "the gel is  P_OUT,top - P_OUT,bottom  - set per chip.\\P"
        "Wells keep a small trapped air cushion = built-in bubble trap and pulsation damper (tau ~ seconds).\\P\\P"
        "MODE S - SEPARATED (single pass)\\P"
        "Return drains plugged with 1/32in PEEK rod. Fresh medium only in TI/BI, effluent collects per chip "
        "in TO/BO and is pipetted out for analysis (e.g. TfR-shuttle transcytosis, LDH, cytokines). "
        "~430 uL per compartment: 0.3 uL/min ~ 24 h; 1 uL/min ~ 7 h.\\P\\P"
        "MODE R - UNIDIRECTIONAL RECIRCULATION (shear)\\P"
        "Umbrella check valves fitted. Forward phase (minutes): P_IN > P_OUT, valve closed. Short return "
        "pulse (~5 s, +30 mbar on OUT node) pushes effluent TO->TI through the valve; reverse leak through the "
        "capillary < 1 % of forward volume. Allows ~1-3 dyn/cm2 continuously.\\P\\P"
        "MODE O - OSCILLATORY\\P"
        "Program P_IN/P_OUT as a waveform per chip to reproduce (or replace) rocker-style bidirectional flow."
    )
    mtext(sp, modes, ox + 640, oy + 520, 2.5, 185, "01-TEXT")
