"""
OrganoPlate 3-lane 40 - Active pressure lid V3 "valve deck": shared parameters and geometry.

V3 keeps the V2 reservoir lid unchanged (carrier, skirt, F0, F1, F2, face gasket, pins, cover gasket and
membrane) and replaces the 160-port pneumatic cover with a stack that carries the valves on the lid:

    M1a  chamber layer      outlet compartments of a zone joined into one shared chamber (slots)
    M1b  chamber cap        closes the slots, passes the 80 inlet node holes up
    B1   buffer block       80 buffer pockets (0.81 mL), one per inlet compartment
    G1   gasket             seals the pockets
    PCBS sensor board       80 pressure sensors hang inside their pockets
    G2   gasket             seals the board to the valve manifold
    M2   valve manifold     80 Lee 2-port plug-in valves, supply galleries, base galleries, restrictors
    VALVES + PCBV           valve board on the valve pins (drivers, cable)

Same coordinate system as V2: mm, origin = centre of the SBS plate footprint, +X towards column 24,
+Y towards row A, Z = 0 at the plate top (well rims).
"""
import math
from v2geom import P, chips, z_stack, well_xy, res_size

Q = 13.5 / 4                       # 3.375: compartment offset from chip centre
CHIP = 13.5

P3 = dict(
    # outline of every V3 layer above the membrane (same as the V2 cover, so the V2 F2 screw inserts fit)
    L=136.0, W=96.0, r=4.0,
    # ---- M1a / M1b : outlet chambers
    t_m1a=2.0, t_m1b=3.0,
    slot_w=1.2,                    # chamber / gallery slot width (laser through-cut)
    pad_d=2.6,                     # slot pad over each outlet compartment's CG hole (d2.0)
    node_hole=1.5,                 # inlet node passage through M1a, M1b, (G1 pockets)
    riser_d=1.5,                   # vertical passages for chambers and galleries
    y_to_header=36.0, y_bo_header=-31.5,
    # ---- B1 : buffer pockets (3 x 4 mm layers, identical cut, bonded)
    t_b1_layer=4.0, n_b1=3,
    pocket_w=12.3, pocket_h=5.55, pocket_r=1.0,
    # ---- gaskets and sensor board
    t_g=0.5, t_pcbs=1.6, pcb_hole=1.2, riser_pcb=2.0,
    sensor_wh=(2.0, 2.5, 1.1),     # Infineon DPS368
    tab=(50.0, 14.0),              # board tab (w, length beyond the outline), bottom edge, centred
    # ---- M2 valve manifold: laminated acrylic, bosses finished by CNC after bonding
    # L1 top (bosses), L2 supply galleries (Port A relief), L3 bosses, L4 floor under the bosses,
    # L5 base galleries, L6 bottom (bleed capillaries). Thicknesses chosen so L2 sits inside the relief zone.
    m2_layers=[("L1", 2.5), ("L2", 1.5), ("L3", 3.5), ("L4", 1.5), ("L5", 1.5), ("L6", 2.0)],
    # Lee HDI 2-port plug-in boss, LCFX0300250B (layout values; machine to the Lee drawing)
    boss=[  # (depth from, depth to, diameter)  - depth below the valve flange datum (= M2 top face)
        (0.00, 0.76, 6.76),        # entry
        (0.76, 2.36, 6.35),        # O-ring seal 1
        (2.36, 4.19, 6.76),        # relief: Port A (supply) - cut by the L2 gallery slot
        (4.19, 6.10, 6.35),        # O-ring seal 2
        (6.10, 7.50, 6.15),        # bottom: Port B (node side), exits axially into the fill restrictor
    ],
    boss_pilot=5.5,                # laser-cut pilot in each layer, reamed/milled to size after bonding
    fill_hole=0.80, bleed_hole=0.80,
    fill=dict(od=0.794, id_um=125.0, L=5.0),     # PEEK 1/32" x 125 um, M2 depth 7.5 .. 12.5 (L4-L6)
    bleed=dict(od=0.794, id_um=25.0, L=2.0),     # PEEKsil 1/32" x 25 um, M2-L6
    base_offset=2.2,               # base gallery line offset from the compartment row
    x_tis=-59.5, x_tib=-56.0, x_bis=59.5, x_bib=57.5,
    coupler_hole=1.25,             # 18G stainless coupler press-fit (as V2)
    # ---- valves (Lee LHD 2-port NC plug-in, LHDB1242115H) - envelope approx., confirm with Lee drawing
    valve_d=7.1, valve_h=17.8, valve_ins=6.9, vpin_d=0.6, vpin_l=2.5, vpin_sp=3.5,
    lee_min_pitch=7.62,
    # ---- valve board
    t_pcbv=1.6, pcbv_pin_hole=1.0, tube_hole=7.0, purge_hole=3.0, spacer=17.8,
    # ---- screws (V2 cover screw positions, M3 studs into the F2 inserts)
    screws=P["cover_screws"], screw_clear=3.4,
)

