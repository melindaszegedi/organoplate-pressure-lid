"""Small helper layer on top of ezdxf for the V2 drawing set."""
import math
import ezdxf
from ezdxf.enums import TextEntityAlignment, MTextEntityAlignment

BULGE90 = math.tan(math.radians(90) / 4)

LAYERS = {
    # name: (aci colour, linetype, lineweight 1/100 mm)
    "00-FRAME": (7, "Continuous", 50),
    "01-TEXT": (7, "Continuous", 25),
    "01-TEXT-NOTE": (8, "Continuous", 18),
    "02-DIM": (8, "Continuous", 18),
    "03-CENTER": (8, "CENTER", 13),
    "04-HIDDEN": (8, "DASHED", 18),
    "05-LEADER": (8, "Continuous", 18),
    # plate reference (not manufactured)
    "10-PLATE-REF": (8, "Continuous", 25),
    "11-WELL-INLET": (5, "Continuous", 25),
    "12-WELL-OUTLET": (1, "Continuous", 25),
    "13-WELL-GEL-SEALED": (30, "Continuous", 25),
    "14-WELL-OBS": (3, "Continuous", 25),
    "15-WELL-UNUSED": (9, "Continuous", 13),
    "16-CHIP-OUTLINE": (8, "DASHDOT", 13),
    # manufacturing layers: <PART>-<OPERATION>
    "CB-THRU": (7, "Continuous", 35), "CB-POCKET-6.5-TOP": (6, "Continuous", 35), "CB-TAP-M4": (1, "Continuous", 25),
    "SK-THRU": (7, "Continuous", 35),
    "F0-THRU": (7, "Continuous", 35), "F0-POCKET-1.0-TOP": (6, "Continuous", 25),
    "FG-CUT": (30, "Continuous", 35),
    "F1-THRU": (7, "Continuous", 35), "F1-POCKET-0.5-BOTTOM": (6, "Continuous", 25),
    "F1-POCKET-0.3-TOP": (174, "Continuous", 25),
    "F2-THRU": (7, "Continuous", 35), "F2-TAP-M3": (1, "Continuous", 25),
    "CG-CUT": (30, "Continuous", 35), "MEM-CUT": (140, "Continuous", 25),
    "CVR-THRU": (7, "Continuous", 35), "CVR-ENGRAVE-0.2": (3, "Continuous", 18),
    # section view
    "40-SEC-OUTLINE": (7, "Continuous", 35),
    "41-SEC-HATCH-PLASTIC": (8, "Continuous", 13),
    "42-SEC-HATCH-SILICONE": (30, "Continuous", 13),
    "43-SEC-LIQUID": (151, "Continuous", 13),
    "44-SEC-PIN": (1, "Continuous", 25),
    "45-SEC-MEMBRANE": (140, "Continuous", 25),
    # P&ID
    "50-PID-GAS": (5, "Continuous", 35),
    "51-PID-LIQUID": (94, "Continuous", 50),
    "52-PID-ELEC": (6, "DASHED", 18),
    "53-PID-SYMBOL": (7, "Continuous", 35),
    "54-PID-INLET": (5, "Continuous", 35),
    "55-PID-OUTLET": (1, "Continuous", 35),
    "60-TABLE": (7, "Continuous", 18),
}


def new_doc():
    doc = ezdxf.new("R2018", setup=True, units=4)
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LUNITS"] = 2
    doc.header["$LUPREC"] = 3
    doc.header["$LTSCALE"] = 1.0
    doc.header["$PSLTSCALE"] = 1
    for name, (col, lt, lw) in LAYERS.items():
        doc.layers.add(name, color=col, linetype=lt, lineweight=lw)
    if "CAD" not in doc.styles:
        doc.styles.add("CAD", font="arial.ttf")
    ds = doc.dimstyles.duplicate_entry("EZDXF", "V2DIM")
    ds.dxf.dimtxt = 2.2
    ds.dxf.dimasz = 1.8
    ds.dxf.dimexe = 1.0
    ds.dxf.dimexo = 0.8
    ds.dxf.dimgap = 0.6
    ds.dxf.dimdec = 2
    ds.dxf.dimtad = 1
    ds.dxf.dimtxsty = "CAD"
    ds.dxf.dimclrd = 8
    ds.dxf.dimclre = 8
    ds.dxf.dimclrt = 7
    ds.dxf.dimzin = 8
    ds.dxf.dimlfac = 1.0
    ds.dxf.dimscale = 1.0
    ds.dxf.dimdsep = 46
    return doc


