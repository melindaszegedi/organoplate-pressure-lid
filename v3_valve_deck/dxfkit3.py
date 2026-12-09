"""V3 additions to the V2 drawing kit: extra layers, the V3 title block and a feature painter."""
from shapely.ops import unary_union
from dxfkit import (new_doc as _new_doc, rrect, rect, circ, line, pline, text, mtext, dim_h, dim_v,
                    dim_dia, arrow_head, leader, table, BULGE90)
from v3geom import NET_COLOR
import v3shapes as S

LAYERS3 = {
    "M1A-THRU": (7, "Continuous", 35), "M1B-THRU": (7, "Continuous", 35),
    "B1-THRU": (7, "Continuous", 35), "G1-CUT": (30, "Continuous", 35), "G2-CUT": (30, "Continuous", 35),
    "PCBS-OUTLINE": (94, "Continuous", 35), "PCBS-DRILL": (94, "Continuous", 25),
    "PCBS-SENSOR-BOTTOM": (3, "DASHED", 18),
    "M2L1-THRU": (7, "Continuous", 35), "M2L2-THRU": (7, "Continuous", 35), "M2L3-THRU": (7, "Continuous", 35),
    "M2L4-THRU": (7, "Continuous", 35), "M2L5-THRU": (7, "Continuous", 35), "M2L6-THRU": (7, "Continuous", 35),
    "M2-CNC-BOSS-AFTER-BONDING": (6, "Continuous", 25),
    "HOLES-DRILL": (1, "Continuous", 25),
    "PCBV-OUTLINE": (94, "Continuous", 35), "PCBV-DRILL": (94, "Continuous", 25), "PCBV-CUT": (94, "Continuous", 35),
    "70-VALVE-REF": (8, "PHANTOM", 18), "71-NET-NOTE": (8, "Continuous", 18),
}

NET_TXT = {"TI-S": "TI supply", "BI-S": "BI supply", "TI-B": "TI base", "BI-B": "BI base",
           "TO-L": "TO chamber, left zone", "TO-R": "TO chamber, right zone",
           "BO-L": "BO chamber, left zone", "BO-R": "BO chamber, right zone"}


def new_doc():
    doc = _new_doc()
    for name, (col, lt, lw) in LAYERS3.items():
        if name not in doc.layers:
            doc.layers.add(name, color=col, linetype=lt, lineweight=lw)
    return doc


def net_color(net):
    if net.startswith("N") and "-" in net:
        return NET_COLOR["NODE"]
    return NET_COLOR.get(net.split("/")[0], 7)


def frame3(sp, ox, oy, title, sheet_no, n_sheets, scale_txt, W=841, H=594):
    rect(sp, ox, oy, ox + W, oy + H, "00-FRAME")
    rect(sp, ox + 10, oy + 10, ox + W - 10, oy + H - 10, "00-FRAME", {"lineweight": 70})
    tx0, ty0 = ox + W - 10 - 220, oy + 10
    rect(sp, tx0, ty0, ox + W - 10, ty0 + 62, "00-FRAME", {"lineweight": 50})
    for yy in (ty0 + 14, ty0 + 26, ty0 + 38, ty0 + 50):
        line(sp, (tx0, yy), (ox + W - 10, yy), "00-FRAME")
    line(sp, (tx0 + 110, ty0), (tx0 + 110, ty0 + 38), "00-FRAME")
    text(sp, "OrganoPlate 3-lane 40  -  PRESSURE LID V3 (VALVE DECK)", tx0 + 3, ty0 + 56, 3.6, "01-TEXT", "ML")
    text(sp, title, tx0 + 3, ty0 + 44, 3.0, "01-TEXT", "ML")
    text(sp, "Valves on the lid: per-channel inlet control, shared outlet chambers", tx0 + 3, ty0 + 32, 2.2, "01-TEXT", "ML")
    text(sp, "Units: mm   Scale: " + scale_txt, tx0 + 113, ty0 + 32, 2.4, "01-TEXT", "ML")
    text(sp, "Dwg: OP3L40-PLV3   Rev: 3.0-draft", tx0 + 3, ty0 + 20, 2.4, "01-TEXT", "ML")
    text(sp, f"Sheet {sheet_no} / {n_sheets}", tx0 + 113, ty0 + 20, 2.4, "01-TEXT", "ML")
    text(sp, "Drawn: M. Szegedi + Claude   2026-11-20", tx0 + 3, ty0 + 7, 2.4, "01-TEXT", "ML")
    text(sp, "Base: V2 reservoir lid OP3L40-PLV2", tx0 + 113, ty0 + 7, 2.2, "01-TEXT", "ML")
    text(sp, title.upper(), ox + 20, oy + H - 22, 7.0, "01-TEXT", "ML")


