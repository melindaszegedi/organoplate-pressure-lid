"""V3 sheet 1 - pneumatic layers above the membrane (M1a, M1b, B1, G1, PCB-S, G2), 1:1."""
from dxfkit import rrect, circ, line, text, mtext, dim_h, dim_v, table
from dxfkit3 import frame3, paint, outline_entity, draw_prim, NET_TXT
from v2geom import P
from v3geom import P3, Q, CH3, CY, CX, RISERS
import v3shapes as S

L, W = P3["L"], P3["W"]


def label(sp, ox, oy, num, name, spec, h_extra=0.0):
    top = oy + W / 2 + 12 + h_extra
    text(sp, f"{num}  {name}", ox - L / 2, top + 6, 4.0, "01-TEXT", "BL")
    text(sp, spec, ox - L / 2, top, 2.4, "01-TEXT-NOTE", "BL")


def overall(sp, ox, oy):
    dim_h(sp, ox - L / 2, ox + L / 2, oy - W / 2, oy - W / 2 - 8)
    dim_v(sp, ox - L / 2, oy - W / 2, oy + W / 2, ox - L / 2 - 8)


def screw_dims(sp, ox, oy):
    xs = sorted({x for x, _ in P3["screws"]})
    ys = sorted({y for _, y in P3["screws"]})
    dim_h(sp, ox + xs[0], ox + xs[-1], oy + ys[-1], oy + W / 2 + 4)
    dim_v(sp, ox + xs[-1], oy + ys[0], oy + ys[-1], ox + L / 2 + 5)


def note(sp, ox, oy, lines, dy=0.0):
    for i, s in enumerate(lines):
        text(sp, s, ox, oy - W / 2 - 15 - 4.2 * i - dy, 2.2, "01-TEXT-NOTE", "MC")


def draw_m1a(sp, ox, oy):
    outline_entity(sp, ox, oy, "M1A-THRU")
    paint(sp, S.layer_m1a(), ox, oy, "M1A-THRU")
    # V2 cover-gasket outline and its compartment holes for reference (not cut)
    rrect(sp, ox, oy + 2.25, P["cg_L"], P["cg_W"], P["cg_r"], "04-HIDDEN")
    overall(sp, ox, oy)
    screw_dims(sp, ox, oy)
    c = CH3[0]
    a = c["to_branch"][0]
    dim_h(sp, ox - L / 2, ox + a[0], oy + a[1], oy + W / 2 + 10)
    dim_h(sp, ox + CX[0] + 2 * Q, ox + CX[1] + 2 * Q, oy + P3["y_to_header"], oy + P3["y_to_header"] + 6)
    for name in ("TO-L", "TO-R", "BO-L", "BO-R"):
        x, y, _, _ = RISERS[name]
        text(sp, name, ox + x + (2.0 if x < 0 else -2.0), oy + y + (2.4 if y > 0 else -2.4), 1.8, "71-NET-NOTE",
             "ML" if x < 0 else "MR")


def draw_m1b(sp, ox, oy):
    outline_entity(sp, ox, oy, "M1B-THRU")
    paint(sp, S.layer_m1b(), ox, oy, "M1B-THRU")
    overall(sp, ox, oy)
    c = CH3[0]
    x, y = c["node_hole"]["TI"]
    dim_h(sp, ox - L / 2, ox + x, oy + y, oy + W / 2 + 6)
    dim_v(sp, ox + x, oy + y, oy + W / 2, ox - L / 2 - 3)


def draw_b1(sp, ox, oy):
    outline_entity(sp, ox, oy, "B1-THRU")
    paint(sp, S.layer_b1(), ox, oy, "B1-THRU")
    overall(sp, ox, oy)
    c = CH3[0]
    x, y = c["pocket"]["TI"]
    dim_h(sp, ox + x - P3["pocket_w"] / 2, ox + x + P3["pocket_w"] / 2, oy + y + P3["pocket_h"] / 2, oy + W / 2 + 5)
    dim_v(sp, ox + x + P3["pocket_w"] / 2, oy + y - P3["pocket_h"] / 2, oy + y + P3["pocket_h"] / 2, ox + x + P3["pocket_w"] / 2 + 4)
    dim_h(sp, ox - L / 2, ox + x - P3["pocket_w"] / 2, oy + y, oy + W / 2 + 10)


def draw_g1(sp, ox, oy):
    outline_entity(sp, ox, oy, "G1-CUT")
    paint(sp, S.layer_g1(), ox, oy, "G1-CUT", colors=False)
    overall(sp, ox, oy)


def draw_pcbs(sp, ox, oy):
    outline_entity(sp, ox, oy, "PCBS-OUTLINE", tab=True)
    paint(sp, S.layer_pcbs(), ox, oy, "PCBS-OUTLINE", drill_layer="PCBS-DRILL")
    for net, g in S.sensors():
        draw_prim(sp, S.prim_of(g), ox, oy, "PCBS-SENSOR-BOTTOM")
    tw, tl = P3["tab"]
    text(sp, "TAB: CS logic, reference sensor", ox, oy - W / 2 - tl / 2 + 2.2, 1.8, "01-TEXT-NOTE", "MC")
    text(sp, "(open to air), FFC to PCB-V", ox, oy - W / 2 - tl / 2 - 1.6, 1.8, "01-TEXT-NOTE", "MC")
    dim_h(sp, ox - L / 2, ox + L / 2, oy + W / 2, oy + W / 2 + 6)
    dim_v(sp, ox + L / 2, oy - W / 2 - tl, oy + W / 2, ox + L / 2 + 6)
    dim_h(sp, ox - tw / 2, ox + tw / 2, oy - W / 2 - tl, oy - W / 2 - tl - 6)