# fittings on the M2 top face: name -> (x, y, source layer of the riser, net)
RISERS = {
    "TO-L": (-40.5, 38.5, "M1A", "TO-L"),
    "TO-R": (50.0, 38.5, "M1A", "TO-R"),
    "BO-L": (-47.25, -34.0, "M1A", "BO-L"),
    "BO-R": (47.25, -34.0, "M1A", "BO-R"),
    "TI-S": (-59.5, 40.0, "L2", "TI-S"),
    "BI-S": (59.5, -40.0, "L2", "BI-S"),
    "TI-B": (-56.0, -35.0, "L5", "TI-B"),
    "BI-B": (57.5, 41.5, "L5", "BI-B"),
}
# purge bleeds (lid end of each reference line): riser -> bleed capillary position, capillary spec
PURGE = {
    "TO-L": ((-37.0, 38.5), "PEEK 0.25 mm ID x 18 mm"),
    "TO-R": ((46.5, 38.5), "PEEK 0.25 mm ID x 18 mm"),
    "BO-L": ((-43.75, -34.0), "PEEK 0.25 mm ID x 18 mm"),
    "BO-R": ((43.75, -34.0), "PEEK 0.25 mm ID x 18 mm"),
    "TI-B": ((-56.0, -38.5), "PEEK 64 um ID x 2.5 mm"),
    "BI-B": ((60.5, 38.0), "PEEK 125 um ID x 3.0 mm"),
}

NET_COLOR = {  # AutoCAD colour index per pneumatic net (drawing only)
    "TI-S": 5, "BI-S": 4, "TI-B": 150, "BI-B": 130, "TO-L": 1, "TO-R": 1, "BO-L": 6, "BO-R": 6,
    "NODE": 3, "CHAMBER": 1,
}


def zone_of(k):
    return "L" if k < 4 else "R"


def chips3():
    """V2 chips plus every V3 feature position."""
    out = []
    for c in chips():
        cx, cy = c["cx"], c["cy"]
        z = zone_of(c["k"])
        c3 = dict(c)
        c3.update(
            zone=z,
            comp={r: c["nodes"][r]["res"] for r in ("TI", "TO", "BI", "BO")},
            valve={"TI": (cx - Q, cy + Q), "BI": (cx + Q, cy - Q)},
            sensor={"TI": (cx, cy + Q), "BI": (cx, cy - Q)},
            bleed={"TI": (cx + Q, cy + Q), "BI": (cx - Q, cy - Q)},
            pocket={"TI": (cx, cy + Q), "BI": (cx, cy - Q)},
            node_hole={"TI": (cx - Q, cy + Q), "BI": (cx - Q, cy - Q)},
            # M1a chamber branches: pad at the outlet compartment, slot to the spine
            to_branch=((cx + Q, cy + Q), (cx + 2 * Q, cy + Q)),
            bo_branch=((cx + Q, cy - Q), (cx, cy - Q)),
            to_spine_x=cx + 2 * Q, bo_spine_x=cx,
            # M2-L5 base stubs
            tib_stub=((cx + Q, cy + Q), (cx + Q, cy + Q + P3["base_offset"])),
            bib_stub=((cx - Q, cy - Q), (cx - Q, cy - Q - P3["base_offset"])),
        )
        # numbering: valve/sensor index v (0..79): 2*(chip-1) + (0 TI, 1 BI)
        c3["v_index"] = {"TI": 2 * c["idx"], "BI": 2 * c["idx"] + 1}
        out.append(c3)
    return out


