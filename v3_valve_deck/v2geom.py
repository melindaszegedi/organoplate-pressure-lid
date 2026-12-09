"""
OrganoPlate 3-lane 40 - Active pressure lid V2 : shared parameters + geometry.
All dimensions in mm. Origin = centre of the SBS plate footprint, +X towards
column 24, +Y towards row A (plate seen from above, A1 top-left).
Z = 0 at the plate top surface (well rims).
"""
import math

P = dict(
    # --- OrganoPlate (ANSI/SLAS 384-well footprint) ---
    plate_L=127.76, plate_W=85.48, plate_H=14.40,   # verify plate height with calipers
    pitch=4.5,                                       # SBS 384 well pitch (V1 used 4.565 - check!)
    well_open=3.6, well_depth=11.5,                  # nominal 384-well geometry, verify
    # --- chip grid: 8 columns x 5 rows, each chip = 3x3 wells ---
    n_chip_cols=8, n_chip_rows=5,
    # --- reservoir block ---
    wall=1.2,                    # wall between reservoirs
    res_r=1.0,                   # pocket corner radius (2 mm end mill)
    pin_hole=0.80,               # press/glue fit for 1/32" (0.794 mm) OD PEEK tube
    pin_od=0.794,
    pin_offset=0.5,              # pins shifted 0.5 mm from well centre towards chip corner
    tip_depth=8.0,               # pin tip below plate top (keep tip submerged: fill >= ~70 uL)
    valve_c=2.7,                 # return-valve / drain position (local, |x|=|y|)
    valve_seat_d=4.0, valve_seat_depth=0.3,
    stem_hole=1.0, flow_hole=0.6, flow_hole_r=1.25,
    stem_recess_d=1.8, stem_recess_depth=1.0,
    drain_hole=0.80,
    ch_w=0.6, ch_depth=0.5,      # return channel on F1 underside
    # --- layer thicknesses (z stack) ---
    t_fg=1.0, t_fg_comp=0.75,    # face gasket (silicone, Shore A 30-40) free / compressed
    t_sk=4.0, t_f0=2.0, t_f1=2.0, t_f2=16.0,
    t_cg=0.5, t_mem=0.15, t_c=6.0,
    t_cb=8.0, cb_ledge=1.5,
    # --- outlines ---
    outer_L=160.0, outer_W=110.0, outer_r=4.0,       # fits 160 x 110 mm stage-insert class holders
    win_L=128.30, win_W=86.00, win_r=3.0,            # plate pocket / skirt window (plate + 0.5)
    cbwin_L=120.0, cbwin_W=82.0, cbwin_r=4.0,        # carrier imaging window
    stud=(74.0, 49.0), stud_hole=4.5, stud_tap=3.3,  # 4x M4
    cover_L=136.0, cover_W=96.0, cover_r=4.0,
    cover_screws=[(-64, -44), (0, -44), (64, -44), (-64, 0), (64, 0), (-64, 44), (0, 44), (64, 44)],
    cover_screw_clear=3.4, cover_screw_tap=2.5,      # M3
    fg_L=112.0, fg_W=75.0, fg_r=2.0, fg_hole=0.5,    # face gasket
    cg_L=120.0, cg_W=76.0, cg_r=2.0, cg_hole=2.0,    # cover gasket / membrane
    port_hole=1.25,                                   # 18G (1.27 mm) stainless coupler, press fit
)

ROWS = "ABCDEFGHIJKLMNOP"


def well_xy(row, col):
    """row 0..15 (A..P), col 0..23 (1..24) -> plate coordinates."""
    p = P["pitch"]
    x0 = -11.5 * p
    y0 = 7.5 * p
    return (x0 + col * p, y0 - row * p)


def well_name(row, col):
    return f"{ROWS[row]}{col + 1}"


def res_size():
    return 13.5 / 2 - P["wall"]   # 5.55 (13.5 = chip pitch = 3 x 4.5)


ROLE_INFO = {
    # role : (sx, sy, row offset in chip, col offset in chip, side)
    "TI": (-1, +1, 0, 0, "IN"),
    "BI": (-1, -1, 2, 0, "IN"),
    "TO": (+1, +1, 0, 2, "OUT"),
    "BO": (+1, -1, 2, 2, "OUT"),
}


