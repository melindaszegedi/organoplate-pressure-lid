"""V3 sheet 2 - valve manifold M2 (6 laminate layers), valve board PCB-V, Lee boss detail."""
from dxfkit import rrect, rect, circ, line, pline, text, mtext, dim_h, dim_v, arrow_head, leader
from dxfkit3 import frame3, paint, outline_entity, draw_prim, net_color
from v3geom import P3, Q, CH3, CY, CX, RISERS, PURGE, layer_depth, m2_thickness
import v3shapes as S

L, W = P3["L"], P3["W"]


def label(sp, ox, oy, num, name, spec):
    top = oy + W / 2 + 12
    text(sp, f"{num}  {name}", ox - L / 2, top + 6, 3.6, "01-TEXT", "BL")
    text(sp, spec, ox - L / 2, top, 2.2, "01-TEXT-NOTE", "BL")


def overall(sp, ox, oy):
    dim_h(sp, ox - L / 2, ox + L / 2, oy - W / 2, oy - W / 2 - 7)
    dim_v(sp, ox - L / 2, oy - W / 2, oy + W / 2, ox - L / 2 - 7)


def note(sp, ox, oy, lines, dy=0.0):
    for i, s in enumerate(lines):
        text(sp, s, ox, oy - W / 2 - 13 - 3.8 * i - dy, 2.0, "01-TEXT-NOTE", "MC")


def draw_layer(name):
    def f(sp, ox, oy):
        outline_entity(sp, ox, oy, f"M2{name}-THRU")
        paint(sp, S.m2_layer(name), ox, oy, f"M2{name}-THRU", pilot=P3["boss_pilot"])
        overall(sp, ox, oy)
        if name == "L1":
            c = CH3[0]
            x, y = c["valve"]["TI"]
            dim_h(sp, ox - L / 2, ox + x, oy + y, oy + W / 2 + 5)
            dim_v(sp, ox + x, oy + y, oy + W / 2, ox - L / 2 - 3)
            x2, y2 = c["valve"]["BI"]
            dim_h(sp, ox + x, ox + x2, oy + y2, oy + y2 - 6)
            dim_v(sp, ox + x2, oy + y2, oy + y, ox + x2 + 6)
            for rn, (rx, ry, _, net) in RISERS.items():
                text(sp, rn, ox + rx, oy + ry + (2.6 if ry > 0 else -2.6), 1.6, "71-NET-NOTE", "MC")
        if name == "L2":
            text(sp, "TI-S", ox + P3["x_tis"] - 1.5, oy + CY[2] + Q, 1.8, "71-NET-NOTE", "MR")
            text(sp, "BI-S", ox + P3["x_bis"] + 1.5, oy + CY[2] - Q, 1.8, "71-NET-NOTE", "ML")
        if name == "L5":
            text(sp, "TI-B", ox + P3["x_tib"] - 1.5, oy + CY[2] + Q + P3["base_offset"], 1.8, "71-NET-NOTE", "MR")
            text(sp, "BI-B", ox + P3["x_bib"] + 1.5, oy + CY[2] - Q - P3["base_offset"], 1.8, "71-NET-NOTE", "ML")
    return f


def draw_pcbv(sp, ox, oy):
    outline_entity(sp, ox, oy, "PCBV-OUTLINE", tab=True)
    paint(sp, S.layer_pcbv(), ox, oy, "PCBV-CUT", drill_layer="PCBV-DRILL")
    for c in CH3:
        for r in ("TI", "BI"):
            x, y = c["valve"][r]
            circ(sp, ox + x, oy + y, P3["valve_d"], "70-VALVE-REF")
    dim_h(sp, ox - L / 2, ox + L / 2, oy + W / 2, oy + W / 2 + 5)
    dim_v(sp, ox - L / 2, oy - W / 2 - P3["tab"][1], oy + W / 2, ox - L / 2 - 7)
    text(sp, "TAB: J1 to control box,", ox, oy - W / 2 - P3["tab"][1] / 2 + 2.2, 1.8, "01-TEXT-NOTE", "MC")
    text(sp, "J2 FFC to PCB-S", ox, oy - W / 2 - P3["tab"][1] / 2 - 1.6, 1.8, "01-TEXT-NOTE", "MC")


