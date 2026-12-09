"""V3 sheet 4 - pneumatic / fluidic schematic (P&ID) of the valve-deck system."""
from dxfkit import rrect, rect, circ, line, pline, text, mtext, arrow_head
from dxfkit3 import frame3
from sheet3_pid import (valve32, check_valve, regulator, sensor, filt, restrictor, buffer_vol, vent,
                        compartment, zigzag)
from v3geom import P3, PURGE

GAS, LIQ, ELEC, SYM, INL, OUTL = "50-PID-GAS", "51-PID-LIQUID", "52-PID-ELEC", "53-PID-SYMBOL", "54-PID-INLET", "55-PID-OUTLET"
BASE = "04-HIDDEN"


def valve22(sp, x, y, tag, note="", layer=SYM):
    """2/2 normally closed solenoid valve, flow left -> right."""
    rect(sp, x - 5, y - 4, x + 5, y + 4, layer)
    line(sp, (x - 5, y), (x - 1.5, y), layer)
    line(sp, (x + 1.5, y), (x + 5, y), layer)
    line(sp, (x - 1.5, y + 2.2), (x - 1.5, y - 2.2), layer, {"lineweight": 50})
    line(sp, (x + 1.5, y + 2.2), (x + 1.5, y - 2.2), layer, {"lineweight": 50})
    rect(sp, x + 5, y - 3, x + 9, y + 3, layer)
    line(sp, (x + 5, y - 3), (x + 9, y + 3), layer)
    text(sp, tag, x, y + 6.5, 2.4, "01-TEXT", "MC")
    if note:
        text(sp, note, x + 2, y - 7.5, 2.0, "01-TEXT-NOTE", "MC")


def box_node(sp, x, y, tag, note, lay):
    """Compact V2-type node (3/2 valve + 5 mL buffer + sensor) as one box."""
    rrect(sp, x, y, 46, 14, 2, lay)
    text(sp, tag, x - 21, y + 2.5, 2.4, "01-TEXT", "ML")
    text(sp, note, x - 21, y - 2.8, 1.9, "01-TEXT-NOTE", "ML")