def chips():
    """List of chip dicts with all derived positions."""
    out = []
    p = P["pitch"]
    q = 13.5 / 4          # 3.375 reservoir centre offset
    for m in range(P["n_chip_rows"]):
        for k in range(P["n_chip_cols"]):
            idx = m * P["n_chip_cols"] + k
            r0, c0 = 3 * m, 3 * k
            cx, cy = well_xy(r0 + 1, c0 + 1)
            chip = dict(idx=idx, num=idx + 1, m=m, k=k, cx=cx, cy=cy,
                        id=well_name(r0, c0), nodes={})
            for role, (sx, sy, dr, dc, side) in ROLE_INFO.items():
                wr, wc = r0 + dr, c0 + dc
                wx, wy = well_xy(wr, wc)
                pinx = wx + sx * P["pin_offset"]
                piny = wy + sy * P["pin_offset"]
                rx, ry = cx + sx * q, cy + sy * q
                if side == "IN":
                    bank_no = 2 * idx + (1 if role == "TI" else 2)
                else:
                    bank_no = 2 * idx + (1 if role == "TO" else 2)
                chip["nodes"][role] = dict(
                    role=role, side=side, well=well_name(wr, wc), well_xy=(wx, wy),
                    pin=(pinx, piny), res=(rx, ry), port=(rx, ry),
                    bank=f"{side}-{bank_no:02d}")
            # gel wells (sealed blind) and observation window
            chip["gel"] = [well_name(r0 + 1, c0), well_name(r0 + 1, c0 + 2)]
            chip["obs"] = well_name(r0 + 1, c0 + 1)
            # return path (Mode R) per loop: top loop sy=+1, bottom loop sy=-1
            vc = P["valve_c"]
            chip["loops"] = []
            for sy, src, dst in ((+1, "TO", "TI"), (-1, "BO", "BI")):
                vx, vy = cx - vc, cy + sy * vc
                dx, dy = cx + vc, cy + sy * vc
                chip["loops"].append(dict(
                    sy=sy, src=src, dst=dst, valve=(vx, vy), drain=(dx, dy),
                    flow_holes=[(vx - P["flow_hole_r"], vy), (vx + P["flow_hole_r"], vy)],
                    ch_from=(dx, dy), ch_to=(vx - P["flow_hole_r"], vy)))
            out.append(chip)
    return out


def well_roles():
    """dict (row,col) -> role string for the plate map."""
    roles = {}
    for r in range(16):
        for c in range(24):
            roles[(r, c)] = "UNUSED"
    for ch in chips():
        r0, c0 = 3 * ch["m"], 3 * ch["k"]
        for dr in range(3):
            for dc in range(3):
                roles[(r0 + dr, c0 + dc)] = "UNUSED"
        roles[(r0, c0)] = "TI"
        roles[(r0 + 2, c0)] = "BI"
        roles[(r0, c0 + 2)] = "TO"
        roles[(r0 + 2, c0 + 2)] = "BO"
        roles[(r0 + 1, c0)] = "GEL"
        roles[(r0 + 1, c0 + 2)] = "GEL"
        roles[(r0 + 1, c0 + 1)] = "OBS"
    return roles


def z_stack():
    """z levels (bottom of each layer) with plate top = 0."""
    z = {}
    z["fg"] = 0.0                                  # face gasket (compressed) 0..0.75
    z["f0"] = P["t_fg_comp"]
    z["f1"] = z["f0"] + P["t_f0"]
    z["f2"] = z["f1"] + P["t_f1"]
    z["cg"] = z["f2"] + P["t_f2"]
    z["mem"] = z["cg"] + P["t_cg"]
    z["c"] = z["mem"] + P["t_mem"]
    z["top"] = z["c"] + P["t_c"]
    z["sk"] = z["f0"] - P["t_sk"]                  # skirt frame hangs below F0 outside plate
    z["plate_bot"] = -P["plate_H"]
    z["cb_bot"] = z["plate_bot"] - P["cb_ledge"]
    z["cb_top"] = z["cb_bot"] + P["t_cb"]
    z["pin_tip"] = -P["tip_depth"]
    z["pin_top"] = z["f2"]                         # flush with reservoir floor (F1 top)
    return z


def pin_length():
    z = z_stack()
    return z["pin_top"] - z["pin_tip"]


if __name__ == "__main__":
    cs = chips()
    print(len(cs), "chips; first", cs[0]["id"], cs[0]["nodes"]["TI"], "last", cs[-1]["id"])
    print("reservoir size", res_size(), "pin length", pin_length())
    print(z_stack())