def boss_detail(sp, X, Y, s=10.0):
    """Half-section of one valve boss (TI valve of chip 01) through the L2 gallery, scale s:1.
    X, Y = sheet position of the valve axis at the M2 top face (datum)."""
    def P_(r, d):          # radius r (mm, + to the right), depth d (mm, down) -> sheet
        return (X + s * r, Y - s * d)
    T = m2_thickness()
    # layer boundaries
    d = 0.0
    for nm, th in P3["m2_layers"]:
        line(sp, P_(-5.5, d), P_(5.5, d), "03-CENTER", {"ltscale": 0.5})
        text(sp, nm, P_(-9.0, d + th / 2)[0], P_(-9.0, d + th / 2)[1], 2.4, "01-TEXT", "MR")
        d += th
    line(sp, P_(-5.5, T), P_(5.5, T), "40-SEC-OUTLINE")
    # boss profile (both sides)
    for sgn in (-1, 1):
        pts = []
        for (a, b, dia) in P3["boss"]:
            pts += [P_(sgn * dia / 2, a), P_(sgn * dia / 2, b)]
        pts += [P_(sgn * P3["fill_hole"] / 2, P3["boss"][-1][1]), P_(sgn * P3["fill_hole"] / 2, T)]
        pline(sp, pts, "40-SEC-OUTLINE", extra={"lineweight": 50})
    line(sp, P_(-P3["boss"][-1][2] / 2, P3["boss"][-1][1]), P_(-P3["fill_hole"] / 2, P3["boss"][-1][1]), "40-SEC-OUTLINE")
    line(sp, P_(P3["boss"][-1][2] / 2, P3["boss"][-1][1]), P_(P3["fill_hole"] / 2, P3["boss"][-1][1]), "40-SEC-OUTLINE")
    line(sp, P_(0, -2.0), P_(0, T + 1.0), "03-CENTER", {"ltscale": 0.5})
    # supply gallery slot in L2 (left side, along the row)
    a, b = layer_depth("L2")
    rect(sp, P_(-5.5, b)[0], P_(-5.5, b)[1], P_(-P3["boss"][2][2] / 2, a)[0], P_(-P3["boss"][2][2] / 2, a)[1],
         "54-PID-INLET", {"lineweight": 35})
    text(sp, "TI-S", P_(-4.45, (a + b) / 2)[0], P_(-4.45, (a + b) / 2)[1], 2.2, "01-TEXT", "MC")
    # fill restrictor capillary
    yb = P3["boss"][-1][1]
    rect(sp, P_(-0.397, T)[0], P_(-0.397, T)[1], P_(0.397, yb)[0], P_(0.397, yb)[1], "44-SEC-PIN")
    line(sp, P_(-0.0625, T), P_(-0.0625, yb), "44-SEC-PIN")
    line(sp, P_(0.0625, T), P_(0.0625, yb), "44-SEC-PIN")
    # valve nose (phantom)
    ins = P3["valve_ins"]
    rect(sp, P_(-3.05, 0.4)[0], P_(-3.05, 0.4)[1], P_(3.05, ins)[0], P_(3.05, ins)[1], "70-VALVE-REF")
    for dd in (1.5, 5.1):
        circ(sp, P_(-3.0, dd)[0], P_(-3.0, dd)[1], 0.6 * s, "70-VALVE-REF")
        circ(sp, P_(3.0, dd)[0], P_(3.0, dd)[1], 0.6 * s, "70-VALVE-REF")
    rect(sp, P_(-P3["valve_d"] / 2, 0)[0], P_(-P3["valve_d"] / 2, 0)[1], P_(P3["valve_d"] / 2, -2.0)[0],
         P_(P3["valve_d"] / 2, -2.0)[1], "70-VALVE-REF")
    # dimensions (right side)
    xr = P_(4.0, 0)[0]
    for (a, b, dia) in P3["boss"]:
        dim_v(sp, P_(dia / 2, a)[0], P_(dia / 2, a)[1], P_(dia / 2, b)[1], xr + 8, override={"dimlfac": 1 / s})
    dim_v(sp, P_(0.4, yb)[0], P_(0.4, yb)[1], P_(0.4, T)[1], xr + 8, override={"dimlfac": 1 / s})
    yy = P_(0, -3.5)[1]
    for i, (a, b, dia) in enumerate(P3["boss"]):
        text(sp, f"d{dia:.2f}  {a:.2f}-{b:.2f}", xr + 22, P_(0, (a + b) / 2)[1], 2.2, "01-TEXT", "ML")
    text(sp, f"d{P3['fill_hole']:.2f} x {T - yb:.1f} fill restrictor",
         xr + 22, P_(0, (yb + T) / 2)[1], 2.2, "01-TEXT", "ML")
    leader(sp, P_(-3.6, 0), P_(-6.5, -2.6), "valve flange datum = M2 top face", 2.2, side="L", arrow=1.5)
    text(sp, "DETAIL C - LEE HDI 2-PORT PLUG-IN BOSS, TI VALVE (scale 10:1)", X - 60, Y + 38, 3.0, "01-TEXT", "BL")
    notes = ("Blue: TI-S gallery slot in L2, opens only into the relief zone (Port A). Red: fill restrictor, "
             "PEEK 1/32in x 125 um ID x 5.0 mm, glued flush with the M2 bottom face. "
             "Boss per Lee drawing LCFX0300250B, cut in one plunge with Lee tool TTTA0000250B (CNC) "
             "after the six layers are bonded. Diameters and depths here are for layout: machine to the Lee "
             "drawing (O-ring seal surfaces 0.8 um Ra, no burrs; cross passages must not break into the seal "
             "transition zones). Port B leaves axially through the restrictor (Lee note: alternative passages permitted).")
    mtext(sp, notes, X - 60, Y - s * T - 10, 2.2, 150, "01-TEXT-NOTE")