def draw_g2(sp, ox, oy):
    outline_entity(sp, ox, oy, "G2-CUT")
    paint(sp, S.layer_g2(), ox, oy, "G2-CUT", drill_layer="G2-CUT", colors=False)
    overall(sp, ox, oy)


def build(doc, ox, oy, n_sheets=5):
    sp = doc.modelspace()
    frame3(sp, ox, oy, "Sheet 1 - Pneumatic layers above the membrane (1:1)", 1, n_sheets, "1:1 (plot A1)")
    cols = [ox + 150, ox + 420, ox + 690]
    rt, rb = oy + 420, oy + 210
    parts = [
        (draw_m1a, "1", "M1a  CHAMBER LAYER", "cast acrylic 2.0 mm, laser cut - qty 1 - bonded to M1b", cols[0], rt, 8,
         ["Slots join the 20 TO / 20 BO compartments of a zone into one chamber",
          "(red = TO, magenta = BO). Green holes: 80 inlet node passages d1.5.",
          "Dashed: V2 cover gasket / membrane outline - slots stay >= 1.15 mm inside."]),
        (draw_m1b, "2", "M1b  CHAMBER CAP", "cast acrylic 3.0 mm, laser cut - qty 1", cols[1], rt, 0,
         ["80x d1.5 node passages, 4x d1.5 chamber risers, 8x d3.4 studs"]),
        (draw_b1, "3", "B1  BUFFER BLOCK (80 pockets)", "cast acrylic 3 x 4.0 mm, laser cut, bonded - qty 3 identical", cols[2], rt, 6,
         ["80 pockets 12.30 x 5.55 R1.0 = 0.81 mL each: one buffer per inlet compartment",
          "(top half of a chip = TI, bottom half = BI). Walls 1.20. Bond the 3 sheets on M3 rods."]),
        (draw_g1, "4", "G1  POCKET GASKET", "Pt-cured silicone 0.5 mm, Shore A 40 - qty 1", cols[0], rb, 0,
         ["Same cut as B1. Seals every pocket to the sensor board."]),
        (draw_pcbs, "5", "PCB-S  SENSOR BOARD", "FR4 4-layer 1.6 mm, ENIG, filled + capped vias in the pocket area - qty 1", cols[1], rb, 0,
         ["80x Infineon DPS368 on the BOTTOM side, each inside its own pocket (dashed).",
          "160x d1.2: fill-restrictor exit (under each valve) and bleed entry per node.",
          "No components on the top side (G2 seals there). Conformal coat the bottom."]),
        (draw_g2, "6", "G2  MANIFOLD GASKET", "Pt-cured silicone 0.5 mm, Shore A 40 - qty 1", cols[2], rb, 0,
         ["160x d1.2 node holes, 4x d2.0 chamber risers, 8x d3.4 studs"]),
    ]
    for fn, num, name, spec, cx, cy, hx, notes in parts:
        fn(sp, cx, cy)
        label(sp, cx, cy, num, name, spec, h_extra=hx)
        note(sp, cx, cy, notes, dy=(P3["tab"][1] + 4 if fn is draw_pcbs else 0))
    # legend + stack notes
    lx, ly = ox + 25, oy + 118
    text(sp, "NET COLOURS (drawing only - cut every contour on its part layer)", lx, ly, 2.8, "01-TEXT", "BL")
    items = [(1, "TO chambers (left / right zone)"), (6, "BO chambers (left / right zone)"),
             (3, "inlet node passages (one per TI / BI compartment)"), (8, "M3 studs")]
    for i, (col, s) in enumerate(items):
        yy = ly - 7 - 5.5 * i
        line(sp, (lx, yy), (lx + 12, yy), "71-NET-NOTE", {"color": col, "lineweight": 50})
        text(sp, s, lx + 15, yy, 2.3, "01-TEXT", "ML")
    mtext(sp, "STACK ON TOP OF THE V2 MEMBRANE (bottom -> top)\\P"
              "M1a + M1b (bonded) -> B1 (3 sheets bonded) -> G1 -> PCB-S -> G2 -> M2 valve manifold (sheet 2) -> valves -> PCB-V.\\P"
              "Everything below the membrane (F0/F1/F2 reservoir lid, pins, face gasket, cover gasket, membrane) is the V2 design "
              "unchanged - use the V2 drawing and fabrication pack for those parts.\\P"
              "8 M3 studs into the V2 F2 inserts clamp the whole stack; nut on M2, 17.8 mm spacer, valve board, nut.",
          lx + 0, ly - 35, 2.4, 555, "01-TEXT")
