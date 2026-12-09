"""Per-layer 2D geometry of the V3 valve deck (shapely), tagged by pneumatic net.

Every drawing, the 3D model and the checks are built from these shapes, so they cannot disagree.
A feature is (net, geometry, kind) where kind tells how it is made: 'cut' (laser through-cut),
'cnc' (finished after bonding), 'drill' (small holes drilled after bonding), 'outline'.
"""
from shapely.geometry import Point, LineString, box, Polygon
from shapely.ops import unary_union
from shapely import affinity
from v2geom import P, chips
from v3geom import (P3, Q, CH3, CY, CX, RISERS, PURGE, m1a_segments, m2_l2_segments, m2_l5_segments,
                    layer_depth)


class G:
    """shapely geometry that remembers how to draw itself exactly (prim)."""


def _tag(g, prim):
    try:
        g.__dict__  # shapely 2 geometries are immutable C objects: keep prims in a side table
    except AttributeError:
        pass
    PRIMS[id(g)] = (g, prim)
    return g


PRIMS = {}


def prim_of(g):
    v = PRIMS.get(id(g))
    return v[1] if v and v[0] is g else None


def rrect(cx, cy, w, h, r):
    b = box(cx - w / 2 + r, cy - h / 2 + r, cx + w / 2 - r, cy + h / 2 - r)
    g = b.buffer(r, resolution=16) if r > 0 else box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return _tag(g, ("rrect", cx, cy, w, h, r))


def circle(x, y, d):
    return _tag(Point(x, y).buffer(d / 2, resolution=32), ("circle", x, y, d))


def slot(p1, p2, w):
    return _tag(LineString([p1, p2]).buffer(w / 2, cap_style=1, resolution=16), ("slot", p1, p2, w))


def outline():
    return rrect(0, 0, P3["L"], P3["W"], P3["r"])


def outline_tab():
    tw, tl = P3["tab"]
    return unary_union([outline(), box(-tw / 2, -P3["W"] / 2 - tl, tw / 2, -P3["W"] / 2 + 1)]).buffer(0)


def screws():
    return [("SCREW", circle(x, y, P3["screw_clear"]), "cut") for (x, y) in P3["screws"]]


def node_net(c, r):
    return f"N{c['num']:02d}-{r}"


# ------------------------------------------------------------------ layers
def layer_m1a():
    F = []
    segs, pads = m1a_segments()
    for net, a, b in segs:
        F.append((net, slot(a, b, P3["slot_w"]), "cut"))
    for net, (x, y) in pads:
        F.append((net, circle(x, y, P3["pad_d"]), "cut"))
    for c in CH3:
        for r in ("TI", "BI"):
            x, y = c["node_hole"][r]
            F.append((node_net(c, r), circle(x, y, P3["node_hole"]), "cut"))
    return F + screws()


def layer_m1b():
    F = []
    for c in CH3:
        for r in ("TI", "BI"):
            x, y = c["node_hole"][r]
            F.append((node_net(c, r), circle(x, y, P3["node_hole"]), "cut"))
    for name in ("TO-L", "TO-R", "BO-L", "BO-R"):
        x, y, _, net = RISERS[name]
        F.append((net, circle(x, y, P3["riser_d"]), "cut"))
    return F + screws()


def pocket_shape(c, r):
    x, y = c["pocket"][r]
    return rrect(x, y, P3["pocket_w"], P3["pocket_h"], P3["pocket_r"])


def layer_b1():
    F = []
    for c in CH3:
        for r in ("TI", "BI"):
            F.append((node_net(c, r), pocket_shape(c, r), "cut"))
    for name in ("TO-L", "TO-R", "BO-L", "BO-R"):
        x, y, _, net = RISERS[name]
        F.append((net, circle(x, y, P3["riser_d"]), "cut"))
    return F + screws()


def layer_g1():
    return layer_b1()


def pcb_holes(d_node, d_riser):
    F = []
    for c in CH3:
        for r in ("TI", "BI"):
            x, y = c["valve"][r]
            F.append((node_net(c, r), circle(x, y, d_node), "drill"))      # fill restrictor exit
            x, y = c["bleed"][r]
            F.append((node_net(c, r), circle(x, y, d_node), "drill"))      # bleed entry
    for name in ("TO-L", "TO-R", "BO-L", "BO-R"):
        x, y, _, net = RISERS[name]
        F.append((net, circle(x, y, d_riser), "drill"))
    return F


def layer_pcbs():
    return pcb_holes(P3["pcb_hole"], P3["riser_pcb"]) + screws()


