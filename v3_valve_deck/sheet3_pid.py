"""Sheet 3 - pneumatic / fluidic schematic (P&ID) of the active pressure system."""
import math
from dxfkit import rrect, rect, circ, line, pline, text, mtext, frame, arrow_head, table

GAS, LIQ, ELEC, SYM, INL, OUTL = "50-PID-GAS", "51-PID-LIQUID", "52-PID-ELEC", "53-PID-SYMBOL", "54-PID-INLET", "55-PID-OUTLET"


def valve32(sp, x, y, tag, note="", layer=SYM):
    """3/2 solenoid valve (simplified ISO-style box symbol), ports: P left, A right, R bottom."""
    rect(sp, x - 6, y - 4, x + 6, y + 4, layer)
    line(sp, (x - 6, y), (x + 2, y), layer)
    line(sp, (x + 2, y), (x + 6, y), layer)
    line(sp, (x, y - 4), (x, y - 1), layer)
    arrow_head(sp, (x + 5.5, y), (x, y), 2.0, layer)
    rect(sp, x + 6, y - 3, x + 10, y + 3, layer)          # solenoid
    line(sp, (x + 6, y - 3), (x + 10, y + 3), layer)
    text(sp, tag, x, y + 6.5, 2.4, "01-TEXT", "MC")
    if note:
        text(sp, note, x, y - 8, 2.0, "01-TEXT-NOTE", "MC")
    return (x - 6, y), (x + 6, y), (x, y - 4)


def check_valve(sp, x, y, tag, layer=SYM, direction=1):
    d = direction
    pline(sp, [(x - 3 * d, y - 3), (x - 3 * d, y + 3), (x + 2 * d, y)], layer, close=True)
    line(sp, (x + 2.5 * d, y - 3), (x + 2.5 * d, y + 3), layer, {"lineweight": 50})
    text(sp, tag, x, y + 5.5, 2.2, "01-TEXT", "MC")


def regulator(sp, x, y, tag, note):
    circ(sp, x, y, 10, SYM)
    line(sp, (x - 4, y - 4), (x + 4, y + 4), SYM)
    arrow_head(sp, (x + 4, y + 4), (x - 4, y - 4), 2.0, SYM)
    text(sp, tag, x, y + 8, 2.4, "01-TEXT", "MC")
    text(sp, note, x, y - 8.5, 2.0, "01-TEXT-NOTE", "MC")
    return (x - 5, y), (x + 5, y)


def sensor(sp, x, y, tag):
    circ(sp, x, y, 8, SYM)
    text(sp, "PT", x, y, 2.4, "01-TEXT", "MC")
    text(sp, tag, x - 5.5, y + 3, 2.0, "01-TEXT-NOTE", "MR")


def filt(sp, x, y, tag, note=""):
    pline(sp, [(x - 4, y), (x, y + 4), (x + 4, y), (x, y - 4)], SYM, close=True)
    line(sp, (x, y - 4), (x, y + 4), "04-HIDDEN")
    text(sp, tag, x, y + 6.5, 2.2, "01-TEXT", "MC")
    if note:
        text(sp, note, x, y - 7, 2.0, "01-TEXT-NOTE", "MC")
    return (x - 4, y), (x + 4, y)


def restrictor(sp, x, y, tag, vertical=False):
    if vertical:
        pline(sp, [(x - 2.5, y + 3), (x, y + 0.6), (x + 2.5, y + 3)], SYM)
        pline(sp, [(x - 2.5, y - 3), (x, y - 0.6), (x + 2.5, y - 3)], SYM)
        text(sp, tag, x + 4, y, 2.0, "01-TEXT-NOTE", "ML")
    else:
        pline(sp, [(x - 3, y + 2.5), (x - 0.6, y), (x - 3, y - 2.5)], SYM)
        pline(sp, [(x + 3, y + 2.5), (x + 0.6, y), (x + 3, y - 2.5)], SYM)
        text(sp, tag, x, y + 5, 2.0, "01-TEXT-NOTE", "MC")


def buffer_vol(sp, x, y, tag):
    rrect(sp, x, y, 14, 9, 2.5, SYM)
    text(sp, tag, x, y, 2.0, "01-TEXT", "MC")


def vent(sp, x, y, label="ATM"):
    line(sp, (x, y), (x + 6, y), GAS)
    arrow_head(sp, (x + 8, y), (x, y), 2.5, GAS)
    text(sp, label, x + 10, y, 2.2, "01-TEXT-NOTE", "ML")