def build(doc, ox, oy, n_sheets=5):
    sp = doc.modelspace()
    frame3(sp, ox, oy, "Sheet 4 - Valve-deck system: pneumatic & fluidic schematic", 4, n_sheets, "NTS (schematic)")

    def X(v):
        return ox + v

    def Y(v):
        return oy + v

    # ---------------- control box outline (outside the incubator)
    rect(sp, X(25), Y(95), X(330), Y(545), "16-CHIP-OUTLINE")
    text(sp, "CONTROL BOX - OUTSIDE THE INCUBATOR (bench or a shelf next to it)", X(28), Y(541), 2.8, "01-TEXT", "TL")
    # gas supply chain
    ys = Y(510)
    rrect(sp, X(45), ys, 12, 30, 4, SYM)
    text(sp, "G-1", X(45), ys + 19, 2.4, "01-TEXT", "MC")
    text(sp, "5% CO2", X(45), ys + 2, 1.9, "01-TEXT-NOTE", "MC")
    text(sp, "/ air, dry", X(45), ys - 2, 1.9, "01-TEXT-NOTE", "MC")
    line(sp, (X(51), ys), (X(70), ys), GAS)
    regulator(sp, X(75), ys, "PR-1", "manual 1.0 bar")
    line(sp, (X(80), ys), (X(98), ys), GAS)
    filt(sp, X(102), ys, "F-1", "0.2 um")
    line(sp, (X(106), ys), (X(125), ys), GAS)
    circ(sp, X(125), ys, 1.6, GAS)
    line(sp, (X(125), ys), (X(125), ys + 12), GAS)
    check_valve(sp, X(125), ys + 16, "PSV 0.8 bar")
    line(sp, (X(125), ys), (X(150), ys), GAS)
    regulator(sp, X(155), ys, "PR-2", "inlet rail 300 mbar")
    line(sp, (X(160), ys), (X(300), ys), INL, {"lineweight": 70})
    text(sp, "INLET RAIL (feeds N1-N4)", X(200), ys + 3, 2.4, "01-TEXT", "BL")
    line(sp, (X(125), ys), (X(125), Y(300)), GAS)
    regulator(sp, X(125), Y(295), "PR-3", "outlet rail 150 mbar")
    line(sp, (X(125), Y(290)), (X(125), Y(275)), OUTL, {"lineweight": 70})
    line(sp, (X(125), Y(275)), (X(300), Y(275)), OUTL, {"lineweight": 70})
    text(sp, "OUTLET RAIL (feeds N5-N8, incl. Mode R pulses)", X(160), Y(278), 2.4, "01-TEXT", "BL")
    # nodes N1..N8 (one V2 node board)
    nodes = [("N1  TI-S", "TI supply gallery, ~SP+20 mbar", INL, 470), ("N2  BI-S", "BI supply gallery, ~SP+4 mbar", INL, 440),
             ("N3  TI-B", "TI base gallery, ~SP-10 mbar", INL, 410), ("N4  BI-B", "BI base gallery, ~SP-2 mbar", INL, 380),
             ("N5  TO-L", "TO chamber, left zone", OUTL, 245), ("N6  BO-L", "BO chamber, left zone", OUTL, 215),
             ("N7  TO-R", "TO chamber, right zone", OUTL, 185), ("N8  BO-R", "BO chamber, right zone", OUTL, 155)]
    ends = {}
    for tag, note, lay, yy in nodes:
        box_node(sp, X(250), Y(yy), tag, note, lay)
        rail_y = ys if lay == INL else Y(275)
        line(sp, (X(240), rail_y), (X(240), Y(yy) + 7), lay)
        ends[tag.split()[1]] = (X(273), Y(yy))
    text(sp, "N1-N8 = one V2 node board:", X(28), Y(306), 2.2, "01-TEXT-NOTE", "ML")
    text(sp, "SMC S070 3/2 valve + 5 mL", X(28), Y(301), 2.2, "01-TEXT-NOTE", "ML")
    text(sp, "buffer + ABP2 sensor each", X(28), Y(296), 2.2, "01-TEXT-NOTE", "ML")
    text(sp, "(V2 needed 20 such boards)", X(28), Y(291), 2.2, "01-TEXT-NOTE", "ML")
    # one node detail
    rect(sp, X(35), Y(215), X(200), Y(247), "16-CHIP-OUTLINE")
    text(sp, "typical box node (as V2 sheet 3)", X(38), Y(243), 2.2, "01-TEXT", "TL")
    line(sp, (X(45), Y(239)), (X(45), Y(227)), INL)
    restrictor(sp, X(45), Y(233), "RS-S", vertical=True)
    line(sp, (X(45), Y(227)), (X(66), Y(227)), INL)
    valve32(sp, X(72), Y(227), "V", "3/2 PWM")
    line(sp, (X(72), Y(223)), (X(72), Y(218)), GAS)
    vent(sp, X(72), Y(218), "vent")
    line(sp, (X(78), Y(227)), (X(120), Y(227)), INL, {"lineweight": 50})
    sensor(sp, X(105), Y(237), "PT")
    line(sp, (X(105), Y(227)), (X(105), Y(233)), INL)
    buffer_vol(sp, X(130), Y(227), "BV 5 mL")
    line(sp, (X(137), Y(227)), (X(190), Y(227)), INL, {"lineweight": 50})
    text(sp, "-> tube to the lid", X(160), Y(230), 2.0, "01-TEXT-NOTE", "BL")
    # controller
    rect(sp, X(35), Y(105), X(200), Y(140), SYM)
    mtext(sp, "CONTROLLER  Teensy 4.1\\P"
              "box nodes: PID ~100 Hz on the 8 S070 valves\\P"
              "lid nodes: SPI to 80 sensors (50 Hz), pulse-on-demand\\P"
              "to 80 lid valves via PCB-V shift-register drivers\\P"
              "PSU 24 V (box valves) + 12 V (lid valve pulses) + 3.3 V",
          X(38), Y(137), 2.2, 160, "01-TEXT")
    pline(sp, [(X(200), Y(122)), (X(395), Y(122))], ELEC, extra={"lineweight": 35})
    text(sp, "1 cable: 12 V, 3.3 V, GND, SPI, latch, CS clock (16-way)", X(205), Y(125), 2.2, "01-TEXT-NOTE", "BL")

    # ---------------- incubator wall
    line(sp, (X(345), Y(90)), (X(345), Y(550)), "03-CENTER", {"ltscale": 2.0, "lineweight": 70})
    text(sp, "INCUBATOR WALL / DOOR PORT: 8 tubes (2 mm PU) + 1 cable  (V2: 160 tubes)", X(349), Y(552), 2.6, "01-TEXT", "BL")

    # ---------------- lid (inside)
    rect(sp, X(395), Y(95), X(825), Y(545), "16-CHIP-OUTLINE")
    text(sp, "PRESSURE LID V3 (inside the incubator, 37 C)", X(398), Y(541), 2.8, "01-TEXT", "TL")
    gal = {"TI-S": (Y(520), INL, "TI-S supply gallery (M2-L2)"), "TI-B": (Y(510), BASE, "TI-B base gallery (M2-L5)"),
           "BI-S": (Y(500), INL, "BI-S supply gallery (M2-L2)"), "BI-B": (Y(490), BASE, "BI-B base gallery (M2-L5)")}
    for i, (key, (yy, lay, lab)) in enumerate(gal.items()):
        line(sp, (X(410), yy), (X(640), yy), lay, {"lineweight": 50})
        text(sp, lab, X(643), yy, 2.0, "01-TEXT-NOTE", "ML")
        ex, ey = ends[key]
        xj = X(356 + 7 * i)
        pline(sp, [(ex, ey), (xj, ey), (xj, yy), (X(410), yy)], lay)
    for key, xx in (("TI-B", X(418)), ("BI-B", X(426))):
        yy = gal[key][0]
        circ(sp, xx, yy, 1.4, BASE)
        line(sp, (xx, yy), (xx, yy + 7), GAS)
        restrictor(sp, xx, yy + 3.5, "", vertical=True)
        arrow_head(sp, (xx, yy + 9.5), (xx, yy + 7), 1.8, GAS)
    text(sp, "purge bleeds to air", X(430), Y(527), 1.9, "01-TEXT-NOTE", "BL")

    def junction(x, y, lay):
        circ(sp, x, y, 1.4, lay)

    def inlet_node(x0, gs, gb, tag):
        ys_, yb_ = gal[gs][0], gal[gb][0]
        yv = Y(445)
        junction(x0, ys_, INL)
        line(sp, (x0, ys_), (x0, yv), INL)
        restrictor(sp, x0, Y(470), "R_f", vertical=True)
        pline(sp, [(x0, yv), (x0 + 7, yv)], INL)
        valve22(sp, x0 + 12, yv, "V-" + tag, "2/2 NC  Lee LHD")
        xn = x0 + 40
        line(sp, (x0 + 17, yv), (xn, yv), INL, {"lineweight": 50})
        junction(xn, yv, INL)
        # bleed up to the base gallery
        junction(xn, yb_, BASE)
        line(sp, (xn, yv), (xn, yb_), BASE)
        restrictor(sp, xn, Y(470), "R_b", vertical=True)
        # sensor
        line(sp, (xn, yv), (xn + 16, yv), INL)
        sensor(sp, xn + 20, yv, "")
        text(sp, "PT  DPS368", xn + 25, yv + 1.5, 1.9, "01-TEXT-NOTE", "BL")
        # pocket buffer and compartment
        line(sp, (xn, yv), (xn, Y(428)), INL, {"lineweight": 50})
        buffer_vol(sp, xn, Y(423.5), "0.81 mL")
        text(sp, "B1 pocket", xn + 9, Y(423.5), 1.9, "01-TEXT-NOTE", "ML")
        line(sp, (xn, Y(419)), (xn, Y(400)), INL, {"lineweight": 50})
        line(sp, (xn - 5, Y(405)), (xn + 5, Y(405)), "45-SEC-MEMBRANE", {"lineweight": 70})
        text(sp, "membrane", xn + 6, Y(405), 1.8, "01-TEXT-NOTE", "ML")
        compartment(sp, xn, Y(386), 22, 24, 0.7, "", INL)
        text(sp, tag + " compartment", xn + 13, Y(390), 2.2, "01-TEXT", "ML")
        return xn

    xti = inlet_node(X(430), "TI-S", "TI-B", "TI")
    xbi = inlet_node(X(540), "BI-S", "BI-B", "BI")
    text(sp, "typical inlet nodes (x80):", X(655), Y(462), 2.4, "01-TEXT", "BL")
    text(sp, "valve, restrictors, buffer and", X(655), Y(457), 2.0, "01-TEXT-NOTE", "BL")
    text(sp, "sensor all on the lid", X(655), Y(453), 2.0, "01-TEXT-NOTE", "BL")
    # chip
    ycl = Y(300)
    rect(sp, X(470), ycl - 22, X(650), ycl + 22, SYM)
    text(sp, "OrganoPlate chip (x40)", X(560), ycl + 25, 2.2, "01-TEXT", "MC")
    yt, yb = ycl + 10, ycl - 10
    pline(sp, [(xti, Y(374)), (xti, Y(345)), (X(462), Y(345)), (X(462), yt), (X(700), yt)], LIQ, extra={"lineweight": 70})
    zigzag(sp, X(462), Y(340), Y(318), LIQ)
    text(sp, "pins = 65 um capillaries", X(452), Y(329), 1.9, "01-TEXT-NOTE", "MR")
    pline(sp, [(xbi, Y(374)), (xbi, Y(355)), (X(455), Y(355)), (X(455), yb), (X(700), yb)], LIQ, extra={"lineweight": 70})
    zigzag(sp, X(455), Y(340), Y(318), LIQ)
    line(sp, (X(480), ycl), (X(640), ycl), "13-WELL-GEL-SEALED", {"lineweight": 70})
    text(sp, "top lane (vascular)", X(560), yt + 2.5, 2.0, "01-TEXT-NOTE", "MC")
    text(sp, "gel", X(560), ycl + 2.5, 2.0, "01-TEXT-NOTE", "MC")
    text(sp, "bottom lane (brain side)", X(560), yb - 3.5, 2.0, "01-TEXT-NOTE", "MC")
    arrow_head(sp, (X(580), yt), (X(560), yt), 2.5, LIQ)
    arrow_head(sp, (X(580), yb), (X(560), yb), 2.5, LIQ)
    # outlet compartments, chambers, purge tees
    for (yl, tag, cham, ycomp) in ((yt, "TO", "TO-L / TO-R", Y(360)), (yb, "BO", "BO-L / BO-R", Y(225))):
        pline(sp, [(X(700), yl), (X(712), yl), (X(712), ycomp - 12)], LIQ, extra={"lineweight": 70})
        compartment(sp, X(712), ycomp, 22, 24, 0.25, "", OUTL)
        text(sp, tag + " compartment", X(700), ycomp - 16, 2.2, "01-TEXT", "MR")
        top = ycomp + 12
        line(sp, (X(712), top), (X(712), top + 16), OUTL, {"lineweight": 50})
        line(sp, (X(707), top + 5), (X(717), top + 5), "45-SEC-MEMBRANE", {"lineweight": 70})
        rect(sp, X(728), top + 10, X(800), top + 26, OUTL)
        text(sp, f"{cham} CHAMBER (M1a)", X(764), top + 20, 2.2, "01-TEXT", "MC")
        text(sp, "20 compartments of one zone", X(764), top + 14, 1.9, "01-TEXT-NOTE", "MC")
        pline(sp, [(X(712), top + 16), (X(728), top + 16)], OUTL, extra={"lineweight": 50})
        tx = X(808)
        line(sp, (X(800), top + 18), (tx, top + 18), OUTL)
        junction(tx, top + 18, OUTL)
        line(sp, (tx, top + 18), (tx, top + 28), GAS)
        restrictor(sp, tx, top + 23, "", vertical=True)
        arrow_head(sp, (tx, top + 30.5), (tx, top + 28), 1.8, GAS)
        text(sp, "purge", tx - 2, top + 31, 1.9, "01-TEXT-NOTE", "MR")
        line(sp, (tx, top + 18), (X(818), top + 18), OUTL)
    # tubes from the chamber tees back to N5-N8 (along the bottom)
    for i, key in enumerate(("TO-L", "BO-L", "TO-R", "BO-R")):
        ex, ey = ends[key]
        yy = Y(110 + 5 * i)
        pline(sp, [(ex, ey), (X(285 + 4 * i), ey), (X(285 + 4 * i), yy), (X(818), yy)], OUTL)
    line(sp, (X(818), Y(110)), (X(818), Y(390)), OUTL)
    text(sp, "4 chamber tubes TO-L, BO-L, TO-R, BO-R  (one per zone and lane)", X(560), Y(132), 2.0, "01-TEXT-NOTE", "BL")
    # Mode R return paths (check valves in the V2 F0/F1 plates)
    pline(sp, [(X(723), Y(366)), (X(735), Y(366)), (X(735), Y(410)), (xti + 11, Y(410)), (xti + 11, Y(392))], BASE)
    check_valve(sp, X(640), Y(410), "CV  TO -> TI (Mode R)", direction=-1)
    pline(sp, [(X(723), Y(231)), (X(745), Y(231)), (X(745), Y(415)), (xbi + 11, Y(415)), (xbi + 11, Y(392))], BASE)
    # legend
    lx, ly = X(405), Y(250)
    text(sp, "LEGEND", lx, ly, 2.8, "01-TEXT", "BL")
    items = [(INL, "inlet-domain gas: supply galleries, nodes"), (BASE, "base galleries / bleeds / Mode R return"),
             (OUTL, "outlet chambers"), (GAS, "supply gas, purge to air"), (LIQ, "medium"), (ELEC, "electrical")]
    for i, (lay, s) in enumerate(items):
        yy = ly - 7 - 5.5 * i
        line(sp, (lx, yy), (lx + 12, yy), lay, {"lineweight": 50})
        text(sp, s, lx + 15, yy, 2.1, "01-TEXT", "ML")
    mtext(sp, "Per-chip control in V3: flow in every lane (80 lid nodes). Chip pressure and transmural pressure are set per "
              "ZONE (2 zones x 20 chips) by the four chamber nodes.\\P"
              "Fail-safe: lid valves are normally closed; on power or gas loss the nodes bleed down through R_b and the flow stops gently.",
          X(405), Y(200), 2.1, 150, "01-TEXT")