def draw_geom(sp, g, ox, oy, layer, color=None):
    geoms = [g] if g.geom_type == "Polygon" else list(g.geoms)
    att = {} if color is None else {"color": color}
    for p in geoms:
        pline(sp, [(x + ox, y + oy) for x, y in list(p.exterior.coords)[:-1]], layer, close=True, extra=att)
        for hole in p.interiors:
            pline(sp, [(x + ox, y + oy) for x, y in list(hole.coords)[:-1]], layer, close=True, extra=att)


def draw_prim(sp, prim, ox, oy, layer, color=None, d_override=None):
    att = {} if color is None else {"color": color}
    kind = prim[0]
    if kind == "circle":
        _, x, y, d = prim
        circ(sp, x + ox, y + oy, d_override or d, layer, att)
    elif kind == "rrect":
        _, x, y, w, h, r = prim
        rrect(sp, x + ox, y + oy, w, h, r, layer, att)
    elif kind == "slot":
        _, a, b, w = prim
        from dxfkit import hslot
        if abs(a[1] - b[1]) < 1e-9:
            e = hslot(sp, a[0] + ox, b[0] + ox, a[1] + oy, w, layer)
        else:
            g = S.slot(a, b, w)
            draw_geom(sp, g, ox, oy, layer, color)
            return
        if color is not None:
            e.dxf.color = color


def paint(sp, feats, ox, oy, cut_layer, drill_layer="HOLES-DRILL", cnc_layer="M2-CNC-BOSS-AFTER-BONDING",
          colors=True, pilot=None):
    """Draw one layer's features. Slot networks of one net (with the pads/holes that touch them) are merged
    into single closed contours, so a laser cuts each network in one pass; everything else is drawn exactly."""
    slot_g = {}
    for net, g, kind, *_ in feats:
        prim = S.prim_of(g)
        if prim and prim[0] == "slot":
            slot_g.setdefault(net, []).append(g)
    slot_u = {n: unary_union(v) for n, v in slot_g.items()}
    merged = {n: list(v) for n, v in slot_g.items()}
    for net, g, kind, *_ in feats:
        prim = S.prim_of(g)
        col = net_color(net) if colors else None
        if prim and prim[0] == "slot":
            continue
        if net in slot_u and kind == "cut" and g.intersects(slot_u[net]):
            merged[net].append(g)
            continue
        if kind == "cnc":
            if pilot:
                draw_prim(sp, prim, ox, oy, cut_layer, col, d_override=pilot)
            draw_prim(sp, prim, ox, oy, cnc_layer, col)
        elif kind == "drill":
            draw_prim(sp, prim, ox, oy, drill_layer, col)
        else:
            draw_prim(sp, prim, ox, oy, cut_layer, col)
    for net, gs in merged.items():
        u = unary_union(gs).buffer(0).simplify(0.005)
        draw_geom(sp, u, ox, oy, cut_layer, net_color(net) if colors else None)


def outline_entity(sp, ox, oy, layer, tab=False):
    g = S.outline_tab() if tab else S.outline()
    if tab:
        draw_geom(sp, g.simplify(0.01), ox, oy, layer)
    else:
        from v3geom import P3
        rrect(sp, ox, oy, P3["L"], P3["W"], P3["r"], layer)
