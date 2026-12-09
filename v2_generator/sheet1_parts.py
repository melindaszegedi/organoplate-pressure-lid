"""Sheet 1 - manufacturing views of all lid-stack parts at 1:1."""
from dxfkit import rrect, rect, circ, hslot, line, text, mtext, dim_h, dim_v, dim_dia, frame, table
from v2geom import P, chips, res_size

CH = chips()


def part_label(sp, ox, oy, num, name, spec, top):
    text(sp, f"{num}  {name}", ox - P["outer_L"] / 2, top + 14, 4.0, "01-TEXT", "BL")
    text(sp, spec, ox - P["outer_L"] / 2, top + 8, 2.5, "01-TEXT-NOTE", "BL")


def studs(sp, ox, oy, layer, d):
    sx, sy = P["stud"]
    for a in (-1, 1):
        for b in (-1, 1):
            circ(sp, ox + a * sx, oy + b * sy, d, layer)


def outline(sp, ox, oy, layer):
    rrect(sp, ox, oy, P["outer_L"], P["outer_W"], P["outer_r"], layer)


def overall_dims(sp, ox, oy, L=None, W=None, cy=0.0):
    L = L or P["outer_L"]
    W = W or P["outer_W"]
    dim_h(sp, ox - L / 2, ox + L / 2, oy + cy - W / 2, oy + cy - W / 2 - 9)
    dim_v(sp, ox - L / 2, oy + cy - W / 2, oy + cy + W / 2, ox - L / 2 - 9)


def stud_dims(sp, ox, oy):
    sx, sy = P["stud"]
    dim_h(sp, ox - sx, ox + sx, oy + sy, oy + P["outer_W"] / 2 + 5)
    dim_v(sp, ox + sx, oy - sy, oy + sy, ox + P["outer_L"] / 2 + 5)


def draw_cb(sp, ox, oy):
    outline(sp, ox, oy, "CB-THRU")
    rrect(sp, ox, oy, P["win_L"], P["win_W"], P["win_r"], "CB-POCKET-6.5-TOP")
    rrect(sp, ox, oy, P["cbwin_L"], P["cbwin_W"], P["cbwin_r"], "CB-THRU")
    studs(sp, ox, oy, "CB-TAP-M4", P["stud_tap"])
    studs(sp, ox, oy, "04-HIDDEN", 4.0)
    overall_dims(sp, ox, oy)
    stud_dims(sp, ox, oy)
    dim_h(sp, ox - P["cbwin_L"] / 2, ox + P["cbwin_L"] / 2, oy - P["cbwin_W"] / 2, oy - P["cbwin_W"] / 2 + 6)
    dim_v(sp, ox - P["win_L"] / 2, oy - P["win_W"] / 2, oy + P["win_W"] / 2, ox - P["win_L"] / 2 + 6)
    text(sp, "POCKET 128.30 x 86.00 x 6.50 deep (plate seat, R3)", ox, oy + 18, 2.2, "01-TEXT-NOTE", "MC")
    text(sp, "THRU WINDOW 120 x 82 (imaging)", ox, oy + 12, 2.2, "01-TEXT-NOTE", "MC")
    text(sp, "LEDGE 1.50 under plate skirt", ox, oy + 6, 2.2, "01-TEXT-NOTE", "MC")
    text(sp, "4x M4 THREAD (plate clamp studs)", ox, oy - 2, 2.2, "01-TEXT-NOTE", "MC")
    text(sp, "A1 corner", ox - P["win_L"] / 2 + 3, oy + P["win_W"] / 2 - 3, 2.0, "01-TEXT-NOTE", "TL")


def draw_sk(sp, ox, oy):
    outline(sp, ox, oy, "SK-THRU")
    rrect(sp, ox, oy, P["win_L"], P["win_W"], P["win_r"], "SK-THRU")
    studs(sp, ox, oy, "SK-THRU", P["stud_hole"])
    overall_dims(sp, ox, oy)
    stud_dims(sp, ox, oy)
    dim_h(sp, ox - P["win_L"] / 2, ox + P["win_L"] / 2, oy - P["win_W"] / 2, oy - P["win_W"] / 2 + 6)
    dim_v(sp, ox - P["win_L"] / 2, oy - P["win_W"] / 2, oy + P["win_W"] / 2, ox - P["win_L"] / 2 + 6)
    text(sp, "Window = plate footprint + 0.5 mm", ox, oy + 6, 2.4, "01-TEXT-NOTE", "MC")
    text(sp, "aligns pins to wells (+/-0.25 mm)", ox, oy, 2.4, "01-TEXT-NOTE", "MC")
    text(sp, "bonded under F0", ox, oy - 6, 2.4, "01-TEXT-NOTE", "MC")