def rrect(sp, cx, cy, w, h, r, layer, extra=None):
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    att = {"layer": layer}
    if extra:
        att.update(extra)
    if r <= 1e-9:
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        return sp.add_lwpolyline(pts, close=True, dxfattribs=att)
    r = min(r, w / 2, h / 2)
    b = BULGE90
    pts = [
        (x0 + r, y0, 0), (x1 - r, y0, b), (x1, y0 + r, 0), (x1, y1 - r, b),
        (x1 - r, y1, 0), (x0 + r, y1, b), (x0, y1 - r, 0), (x0, y0 + r, b),
    ]
    return sp.add_lwpolyline(pts, format="xyb", close=True, dxfattribs=att)


def rect(sp, x0, y0, x1, y1, layer, extra=None):
    att = {"layer": layer}
    if extra:
        att.update(extra)
    return sp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs=att)


def circ(sp, x, y, d, layer, extra=None):
    att = {"layer": layer}
    if extra:
        att.update(extra)
    return sp.add_circle((x, y), d / 2, dxfattribs=att)


def hslot(sp, x1, x2, y, w, layer):
    xa, xb = min(x1, x2), max(x1, x2)
    return rrect(sp, (xa + xb) / 2, y, (xb - xa) + w, w, w / 2, layer)


def line(sp, p1, p2, layer, extra=None):
    att = {"layer": layer}
    if extra:
        att.update(extra)
    return sp.add_line(p1, p2, dxfattribs=att)


def pline(sp, pts, layer, close=False, extra=None):
    att = {"layer": layer}
    if extra:
        att.update(extra)
    return sp.add_lwpolyline(pts, close=close, dxfattribs=att)


ALIGN = {
    "MC": TextEntityAlignment.MIDDLE_CENTER, "ML": TextEntityAlignment.MIDDLE_LEFT,
    "MR": TextEntityAlignment.MIDDLE_RIGHT, "BL": TextEntityAlignment.BOTTOM_LEFT,
    "BC": TextEntityAlignment.BOTTOM_CENTER, "BR": TextEntityAlignment.BOTTOM_RIGHT,
    "TL": TextEntityAlignment.TOP_LEFT, "TC": TextEntityAlignment.TOP_CENTER,
    "TR": TextEntityAlignment.TOP_RIGHT,
}


def text(sp, s, x, y, h, layer="01-TEXT", align="ML", rot=0.0, color=None):
    att = {"layer": layer, "style": "CAD", "rotation": rot}
    if color is not None:
        att["color"] = color
    t = sp.add_text(s, height=h, dxfattribs=att)
    t.set_placement((x, y), align=ALIGN[align])
    return t


def mtext(sp, s, x, y, h, width, layer="01-TEXT", attach="TL"):
    m = sp.add_mtext(s, dxfattribs={"layer": layer, "style": "CAD", "char_height": h, "width": width})
    ap = {"TL": MTextEntityAlignment.TOP_LEFT, "TC": MTextEntityAlignment.TOP_CENTER,
          "ML": MTextEntityAlignment.MIDDLE_LEFT, "BL": MTextEntityAlignment.BOTTOM_LEFT}[attach]
    m.set_location(insert=(x, y), attachment_point=ap)
    if m.dxf.hasattr("rotation"):
        m.dxf.discard("rotation")
    return m


def dim_h(sp, x1, x2, y, base_y, override=None):
    d = sp.add_linear_dim(base=(x1, base_y), p1=(x1, y), p2=(x2, y), angle=0,
                          dimstyle="V2DIM", override=override or {}, dxfattribs={"layer": "02-DIM"})
    d.render()
    return d


def dim_v(sp, x, y1, y2, base_x, override=None):
    d = sp.add_linear_dim(base=(base_x, y1), p1=(x, y1), p2=(x, y2), angle=90,
                          dimstyle="V2DIM", override=override or {}, dxfattribs={"layer": "02-DIM"})
    d.render()
    return d


def dim_dia(sp, x, y, r, angle=45, override=None):
    d = sp.add_diameter_dim(center=(x, y), radius=r, angle=angle, dimstyle="V2DIM",
                            override=override or {}, dxfattribs={"layer": "02-DIM"})
    d.render()
    return d