CH3 = chips3()
CY = sorted({c["cy"] for c in CH3}, reverse=True)      # 5 chip-row centres, top first
CX = sorted({c["cx"] for c in CH3})                    # 8 chip-column centres


def m1a_segments():
    """Chamber slot network as (net, (x1,y1), (x2,y2)) centre-line segments + pads."""
    segs, pads = [], []
    for c in CH3:
        z = c["zone"]
        a, b = c["to_branch"]
        segs.append((f"TO-{z}", a, b))
        pads.append((f"TO-{z}", a))
        a, b = c["bo_branch"]
        segs.append((f"BO-{z}", a, b))
        pads.append((f"BO-{z}", a))
    y_top_to = CY[0] + Q          # highest TO row
    y_low_to = CY[-1] + Q         # lowest TO row
    y_top_bo = CY[0] - Q
    y_low_bo = CY[-1] - Q
    for k, cx in enumerate(CX):
        z = zone_of(k)
        segs.append((f"TO-{z}", (cx + 2 * Q, y_low_to), (cx + 2 * Q, P3["y_to_header"])))
        segs.append((f"BO-{z}", (cx, y_top_bo), (cx, P3["y_bo_header"])))
    for z, ks in (("L", range(0, 4)), ("R", range(4, 8))):
        xs_to = [CX[k] + 2 * Q for k in ks]
        xs_bo = [CX[k] for k in ks]
        segs.append((f"TO-{z}", (min(xs_to), P3["y_to_header"]), (max(xs_to), P3["y_to_header"])))
        segs.append((f"BO-{z}", (min(xs_bo), P3["y_bo_header"]), (max(xs_bo), P3["y_bo_header"])))
    for name in ("TO-L", "TO-R", "BO-L", "BO-R"):
        x, y, _, net = RISERS[name]
        y0 = P3["y_to_header"] if name.startswith("TO") else P3["y_bo_header"]
        segs.append((net, (x, y0), (x, y)))
    return segs, pads


def m2_l2_segments():
    """Supply galleries in M2-L2 (cut the relief zone of every boss on the line)."""
    segs = []
    x_ti_last = max(c["valve"]["TI"][0] for c in CH3)
    x_bi_first = min(c["valve"]["BI"][0] for c in CH3)
    for cy in CY:
        segs.append(("TI-S", (P3["x_tis"], cy + Q), (x_ti_last, cy + Q)))
        segs.append(("BI-S", (x_bi_first, cy - Q), (P3["x_bis"], cy - Q)))
    segs.append(("TI-S", (P3["x_tis"], CY[-1] + Q), (P3["x_tis"], RISERS["TI-S"][1])))
    segs.append(("BI-S", (P3["x_bis"], RISERS["BI-S"][1]), (P3["x_bis"], CY[0] - Q)))
    # purge connections in L2 (riser -> purge bleed capillary)
    for name, ((bx, by), _) in PURGE.items():
        rx, ry, _, net = RISERS[name]
        segs.append((net, (rx, ry), (bx, by)))
    return segs