def pins_all():
    for c in CH:
        for n in c["nodes"].values():
            yield n["pin"]


def draw_f0(sp, ox, oy):
    outline(sp, ox, oy, "F0-THRU")
    studs(sp, ox, oy, "F0-THRU", P["stud_hole"])
    for (x, y) in pins_all():
        circ(sp, ox + x, oy + y, P["pin_hole"], "F0-THRU")
    for c in CH:
        for lp in c["loops"]:
            vx, vy = lp["valve"]
            circ(sp, ox + vx, oy + vy, P["stem_recess_d"], "F0-POCKET-1.0-TOP")
    rrect(sp, ox, oy, P["fg_L"], P["fg_W"], P["fg_r"], "04-HIDDEN")
    overall_dims(sp, ox, oy)
    stud_dims(sp, ox, oy)
    text(sp, "160x d0.80 THRU (pins)   80x d1.8 x1.0 deep TOP (valve stem)", ox, oy - P["outer_W"] / 2 + 4, 2.0, "01-TEXT-NOTE", "MC")
    text(sp, "face gasket FG bonded to underside (dashed)", ox, oy - P["outer_W"] / 2 + 8.5, 2.0, "01-TEXT-NOTE", "MC")


def draw_fg(sp, ox, oy):
    rrect(sp, ox, oy, P["fg_L"], P["fg_W"], P["fg_r"], "FG-CUT")
    for (x, y) in pins_all():
        circ(sp, ox + x, oy + y, P["fg_hole"], "FG-CUT")
    overall_dims(sp, ox, oy, P["fg_L"], P["fg_W"])
    c0 = CH[0]["nodes"]["TI"]["pin"]
    dim_h(sp, ox - P["fg_L"] / 2, ox + c0[0], oy + c0[1], oy + P["fg_W"] / 2 + 6)
    dim_v(sp, ox + c0[0], oy + c0[1], oy + P["fg_W"] / 2, ox - P["fg_L"] / 2 - 4)
    text(sp, "160x d0.50 (stretch-seal on 0.794 pins)", ox, oy - P["fg_W"] / 2 - 18, 2.4, "01-TEXT-NOTE", "MC")
    text(sp, "No holes over gel wells B1/B3, observation", ox, oy - P["fg_W"] / 2 - 22, 2.4, "01-TEXT-NOTE", "MC")
    text(sp, "window or unused wells -> sealed blind", ox, oy - P["fg_W"] / 2 - 26, 2.4, "01-TEXT-NOTE", "MC")


def draw_f1(sp, ox, oy):
    outline(sp, ox, oy, "F1-THRU")
    studs(sp, ox, oy, "F1-THRU", P["stud_hole"])
    for (x, y) in pins_all():
        circ(sp, ox + x, oy + y, P["pin_hole"], "F1-THRU")
    for c in CH:
        for lp in c["loops"]:
            vx, vy = lp["valve"]
            dx, dy = lp["drain"]
            circ(sp, ox + vx, oy + vy, P["stem_hole"], "F1-THRU")
            for fx, fy in lp["flow_holes"]:
                circ(sp, ox + fx, oy + fy, P["flow_hole"], "F1-THRU")
            circ(sp, ox + dx, oy + dy, P["drain_hole"], "F1-THRU")
            circ(sp, ox + vx, oy + vy, P["valve_seat_d"], "F1-POCKET-0.3-TOP")
            hslot(sp, ox + lp["ch_from"][0], ox + lp["ch_to"][0], oy + vy, P["ch_w"], "F1-POCKET-0.5-BOTTOM")
    overall_dims(sp, ox, oy)
    stud_dims(sp, ox, oy)
    text(sp, "THRU: 160x d0.80 pins, 80x d0.80 drain, 80x d1.0 stem, 160x d0.60 flow", ox, oy - P["outer_W"] / 2 + 8.5, 2.0, "01-TEXT-NOTE", "MC")
    text(sp, "TOP: 80x d4.0 x0.3 valve seat   BOTTOM: 80x 0.6 wide x0.5 deep return channel", ox, oy - P["outer_W"] / 2 + 4, 2.0, "01-TEXT-NOTE", "MC")