def compartment(sp, x, y, w, h, fill_frac, tag, layer):
    pline(sp, [(x - w / 2, y + h / 2), (x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2)], layer)
    line(sp, (x - w / 2, y + h / 2), (x - 1.5, y + h / 2), layer)
    line(sp, (x + 1.5, y + h / 2), (x + w / 2, y + h / 2), layer)
    hh = sp.add_hatch(dxfattribs={"layer": "43-SEC-LIQUID"})
    hh.set_solid_fill(color=151)
    yl = y - h / 2 + h * fill_frac
    hh.paths.add_polyline_path([(x - w / 2 + 0.5, y - h / 2 + 0.5), (x + w / 2 - 0.5, y - h / 2 + 0.5),
                                (x + w / 2 - 0.5, yl), (x - w / 2 + 0.5, yl)], is_closed=True)
    text(sp, tag, x, y + h / 2 + 9, 2.4, "01-TEXT", "MC")


def zigzag(sp, x, y0, y1, layer):
    n = 8
    pts = [(x, y0)]
    for i in range(1, n):
        pts.append((x + (2.2 if i % 2 else -2.2), y0 + (y1 - y0) * i / n))
    pts.append((x, y1))
    pline(sp, pts, layer, extra={"lineweight": 35})


def node(sp, x0, y0, side, mirror=False):
    """One pressure node (typical). Returns node outlet point (to lid)."""
    s = -1 if mirror else 1
    lay = INL if side == "IN" else OUTL
    rail_y = y0 + 38
    vx = x0 + s * 30
    # rail drop -> restrictor -> valve P port
    line(sp, (x0, rail_y), (x0, y0), lay)
    restrictor(sp, x0, y0 + 18, "RS-S", vertical=True)
    line(sp, (x0, y0), (vx - 6 * s, y0), lay)
    p, a, r = valve32(sp, vx, y0, "V-" + side, "3/2 NC, PWM")
    # exhaust
    line(sp, r, (vx, y0 - 18), GAS)
    restrictor(sp, vx, y0 - 12, "RS-V", vertical=True)
    vent(sp, vx, y0 - 18, "VENT (filtered, in incubator)")
    # node line
    jx = vx + s * 34
    line(sp, (vx + 6 * s, y0), (jx, y0), lay, {"lineweight": 50})
    circ(sp, jx, y0, 1.6, lay)
    line(sp, (jx, y0), (jx, y0 + 12), lay)
    sensor(sp, jx, y0 + 16, "0-500 mbar" if side == "IN" else "0-50 mbar / +-10 mbar")
    line(sp, (jx, y0), (jx, y0 - 10), lay)
    buffer_vol(sp, jx, y0 - 14.5, "BV 5 mL")
    end = (jx + s * 40, y0)
    line(sp, (jx, y0), end, lay, {"lineweight": 50})
    return end, (vx, y0 + 8), (jx, y0 + 20)