def m2_l5_segments():
    """Base galleries in M2-L5 (fed by the bleed capillaries)."""
    segs = []
    off = P3["base_offset"]
    x_tib_last = max(c["bleed"]["TI"][0] for c in CH3)
    x_bib_first = min(c["bleed"]["BI"][0] for c in CH3)
    for cy in CY:
        segs.append(("TI-B", (P3["x_tib"], cy + Q + off), (x_tib_last, cy + Q + off)))
        segs.append(("BI-B", (x_bib_first, cy - Q - off), (P3["x_bib"], cy - Q - off)))
    for c in CH3:
        segs.append(("TI-B",) + c["tib_stub"])
        segs.append(("BI-B",) + c["bib_stub"])
    segs.append(("TI-B", (P3["x_tib"], RISERS["TI-B"][1]), (P3["x_tib"], CY[0] + Q + off)))
    segs.append(("BI-B", (P3["x_bib"], CY[-1] - Q - off), (P3["x_bib"], RISERS["BI-B"][1])))
    return segs


def z3():
    """Absolute z of every V3 layer bottom (plate top = 0)."""
    z = dict(z_stack())
    z["m1a"] = z["c"]                       # V2 cover bottom = top of membrane
    z["m1b"] = z["m1a"] + P3["t_m1a"]
    z["b1"] = z["m1b"] + P3["t_m1b"]
    z["g1"] = z["b1"] + P3["t_b1_layer"] * P3["n_b1"]
    z["pcbs"] = z["g1"] + P3["t_g"]
    z["g2"] = z["pcbs"] + P3["t_pcbs"]
    z["m2"] = z["g2"] + P3["t_g"]
    t = 0.0
    for name, th in P3["m2_layers"][::-1]:   # bottom layer first
        z["m2_" + name] = z["m2"] + t
        t += th
    z["m2_top"] = z["m2"] + t               # valve flange datum
    z["valve_top"] = z["m2_top"] + P3["valve_h"]
    z["pcbv"] = z["valve_top"]
    z["pcbv_top"] = z["pcbv"] + P3["t_pcbv"]
    z["deck_top"] = z["pcbv_top"] + 6.0     # connector / pin ends
    return z


def m2_thickness():
    return sum(t for _, t in P3["m2_layers"])


def depth_to_z(depth):
    """Depth below the M2 top face (valve datum) -> absolute z."""
    return z3()["m2_top"] - depth


def layer_depth(name):
    """(depth from, depth to) of an M2 layer below the M2 top face."""
    d = 0.0
    for nm, th in P3["m2_layers"]:
        if nm == name:
            return d, d + th
        d += th
    raise KeyError(name)


def all_features():
    """Flat lists used by the drawings, the STEP model and the checks."""
    f = dict(valves=[], sensors=[], bleeds=[], node_holes=[], fill_exits=[], pockets=[])
    for c in CH3:
        for r in ("TI", "BI"):
            f["valves"].append((c, r, c["valve"][r]))
            f["sensors"].append((c, r, c["sensor"][r]))
            f["bleeds"].append((c, r, c["bleed"][r]))
            f["node_holes"].append((c, r, c["node_hole"][r]))
            f["fill_exits"].append((c, r, c["valve"][r]))
            f["pockets"].append((c, r, c["pocket"][r]))
    return f


if __name__ == "__main__":
    z = z3()
    for k in ("m1a", "m1b", "b1", "g1", "pcbs", "g2", "m2", "m2_top", "valve_top", "pcbv_top", "deck_top"):
        print(f"{k:10s} {z[k]:7.2f}")
    print("M2 thickness", m2_thickness(), "L2 depth", layer_depth("L2"), "L5 depth", layer_depth("L5"))
    s, p = m1a_segments()
    print(len(s), "M1a segments,", len(p), "pads;", len(m2_l2_segments()), "L2;", len(m2_l5_segments()), "L5")
    c = CH3[0]
    print("chip 01", c["id"], "TI valve", c["valve"]["TI"], "BI valve", c["valve"]["BI"])