def draw_f2(sp, ox, oy):
    outline(sp, ox, oy, "F2-THRU")
    studs(sp, ox, oy, "F2-THRU", P["stud_hole"])
    s = res_size()
    for c in CH:
        for n in c["nodes"].values():
            rx, ry = n["res"]
            rrect(sp, ox + rx, oy + ry, s, s, P["res_r"], "F2-THRU")
    for (x, y) in P["cover_screws"]:
        circ(sp, ox + x, oy + y, P["cover_screw_tap"], "F2-TAP-M3")
    overall_dims(sp, ox, oy)
    stud_dims(sp, ox, oy)
    # reservoir pattern dims (first chip)
    a = CH[0]["nodes"]["TI"]["res"]
    b = CH[0]["nodes"]["TO"]["res"]
    dim_h(sp, ox + a[0], ox + b[0], oy + a[1] + s / 2, oy + a[1] + s / 2 + 5)
    dim_h(sp, ox + a[0] - s / 2, ox + a[0] + s / 2, oy + a[1] - s / 2, oy + a[1] - s / 2 - 3.5)
    dim_v(sp, ox - P["outer_L"] / 2, oy + a[1], oy + P["outer_W"] / 2, ox - P["outer_L"] / 2 - 4)
    dim_h(sp, ox - P["outer_L"] / 2, ox + a[0], oy + P["outer_W"] / 2, oy + P["outer_W"] / 2 + 12)
    text(sp, "160x POCKET 5.55 x 5.55 R1.0 THRU, grid 6.75 (16 x 10)", ox, oy - P["outer_W"] / 2 + 8.5, 2.0, "01-TEXT-NOTE", "MC")
    text(sp, "8x M3 thread / insert (cover screws)   walls 1.20", ox, oy - P["outer_W"] / 2 + 4, 2.0, "01-TEXT-NOTE", "MC")


def draw_cg(sp, ox, oy):
    cy = 2.25
    rrect(sp, ox, oy + cy, P["cg_L"], P["cg_W"], P["cg_r"], "CG-CUT")
    rrect(sp, ox, oy + cy, P["cg_L"] + 0.0, P["cg_W"], P["cg_r"], "MEM-CUT")
    for c in CH:
        for n in c["nodes"].values():
            rx, ry = n["res"]
            circ(sp, ox + rx, oy + ry, P["cg_hole"], "CG-CUT")
    overall_dims(sp, ox, oy, P["cg_L"], P["cg_W"], cy)
    text(sp, "CG: silicone 0.5 mm, 160x d2.0 (one per reservoir)", ox, oy - 58, 2.4, "01-TEXT-NOTE", "MC")
    text(sp, "MEM: PTFE 0.2 um hydrophobic membrane,", ox, oy - 62.5, 2.4, "01-TEXT-NOTE", "MC")
    text(sp, "same outline, NO holes (sterile gas barrier)", ox, oy - 67, 2.4, "01-TEXT-NOTE", "MC")
    text(sp, "Outline centred 2.25 above plate centre (row P unused)", ox, oy - 71.5, 2.2, "01-TEXT-NOTE", "MC")


def draw_cvr(sp, ox, oy):
    rrect(sp, ox, oy, P["cover_L"], P["cover_W"], P["cover_r"], "CVR-THRU")
    for c in CH:
        for n in c["nodes"].values():
            px, py = n["port"]
            circ(sp, ox + px, oy + py, P["port_hole"], "CVR-THRU")
        text(sp, c["id"], ox + c["cx"], oy + c["cy"], 1.5, "CVR-ENGRAVE-0.2", "MC")
    for (x, y) in P["cover_screws"]:
        circ(sp, ox + x, oy + y, P["cover_screw_clear"], "CVR-THRU")
    # I / O column marks
    for k in range(P["n_chip_cols"]):
        c = CH[k]
        text(sp, "IN", ox + c["cx"] - 3.375, oy + 38.5, 1.6, "CVR-ENGRAVE-0.2", "MC")
        text(sp, "OUT", ox + c["cx"] + 3.375, oy + 38.5, 1.6, "CVR-ENGRAVE-0.2", "MC")
    text(sp, "IN = inlet node (blue tubing)   OUT = outlet node (red tubing)   V2", ox, oy - 40.5, 2.0, "CVR-ENGRAVE-0.2", "MC")
    text(sp, "A1", ox - P["cover_L"] / 2 + 4, oy + P["cover_W"] / 2 - 4, 2.5, "CVR-ENGRAVE-0.2", "TL")
    overall_dims(sp, ox, oy, P["cover_L"], P["cover_W"])
    a = CH[0]["nodes"]["TI"]["port"]
    b = CH[0]["nodes"]["TO"]["port"]
    dim_h(sp, ox - P["cover_L"] / 2, ox + a[0], oy + P["cover_W"] / 2, oy + P["cover_W"] / 2 + 6)
    dim_h(sp, ox + a[0], ox + b[0], oy + P["cover_W"] / 2, oy + P["cover_W"] / 2 + 12)
    dim_v(sp, ox + P["cover_L"] / 2, oy + a[1], oy + P["cover_W"] / 2, ox + P["cover_L"] / 2 + 6)
    text(sp, "160x d1.25 THRU (18G coupler press-fit)  8x d3.4 THRU", ox, oy - P["cover_W"] / 2 - 18, 2.2, "01-TEXT-NOTE", "MC")