def build(doc, ox, oy, n_sheets=5):
    sp = doc.modelspace()
    frame3(sp, ox, oy, "Sheet 2 - Valve manifold M2 and valve board (1:1, detail 10:1)", 2, n_sheets, "1:1 / 10:1")
    cols = [ox + 112, ox + 318, ox + 524, ox + 730]
    rt, rb = oy + 420, oy + 205
    spec = "cast acrylic, laser cut, solvent-bonded stack; bosses CNC after bonding"
    layers = [
        ("L1", "7", "M2-L1  TOP (bosses, couplers)", "2.5 mm " + spec,
         ["80x boss (pilot d5.5 laser, finish CNC), 8x d1.25 coupler press-fit,", "6x d0.80 purge capillaries"]),
        ("L2", "8", "M2-L2  SUPPLY GALLERIES", "1.5 mm " + spec,
         ["Slots cut each boss's Port A relief: TI-S (blue) -> 40 TI valves,", "BI-S (cyan) -> 40 BI valves"]),
        ("L3", "9", "M2-L3  BOSS BODY", "3.5 mm " + spec, ["80x boss, risers, studs"]),
        ("L4", "10", "M2-L4  FLOOR UNDER THE BOSSES", "1.5 mm " + spec,
         ["80x d0.80 fill restrictor (drill through L4-L6 after bonding)"]),
        ("L5", "11", "M2-L5  BASE GALLERIES", "1.5 mm " + spec,
         ["TI-B / BI-B collect the 80 node bleeds; stubs end over the bleed capillaries"]),
        ("L6", "12", "M2-L6  BOTTOM", "2.0 mm " + spec,
         ["80x d0.80 fill + 80x d0.80 bleed capillaries (PEEKsil 25 um x 2.0)"]),
    ]
    pos = [(cols[0], rt), (cols[1], rt), (cols[2], rt), (cols[3], rt), (cols[0], rb), (cols[1], rb)]
    for (name, num, title, sp_txt, notes), (cx, cy) in zip(layers, pos):
        draw_layer(name)(sp, cx, cy)
        label(sp, cx, cy, num, title, sp_txt)
        note(sp, cx, cy, notes)
    draw_pcbv(sp, cols[2], rb)
    label(sp, cols[2], rb, "13", "PCB-V  VALVE BOARD", "FR4 2-layer 1.6 mm, sits on the 160 valve pins (soldered) + 8 spacers")
    note(sp, cols[2], rb, ["10x TPIC6B595 (8-ch latched low-side driver) = 80 valves, 12 V pulse drive",
                           "8x d7 tube cut-outs, 6x d3 purge-capillary holes, phantom = valve bodies"],
         dy=P3["tab"][1])
    boss_detail(sp, cols[3] + 5, oy + 265)
