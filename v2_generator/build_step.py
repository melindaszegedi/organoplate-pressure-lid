"""3D model of the V2 pressure lid (CadQuery) -> STEP assembly (+ exploded preview SVG)."""
import sys
import cadquery as cq
from v2geom import P, chips, z_stack, res_size

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/out/OrganoPlate3L40_PressureLid_V2_3D.step"
CH = chips()
Z = z_stack()


def plate_box(L, W, z0, t, r=0.0, cy=0.0):
    s = cq.Workplane("XY").box(L, W, t, centered=(True, True, False)).translate((0, cy, z0))
    if r > 0:
        s = s.edges("|Z").fillet(r)
    return s


def cyls(pts, d, z0, h):
    if not pts:
        return None
    return cq.Workplane("XY").workplane(offset=z0).pushPoints(pts).circle(d / 2).extrude(h)


def rboxes(pts, w, h, r, z0, t):
    one = cq.Workplane("XY").box(w, h, t, centered=(True, True, False)).edges("|Z").fillet(r)
    solids = [one.translate((x, y, z0)).val() for (x, y) in pts]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def slots(segs, w, z0, t):
    solids = []
    for (x1, x2, y) in segs:
        xa, xb = min(x1, x2), max(x1, x2)
        s = cq.Workplane("XY").slot2D(xb - xa + w, w).extrude(t).translate(((xa + xb) / 2, y, z0))
        solids.append(s.val())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def cut(base, tool):
    return base if tool is None else base.cut(tool)


pins = [n["pin"] for c in CH for n in c["nodes"].values()]
pins_in = [n["pin"] for c in CH for n in c["nodes"].values() if n["side"] == "IN"]
pins_out = [n["pin"] for c in CH for n in c["nodes"].values() if n["side"] == "OUT"]
ports = [n["port"] for c in CH for n in c["nodes"].values()]
loops = [lp for c in CH for lp in c["loops"]]
studs = [(a * P["stud"][0], b * P["stud"][1]) for a in (-1, 1) for b in (-1, 1)]