def build(doc, ox, oy):
    sp = doc.modelspace()
    frame(sp, ox, oy, "Sheet 1 - Lid stack parts (manufacturing views)", 1, 4, "1:1 (plot A1)")
    cols = [115, 320, 525, 730]
    ytop, ybot = 440, 245
    parts = [
        (draw_cb, "1", "CARRIER BASE (plate holder)", "Al 6061 anodised (or PC), 8.0 mm  - qty 1", cols[0], ytop),
        (draw_sk, "2", "SKIRT / ALIGNMENT FRAME", "PMMA or PC, 4.0 mm - bonded to F0 - qty 1", cols[1], ytop),
        (draw_f0, "3", "F0  SEALING PLATE", "PMMA / PC, 2.0 mm - qty 1", cols[2], ytop),
        (draw_fg, "4", "FG  FACE GASKET", "Pt-cured silicone, Shore A 30-40, 1.0 mm - qty 1", cols[3], ytop),
        (draw_f1, "5", "F1  CHANNEL / VALVE-SEAT PLATE", "PMMA / PC, 2.0 mm - bonded F0+F1+F2 - qty 1", cols[0], ybot),
        (draw_f2, "6", "F2  RESERVOIR BLOCK (160 compartments)", "PMMA / PC, 16.0 mm (or 4 x 4 mm laminated) - qty 1", cols[1], ybot),
        (draw_cg, "7", "CG  COVER GASKET  +  MEM  MEMBRANE", "silicone 0.5 mm  /  PTFE 0.2 um - qty 1 each", cols[2], ybot),
        (draw_cvr, "8", "CVR  PNEUMATIC COVER (160 ports)", "PC or PMMA, 6.0 mm - qty 1", cols[3], ybot),
    ]
    for fn, num, name, spec, cx, cy in parts:
        fn(sp, ox + cx, oy + cy)
        part_label(sp, ox + cx, oy + cy, num, name, spec, oy + cy + P["outer_W"] / 2 + 12)
    # stack table + key notes (bottom-left)
    rows = [["#", "Layer", "Thk", "Material", "Function"],
            ["8", "CVR cover", "6.0", "PC/PMMA", "160 gas ports, 18G couplers -> node bank"],
            ["7b", "MEM membrane", "0.15", "PTFE 0.2 um", "sterile barrier, liquid stop"],
            ["7a", "CG cover gasket", "0.5", "silicone", "isolates each reservoir headspace"],
            ["6", "F2 reservoir block", "16.0", "PMMA/PC", "160 x ~480 uL compartments (4 per chip)"],
            ["5", "F1 channel plate", "2.0", "PMMA/PC", "reservoir floor, return channel, valve seat"],
            ["3", "F0 sealing plate", "2.0", "PMMA/PC", "pin guide, seals F1 channels"],
            ["4", "FG face gasket", "1.0", "silicone", "seals EVERY well individually"],
            ["2", "SK skirt frame", "4.0", "PMMA/PC", "aligns lid to plate"],
            ["-", "OrganoPlate 3-lane 40", "14.4", "-", "verify height"],
            ["1", "CB carrier base", "8.0", "Al/PC", "holds plate, imaging window"]]
    text(sp, "STACK (top -> bottom)   F0+F1+F2(+SK) bonded = reservoir lid;  CG+MEM+CVR = removable cover (8x M3)", ox + 25, oy + 160, 3.0, "01-TEXT", "BL")
    table(sp, ox + 25, oy + 155, [10, 42, 12, 26, 80], 9.5, rows, h=2.4)
    notes = (
        "KEY RULES\\P"
        "1. Plate grid = ANSI/SLAS 384 (4.50 mm pitch, A1 at -51.75/+33.75 from plate centre). "
        "V1 file used 4.565 mm -> measure A1-A24 (should be 103.5 mm) before cutting.\\P"
        "2. Every perfusion well gets its own sealed compartment: TI/BI (inlets, left half of chip) and TO/BO "
        "(outlets, right half). Inlet and outlet liquids never share a cavity.\\P"
        "3. Pins: 1/32in (0.794 mm) PEEK, glued flush with F1 top, tip 8.0 mm below plate top. "
        "Inlet pins = capillary flow resistors (see sheet 4). Pins offset 0.5 mm from well centre to the chip corner.\\P"
        "4. Gel wells (B1/B3), observation window and unused wells are sealed blind by FG (no ECM wash-out).\\P"
        "5. Coordinates of every hole are in the geometry on the manufacturing layers (<PART>-THRU/-POCKET-depth-face/-TAP) "
        "and in the node map (sheet 4 / CSV)."
    )
    mtext(sp, notes, ox + 230, oy + 158, 2.5, 380, "01-TEXT")