def arrow_head(sp, tip, frm, size, layer):
    dx, dy = tip[0] - frm[0], tip[1] - frm[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    bx, by = tip[0] - ux * size, tip[1] - uy * size
    px, py = -uy * size * 0.35, ux * size * 0.35
    sp.add_solid([tip, (bx + px, by + py), (bx - px, by - py)], dxfattribs={"layer": layer})


def leader(sp, tip, knee, s, h=2.5, layer="05-LEADER", side="R", arrow=2.0):
    line(sp, tip, knee, layer)
    end = (knee[0] + (12 if side == "R" else -12), knee[1])
    line(sp, knee, end, layer)
    arrow_head(sp, tip, knee, arrow, layer)
    if side == "R":
        text(sp, s, end[0] + 1.0, end[1], h, "01-TEXT", "ML")
    else:
        text(sp, s, end[0] - 1.0, end[1], h, "01-TEXT", "MR")


def table(sp, x0, y0, col_w, row_h, rows, h=2.2, header_fill=True, layer="60-TABLE"):
    """rows: list of lists of strings; first row is header. (x0,y0) = top-left."""
    n = len(rows)
    W = sum(col_w)
    for i in range(n + 1):
        y = y0 - i * row_h
        line(sp, (x0, y), (x0 + W, y), layer, {"lineweight": 35 if i in (0, 1, n) else 13})
    x = x0
    for j in range(len(col_w) + 1):
        line(sp, (x, y0), (x, y0 - n * row_h), layer, {"lineweight": 35 if j in (0, len(col_w)) else 13})
        if j < len(col_w):
            x += col_w[j]
    for i, row in enumerate(rows):
        x = x0
        for j, cell in enumerate(row):
            text(sp, str(cell), x + 1.2, y0 - i * row_h - row_h / 2, h if i else h * 1.0,
                 "01-TEXT", "ML")
            x += col_w[j]
    return W, n * row_h


def frame(sp, ox, oy, title, sheet_no, n_sheets, scale_txt, W=841, H=594, drawing_no="OP3L40-PLV2"):
    rect(sp, ox, oy, ox + W, oy + H, "00-FRAME")
    rect(sp, ox + 10, oy + 10, ox + W - 10, oy + H - 10, "00-FRAME", {"lineweight": 70})
    # title block (bottom right) 220 x 62
    tx0, ty0 = ox + W - 10 - 220, oy + 10
    rect(sp, tx0, ty0, ox + W - 10, ty0 + 62, "00-FRAME", {"lineweight": 50})
    for yy in (ty0 + 14, ty0 + 26, ty0 + 38, ty0 + 50):
        line(sp, (tx0, yy), (ox + W - 10, yy), "00-FRAME")
    line(sp, (tx0 + 110, ty0), (tx0 + 110, ty0 + 38), "00-FRAME")
    text(sp, "OrganoPlate 3-lane 40  -  ACTIVE PRESSURE LID V2", tx0 + 3, ty0 + 56, 3.8, "01-TEXT", "ML")
    text(sp, title, tx0 + 3, ty0 + 44, 3.2, "01-TEXT", "ML")
    text(sp, "Per-chip pressure/flow control, separated inlet/outlet", tx0 + 3, ty0 + 32, 2.4, "01-TEXT", "ML")
    text(sp, "Units: mm   Scale: " + scale_txt, tx0 + 113, ty0 + 32, 2.4, "01-TEXT", "ML")
    text(sp, f"Dwg: {drawing_no}   Rev: 2.0-draft", tx0 + 3, ty0 + 20, 2.4, "01-TEXT", "ML")
    text(sp, f"Sheet {sheet_no} / {n_sheets}", tx0 + 113, ty0 + 20, 2.4, "01-TEXT", "ML")
    text(sp, "Drawn: M. Szegedi + Claude   2026-10-13", tx0 + 3, ty0 + 7, 2.4, "01-TEXT", "ML")
    text(sp, "Base: Mimetas_3Lane_40_Lid_Manifold_V1", tx0 + 113, ty0 + 7, 2.2, "01-TEXT", "ML")
    text(sp, title.upper(), ox + 20, oy + H - 22, 7.0, "01-TEXT", "ML")