def build(doc, ox, oy):
    sp = doc.modelspace()
    frame(sp, ox, oy, "Sheet 3 - Active pressure system: pneumatic & fluidic schematic", 3, 4, "NTS (schematic)")

    def X(x):
        return ox + x

    def Y(y):
        return oy + y

    # ---------------- gas supply chain (top) ----------------
    ys = Y(520)
    rrect(sp, X(40), ys, 14, 34, 5, SYM)
    text(sp, "G-1", X(40), ys + 21, 2.4, "01-TEXT", "MC")
    text(sp, "5% CO2 /", X(40), ys + 3, 2.0, "01-TEXT-NOTE", "MC")
    text(sp, "air", X(40), ys - 1, 2.0, "01-TEXT-NOTE", "MC")
    line(sp, (X(47), ys), (X(75), ys), GAS)
    regulator(sp, X(80), ys, "PR-1", "manual, 1.0 bar")
    line(sp, (X(85), ys), (X(110), ys), GAS)
    rect(sp, X(110), ys - 9, X(130), ys + 9, SYM)
    pline(sp, [(X(112), ys - 3), (X(115), ys - 1), (X(118), ys - 3), (X(121), ys - 1), (X(124), ys - 3), (X(127), ys - 1)], SYM)
    text(sp, "H-1", X(120), ys + 12, 2.4, "01-TEXT", "MC")
    text(sp, "humidifier 37C", X(120), ys - 13, 2.0, "01-TEXT-NOTE", "MC")
    line(sp, (X(130), ys), (X(156), ys), GAS)
    filt(sp, X(160), ys, "F-1", "0.2 um")
    line(sp, (X(164), ys), (X(205), ys), GAS)
    circ(sp, X(205), ys, 1.6, GAS)
    # relief
    line(sp, (X(205), ys), (X(205), ys + 14), GAS)
    check_valve(sp, X(205), ys + 18, "PSV 0.8 bar")
    # inlet rail regulator (left) and outlet rail regulator (right)
    line(sp, (X(205), ys), (X(205), Y(490)), GAS)
    line(sp, (X(205), Y(490)), (X(165), Y(490)), GAS)
    regulator(sp, X(160), Y(490), "PR-2", "INLET supply 0-600 mbar")
    line(sp, (X(155), Y(490)), (X(60), Y(490)), INL, {"lineweight": 70})
    text(sp, "INLET SUPPLY RAIL  P_S,in ~ 1.2 x max(P_IN)", X(62), Y(494), 2.6, "01-TEXT", "BL")
    line(sp, (X(205), ys), (X(560), ys), GAS)
    line(sp, (X(560), ys), (X(560), Y(490)), GAS)
    line(sp, (X(560), Y(490)), (X(575), Y(490)), GAS)
    regulator(sp, X(580), Y(490), "PR-3", "OUTLET supply 0-100 mbar")
    line(sp, (X(585), Y(490)), (X(800), Y(490)), OUTL, {"lineweight": 70})
    text(sp, "OUTLET SUPPLY RAIL  P_S,out ~ 1.2 x max(P_OUT)", X(640), Y(494), 2.6, "01-TEXT", "BL")

    # ---------------- inlet node (left) ----------------
    text(sp, "INLET NODE  (typical, x80: IN-01 ... IN-80, one per TI / BI compartment)", X(30), Y(334), 3.0, "01-TEXT", "BL")
    end_in, vin, sin = node(sp, X(70), Y(452), "IN")
    # second inlet node (BI) stacked
    end_in2, vin2, sin2 = node(sp, X(70), Y(372), "IN")
    line(sp, (X(70), Y(490)), (X(70), Y(410)), INL)
    text(sp, "IN-01 (chip 01 TI)", end_in[0] - 2, end_in[1] + 2.5, 2.2, "01-TEXT", "BR")
    text(sp, "IN-02 (chip 01 BI)", end_in2[0] - 2, end_in2[1] + 2.5, 2.2, "01-TEXT", "BR")

    # ---------------- outlet node (right, mirrored) ----------------
    text(sp, "OUTLET NODE  (typical, x80: OUT-01 ... OUT-80, one per TO / BO compartment)", X(830), Y(334), 3.0, "01-TEXT", "BR")
    end_o, vo, so = node(sp, X(790), Y(452), "OUT", mirror=True)
    end_o2, vo2, so2 = node(sp, X(790), Y(372), "OUT", mirror=True)
    line(sp, (X(790), Y(490)), (X(790), Y(410)), OUTL)
    text(sp, "OUT-01 (chip 01 TO)", end_o[0] + 2, end_o[1] + 2.5, 2.2, "01-TEXT", "BL")
    text(sp, "OUT-02 (chip 01 BO)", end_o2[0] + 2, end_o2[1] + 2.5, 2.2, "01-TEXT", "BL")

    # ---------------- lid / chip (centre) ----------------
    cxL, cxR = X(380), X(480)
    rect(sp, X(335), Y(232), X(525), Y(478), "16-CHIP-OUTLINE")
    text(sp, "PRESSURE LID - ONE CHIP (x40)", X(338), Y(474), 2.6, "01-TEXT", "TL")
    # compartments
    compartment(sp, cxL, Y(430), 24, 26, 0.7, "TI compartment", INL)
    compartment(sp, cxR, Y(430), 24, 26, 0.2, "TO compartment", OUTL)
    compartment(sp, cxL, Y(285), 24, 26, 0.7, "BI compartment", INL)
    compartment(sp, cxR, Y(285), 24, 26, 0.2, "BO compartment", OUTL)
    # membrane filters at gas entry
    for (cx, cy) in ((cxL, Y(430)), (cxR, Y(430)), (cxL, Y(285)), (cxR, Y(285))):
        line(sp, (cx - 4, cy + 13 + 3), (cx + 4, cy + 13 + 3), "45-SEC-MEMBRANE", {"lineweight": 70})
    # gas lines from nodes to compartments
    pline(sp, [end_in, (X(352), end_in[1]), (X(352), Y(460)), (cxL, Y(460)), (cxL, Y(443))], INL, extra={"lineweight": 50})
    pline(sp, [end_in2, (X(345), end_in2[1]), (X(345), Y(312)), (cxL, Y(312)), (cxL, Y(298))], INL, extra={"lineweight": 50})
    pline(sp, [end_o, (X(508), end_o[1]), (X(508), Y(460)), (cxR, Y(460)), (cxR, Y(443))], OUTL, extra={"lineweight": 50})
    pline(sp, [end_o2, (X(515), end_o2[1]), (X(515), Y(312)), (cxR, Y(312)), (cxR, Y(298))], OUTL, extra={"lineweight": 50})
    # capillary resistors and wells
    zigzag(sp, cxL, Y(417), Y(395), LIQ)
    text(sp, "R_cap (inlet pin)", cxL - 4, Y(406), 2.2, "01-TEXT", "MR")
    text(sp, "PEEK 65 um ID", cxL - 4, Y(401.5), 2.0, "01-TEXT-NOTE", "MR")
    zigzag(sp, cxL, Y(272), Y(250), LIQ)
    text(sp, "R_cap", cxL - 4, Y(261), 2.2, "01-TEXT", "MR")
    # wells (U shapes)
    for (cx, cy, tag) in ((cxL, Y(385), "A1"), (cxR, Y(385), "A3"), (cxL, Y(240), "C1"), (cxR, Y(240), "C3")):
        pline(sp, [(cx - 5, cy + 6), (cx - 5, cy - 6), (cx + 5, cy - 6), (cx + 5, cy + 6)], LIQ)
        line(sp, (cx - 5, cy + 6), (cx + 5, cy + 6), "13-WELL-GEL-SEALED", {"lineweight": 50})
        hh = sp.add_hatch(dxfattribs={"layer": "43-SEC-LIQUID"})
        hh.set_solid_fill(color=151)
        hh.paths.add_polyline_path([(cx - 4.5, cy - 5.5), (cx + 4.5, cy - 5.5), (cx + 4.5, cy + 1), (cx - 4.5, cy + 1)], is_closed=True)
        text(sp, tag + " (sealed)", cx + (7 if cx == cxR else -7), cy, 2.0, "01-TEXT-NOTE", "ML" if cx == cxR else "MR")
    line(sp, (cxL, Y(395)), (cxL, Y(383)), LIQ)
    line(sp, (cxL, Y(250)), (cxL, Y(238)), LIQ)
    # chip channels
    chip_y = [Y(352), Y(340), Y(328)]
    rect(sp, X(395), Y(320), X(465), Y(360), SYM)
    text(sp, "OrganoPlate chip", X(430), Y(364), 2.2, "01-TEXT", "MC")
    pline(sp, [(cxL, Y(379)), (cxL, Y(370)), (X(400), chip_y[0]), (X(460), chip_y[0]), (cxR, Y(370)), (cxR, Y(379))], LIQ, extra={"lineweight": 70})
    pline(sp, [(cxL, Y(246)), (cxL, Y(305)), (X(400), chip_y[2]), (X(460), chip_y[2]), (cxR, Y(305)), (cxR, Y(246))], LIQ, extra={"lineweight": 70})
    line(sp, (X(400), chip_y[1]), (X(460), chip_y[1]), "13-WELL-GEL-SEALED", {"lineweight": 70})
    text(sp, "top perfusion (vascular)", X(430), chip_y[0] + 2.5, 2.0, "01-TEXT-NOTE", "MC")
    text(sp, "gel / ECM (B1, B3 sealed)", X(430), chip_y[1] + 2.5, 2.0, "01-TEXT-NOTE", "MC")
    text(sp, "bottom perfusion (brain side)", X(430), chip_y[2] - 3.0, 2.0, "01-TEXT-NOTE", "MC")
    arrow_head(sp, (X(440), chip_y[0]), (X(420), chip_y[0]), 2.5, LIQ)
    arrow_head(sp, (X(440), chip_y[2]), (X(420), chip_y[2]), 2.5, LIQ)
    # outlet pins up into outlet compartments
    line(sp, (cxR, Y(383)), (cxR, Y(417)), LIQ, {"lineweight": 50})
    arrow_head(sp, (cxR, Y(410)), (cxR, Y(400)), 2.5, LIQ)
    text(sp, "outlet pin", cxR + 3, Y(405), 2.0, "01-TEXT-NOTE", "ML")
    line(sp, (cxR, Y(238)), (cxR, Y(272)), LIQ, {"lineweight": 50})
    arrow_head(sp, (cxR, Y(265)), (cxR, Y(255)), 2.5, LIQ)
    # return paths (Mode R)
    for yy in (Y(419), Y(274)):
        pline(sp, [(cxR - 8, yy - 1), (cxR - 8, yy - 6), (cxL + 8, yy - 6), (cxL + 8, yy - 1)], "04-HIDDEN")
        check_valve(sp, X(430), yy - 6, "CV (Mode R)", direction=-1)
    text(sp, "return path: plugged in Mode S", X(430), Y(405), 2.0, "01-TEXT-NOTE", "MC")

    # ---------------- controller (bottom) ----------------
    rect(sp, X(30), Y(95), X(300), Y(185), SYM)
    mtext(sp, "CONTROLLER\\P"
              "MCU (e.g. Teensy 4.1 / RP2040) - PID per node at ~100 Hz, PWM on each 3/2 valve\\P"
              "Valve drivers: 8-ch low-side (e.g. TPIC6B595), 20 boards x 8 = 160 valves\\P"
              "Sensors: I2C gauge sensors via TCA9548A muxes (or analog + 16-bit ADC)\\P"
              "Node board = 8 nodes = 2 chips (4 nodes each) -> 20 boards for 40 chips\\P"
              "USB -> PC software (Python): per-chip setpoints, schedules, logging, alarms",
          X(34), Y(181), 2.4, 262, "01-TEXT")
    rect(sp, X(320), Y(95), X(560), Y(185), SYM)
    mtext(sp, "PER-CHIP SETPOINTS -> NODE PRESSURES (software)\\P"
              "Q_top  -> P_TI = P_TO + Q_top x R_cap(TI) - rho g (h_TI - h_TO)\\P"
              "Q_bot  -> P_BI = P_BO + Q_bot x R_cap(BI) - rho g (h_BI - h_BO)\\P"
              "P_chip -> P_TO = P_chip - rho g h_TO,eff\\P"
              "dP_transmural -> P_BO = P_TO - dP_tm (+ level correction)\\P"
              "h = compartment levels, tracked from integrated flow (V/A).\\P"
              "R_cap measured per pin on the bench before assembly.",
          X(324), Y(181), 2.4, 232, "01-TEXT")
    # electrical links
    for pt in (vin, vin2, vo, vo2):
        pline(sp, [(pt[0] + 10, pt[1] - 8), (pt[0] + 16, pt[1] - 2)], ELEC)
        text(sp, "E", pt[0] + 17, pt[1] - 1.5, 2.0, "01-TEXT-NOTE", "ML")
    for pt in (sin, sin2, so, so2):
        pline(sp, [(pt[0] + 4, pt[1] - 4), (pt[0] + 9, pt[1] + 1)], ELEC)
        text(sp, "E", pt[0] + 10, pt[1] + 1.5, 2.0, "01-TEXT-NOTE", "ML")
    pline(sp, [(X(165), Y(185)), (X(165), Y(215)), (X(300), Y(215))], ELEC)
    text(sp, "E = valve PWM / sensor bus to every node board", X(170), Y(218), 2.2, "01-TEXT-NOTE", "BL")

    # ---------------- legend (bottom right) ----------------
    lx, ly = X(600), Y(290)
    text(sp, "LEGEND", lx, ly, 3.0, "01-TEXT", "BL")
    items = [(INL, "inlet-domain gas (IN nodes)"), (OUTL, "outlet-domain gas (OUT nodes)"),
             (GAS, "supply gas (5% CO2 / air, humidified)"), (LIQ, "liquid (medium)"),
             ("04-HIDDEN", "Mode R return path"), (ELEC, "electrical / signal")]
    for i, (lay, s) in enumerate(items):
        yy = ly - 8 - i * 6.5
        line(sp, (lx, yy), (lx + 14, yy), lay, {"lineweight": 50})
        text(sp, s, lx + 17, yy, 2.3, "01-TEXT", "ML")
    mtext(sp, "Inlet and outlet gas domains are physically separate rails, regulators, valve banks and "
              "tubing colours (blue = IN, red = OUT). A fault in one domain cannot short inlet to outlet.\\P"
              "Every gas line passes the 0.2 um PTFE membrane in the cover (sterile barrier) - no liquid "
              "ever leaves the lid.\\P"
              "Scale-up path: 1 node board (2 chips) -> validate -> 20 boards (40 chips).",
          lx, ly - 52, 2.3, 225, "01-TEXT")