def sensors():
    w, h, _ = P3["sensor_wh"]
    out = []
    for c in CH3:
        for r in ("TI", "BI"):
            x, y = c["sensor"][r]
            out.append((node_net(c, r), rrect(x, y, h, w, 0.0)))
    return out


def layer_g2():
    return pcb_holes(P3["pcb_hole"], P3["riser_pcb"]) + screws()


def boss_d_at(depth_from, depth_to):
    """Largest boss diameter in a depth band (for clearance checks)."""
    ds = [d for (a, b, d) in P3["boss"] if a < depth_to - 1e-9 and b > depth_from + 1e-9]
    return max(ds) if ds else None


def m2_layer(name):
    """Features of one M2 laminate layer (as laser cut, before CNC) + the finished boss for checks."""
    d0, d1 = layer_depth(name)
    F = []
    boss_bottom = P3["boss"][-1][1]
    bd = boss_d_at(d0, d1)
    for c in CH3:
        for r in ("TI", "BI"):
            x, y = c["valve"][r]
            if bd is not None and d0 < boss_bottom:
                F.append((node_net(c, r) + ("/A" if name == "L2" else ""), circle(x, y, bd), "cnc"))
            elif d0 >= boss_bottom:
                F.append((node_net(c, r), circle(x, y, P3["fill_hole"]), "drill"))
            if name == "L6":
                bx, by = c["bleed"][r]
                F.append((node_net(c, r), circle(bx, by, P3["bleed_hole"]), "drill"))
    if name == "L2":
        for net, a, b in m2_l2_segments():
            F.append((net, slot(a, b, P3["slot_w"]), "cut"))
    if name == "L5":
        for net, a, b in m2_l5_segments():
            F.append((net, slot(a, b, P3["slot_w"]), "cut"))
    # vertical risers: chambers come up from M1a through every M2 layer; galleries start at their layer
    order = [nm for nm, _ in P3["m2_layers"]]
    for rname, (x, y, src, net) in RISERS.items():
        if name == "L1":
            continue                     # L1 carries the 18G coupler press-fit instead (added below)
        if src == "M1A":
            F.append((net, circle(x, y, P3["riser_d"]), "cut"))
        else:
            if order.index(name) < order.index(src):
                F.append((net, circle(x, y, P3["riser_d"]), "cut"))
    if name == "L1":
        for rname, (x, y, src, net) in RISERS.items():
            F.append((net, circle(x, y, P3["coupler_hole"]), "drill"))     # coupler press fit (replaces riser)
        for rname, ((bx, by), _) in PURGE.items():
            F.append((RISERS[rname][3], circle(bx, by, P3["bleed_hole"]), "drill"))
    if name == "L2":
        for rname, ((bx, by), _) in PURGE.items():
            F.append((RISERS[rname][3], circle(bx, by, P3["bleed_hole"]), "cut"))
    return F + screws()


def layer_pcbv():
    F = []
    for c in CH3:
        for r in ("TI", "BI"):
            x, y = c["valve"][r]
            for s in (-1, 1):
                F.append((node_net(c, r), circle(x + s * P3["vpin_sp"] / 2, y, P3["pcbv_pin_hole"]), "drill"))
    for rname, (x, y, src, net) in RISERS.items():
        F.append((net, circle(x, y, P3["tube_hole"]), "cut"))
    for rname, ((bx, by), _) in PURGE.items():
        F.append((RISERS[rname][3], circle(bx, by, P3["purge_hole"]), "cut"))
    return F + screws()


def cg_holes():
    """V2 cover-gasket holes under M1a (one per compartment) with the compartment role."""
    out = []
    for c in CH3:
        for r in ("TI", "TO", "BI", "BO"):
            x, y = c["comp"][r]
            out.append((c, r, circle(x, y, P["cg_hole"])))
    return out


def cg_outline():
    return rrect(0, 2.25, P["cg_L"], P["cg_W"], P["cg_r"])


LAYERS = {
    "M1A": layer_m1a, "M1B": layer_m1b, "B1": layer_b1, "G1": layer_g1, "PCBS": layer_pcbs, "G2": layer_g2,
    "M2L1": lambda: m2_layer("L1"), "M2L2": lambda: m2_layer("L2"), "M2L3": lambda: m2_layer("L3"),
    "M2L4": lambda: m2_layer("L4"), "M2L5": lambda: m2_layer("L5"), "M2L6": lambda: m2_layer("L6"),
    "PCBV": layer_pcbv,
}