def build_parts():
    parts = {}
    big = 100.0
    # carrier base
    cb = plate_box(P["outer_L"], P["outer_W"], Z["cb_bot"], P["t_cb"], P["outer_r"])
    cb = cut(cb, plate_box(P["win_L"], P["win_W"], Z["cb_bot"] + P["cb_ledge"], big, P["win_r"]))
    cb = cut(cb, plate_box(P["cbwin_L"], P["cbwin_W"], Z["cb_bot"] - 1, big, P["cbwin_r"]))
    cb = cut(cb, cyls(studs, P["stud_tap"], Z["cb_bot"] - 1, big))
    parts["CB_carrier_base"] = (cb, cq.Color(0.70, 0.72, 0.75))
    # skirt
    sk = plate_box(P["outer_L"], P["outer_W"], Z["sk"], P["t_sk"], P["outer_r"])
    sk = cut(sk, plate_box(P["win_L"], P["win_W"], Z["sk"] - 1, big, P["win_r"]))
    sk = cut(sk, cyls(studs, P["stud_hole"], Z["sk"] - 1, big))
    parts["SK_skirt_frame"] = (sk, cq.Color(0.80, 0.85, 0.95, 0.6))
    # face gasket
    fg = plate_box(P["fg_L"], P["fg_W"], Z["fg"], P["t_fg_comp"], P["fg_r"])
    fg = cut(fg, cyls(pins, P["fg_hole"], Z["fg"] - 1, 5))
    parts["FG_face_gasket"] = (fg, cq.Color(0.95, 0.55, 0.15))
    # F0
    f0 = plate_box(P["outer_L"], P["outer_W"], Z["f0"], P["t_f0"], P["outer_r"])
    f0 = cut(f0, cyls(pins, P["pin_hole"], Z["f0"] - 1, 10))
    f0 = cut(f0, cyls(studs, P["stud_hole"], Z["f0"] - 1, 10))
    f0 = cut(f0, cyls([lp["valve"] for lp in loops], P["stem_recess_d"], Z["f1"] - P["stem_recess_depth"], 5))
    parts["F0_sealing_plate"] = (f0, cq.Color(0.80, 0.85, 0.95, 0.6))
    # F1
    f1 = plate_box(P["outer_L"], P["outer_W"], Z["f1"], P["t_f1"], P["outer_r"])
    f1 = cut(f1, cyls(pins, P["pin_hole"], Z["f1"] - 1, 10))
    f1 = cut(f1, cyls(studs, P["stud_hole"], Z["f1"] - 1, 10))
    f1 = cut(f1, cyls([lp["drain"] for lp in loops], P["drain_hole"], Z["f1"] - 1, 10))
    f1 = cut(f1, cyls([lp["valve"] for lp in loops], P["stem_hole"], Z["f1"] - 1, 10))
    f1 = cut(f1, cyls([fh for lp in loops for fh in lp["flow_holes"]], P["flow_hole"], Z["f1"] - 1, 10))
    f1 = cut(f1, cyls([lp["valve"] for lp in loops], P["valve_seat_d"], Z["f2"] - P["valve_seat_depth"], 5))
    f1 = cut(f1, slots([(lp["ch_from"][0], lp["ch_to"][0], lp["valve"][1]) for lp in loops],
                       P["ch_w"], Z["f1"] - 1, 1 + P["ch_depth"]))
    parts["F1_channel_plate"] = (f1, cq.Color(0.80, 0.85, 0.95, 0.6))
    # F2
    s = res_size()
    f2 = plate_box(P["outer_L"], P["outer_W"], Z["f2"], P["t_f2"], P["outer_r"])
    f2 = cut(f2, rboxes(ports, s, s, P["res_r"], Z["f2"] - 1, P["t_f2"] + 2))
    f2 = cut(f2, cyls(studs, P["stud_hole"], Z["f2"] - 1, 30))
    f2 = cut(f2, cyls(P["cover_screws"], P["cover_screw_tap"], Z["cg"] - 10, 11))
    parts["F2_reservoir_block"] = (f2, cq.Color(0.75, 0.88, 0.80, 0.55))
    # cover gasket + membrane
    cg = plate_box(P["cg_L"], P["cg_W"], Z["cg"], P["t_cg"], P["cg_r"], cy=2.25)
    cg = cut(cg, cyls(ports, P["cg_hole"], Z["cg"] - 1, 5))
    parts["CG_cover_gasket"] = (cg, cq.Color(0.95, 0.55, 0.15))
    mem = plate_box(P["cg_L"], P["cg_W"], Z["mem"], P["t_mem"], P["cg_r"], cy=2.25)
    parts["MEM_ptfe_membrane"] = (mem, cq.Color(0.95, 0.95, 0.95))
    # cover
    cv = plate_box(P["cover_L"], P["cover_W"], Z["c"], P["t_c"], P["cover_r"])
    cv = cut(cv, cyls(ports, P["port_hole"], Z["c"] - 1, 10))
    cv = cut(cv, cyls(P["cover_screws"], P["cover_screw_clear"], Z["c"] - 1, 10))
    parts["CVR_pneumatic_cover"] = (cv, cq.Color(0.55, 0.65, 0.85, 0.7))
    # pins, couplers
    L = Z["pin_top"] - Z["pin_tip"]
    parts["PIN_inlet_capillary_resistors"] = (cyls(pins_in, P["pin_od"], Z["pin_tip"], L), cq.Color(0.15, 0.30, 0.85))
    parts["PIN_outlet"] = (cyls(pins_out, P["pin_od"], Z["pin_tip"], L), cq.Color(0.85, 0.15, 0.15))
    cpl = cyls(ports, 1.27, Z["top"] - 4.0, 12.0)
    cpl = cut(cpl, cyls(ports, 0.84, Z["top"] - 5.0, 14.0))
    parts["COUPLER_18G"] = (cpl, cq.Color(0.6, 0.6, 0.6))
    # umbrella valves (simplified discs + stems)
    uv = cyls([lp["valve"] for lp in loops], 3.8, Z["f2"], 0.5).union(
        cyls([lp["valve"] for lp in loops], 0.7, Z["f1"] - 0.9, 0.9 + P["t_f1"]))
    parts["CV_umbrella_valves_ModeR"] = (uv, cq.Color(0.95, 0.75, 0.2))
    # studs
    parts["STUD_M4"] = (cyls(studs, 4.0, Z["cb_bot"] + 0.5, Z["cg"] + 8 - Z["cb_bot"]), cq.Color(0.5, 0.5, 0.5))
    # reference plate (simplified)
    pl = plate_box(P["plate_L"], P["plate_W"], Z["plate_bot"], P["plate_H"], 1.0)
    from v2geom import well_xy
    wells = [well_xy(r, c) for r in range(16) for c in range(24)]
    pl = cut(pl, rboxes(wells, P["well_open"], P["well_open"], 0.3, -P["well_depth"], P["well_depth"] + 1))
    parts["REF_OrganoPlate_3lane40_simplified"] = (pl, cq.Color(0.9, 0.9, 0.9, 0.5))
    return parts


def main():
    parts = build_parts()
    assy = cq.Assembly(name="OrganoPlate3L40_PressureLid_V2")
    for name, (wp, col) in parts.items():
        assy.add(wp, name=name, color=col)
    try:
        assy.export(OUT)
    except Exception:
        assy.save(OUT)
    print("saved", OUT)
    # volumes for checking
    for name, (wp, col) in parts.items():
        try:
            v = sum(s.Volume() for s in wp.vals() if hasattr(s, "Volume"))
            print(f"{name:40s} vol {v:10.1f} mm3")
        except Exception as e:
            print(name, e)
    return parts


if __name__ == "__main__":
    main()
