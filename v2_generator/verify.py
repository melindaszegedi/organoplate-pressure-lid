"""Independent geometric / consistency checks of the V2 design and DXF."""
import math
import sys
import ezdxf
from v2geom import P, chips, well_xy, res_size, z_stack, pin_length

DXF = sys.argv[1]
V1 = sys.argv[2] if len(sys.argv) > 2 else None
CH = chips()
fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


rs = res_size()
w2 = P["well_open"] / 2
pr = P["pin_hole"] / 2

# 1 pins inside their wells
mn = min(w2 - max(abs(n["pin"][0] - n["well_xy"][0]), abs(n["pin"][1] - n["well_xy"][1])) - P["pin_od"] / 2
         for c in CH for n in c["nodes"].values())
check(mn >= 0.5, f"pin-to-well-wall clearance at rim >= 0.5 mm (min {mn:.3f})")

# 2 pins inside their reservoir footprints
mn = min(rs / 2 - max(abs(n["pin"][0] - n["res"][0]), abs(n["pin"][1] - n["res"][1])) - pr
         for c in CH for n in c["nodes"].values())
check(mn >= 0.5, f"pin hole inside its compartment with >= 0.5 mm to wall (min {mn:.3f})")

# 3 every well role correct vs MIMETAS protocol (TI col 1/4.., rows A,D,G,J,M ; BI rows C,F,..; TO cols 3/6..)
ok = True
for c in CH:
    n = c["nodes"]
    ok &= n["TI"]["well"][0] in "ADGJM" and int(n["TI"]["well"][1:]) % 3 == 1
    ok &= n["BI"]["well"][0] in "CFILO" and int(n["BI"]["well"][1:]) % 3 == 1
    ok &= n["TO"]["well"][0] in "ADGJM" and int(n["TO"]["well"][1:]) % 3 == 0
    ok &= n["BO"]["well"][0] in "CFILO" and int(n["BO"]["well"][1:]) % 3 == 0
check(ok, "well roles match MIMETAS 3-lane 40 protocol (TI A1-type, BI C1, TO A3, BO C3)")

# 4 return path geometry
for c in CH:
    for lp in c["loops"]:
        src, dst = c["nodes"][lp["src"]], c["nodes"][lp["dst"]]
        # drain inside source compartment
        d_in = rs / 2 - max(abs(lp["drain"][0] - src["res"][0]), abs(lp["drain"][1] - src["res"][1])) - P["drain_hole"] / 2
        # valve seat inside destination compartment (allow 0.15 underlap under the wall)
        v_in = rs / 2 - max(abs(lp["valve"][0] - dst["res"][0]), abs(lp["valve"][1] - dst["res"][1])) - P["valve_seat_d"] / 2
        # seat vs pin in destination
        sp = dist(lp["valve"], dst["pin"]) - P["valve_seat_d"] / 2 - pr
        dp = dist(lp["drain"], src["pin"]) - P["drain_hole"] / 2 - pr
        if c["idx"] == 0:
            print(f"     loop {lp['src']}->{lp['dst']}: drain margin {d_in:.2f}, seat margin {v_in:.2f}, "
                  f"seat-pin {sp:.2f}, drain-pin {dp:.2f}")
        if d_in < 0.3 or v_in < -0.15 or sp < 0.4 or dp < 0.4:
            fails.append(f"loop geometry chip {c['id']}")
check(not any(f.startswith("loop") for f in fails), "return-path holes/seat sit inside the right compartments, clear of pins")

# 5 channels (F1 underside) never touch pin holes or other loops' holes
allholes = []
for c in CH:
    for n in c["nodes"].values():
        allholes.append(("pin", n["pin"], pr, c["idx"], None))
    for i, lp in enumerate(c["loops"]):
        allholes.append(("drain", lp["drain"], P["drain_hole"] / 2, c["idx"], i))
        allholes.append(("stem", lp["valve"], P["stem_hole"] / 2, c["idx"], i))
        for fh in lp["flow_holes"]:
            allholes.append(("flow", fh, P["flow_hole"] / 2, c["idx"], i))
mn = 1e9
for c in CH:
    for i, lp in enumerate(c["loops"]):
        y = lp["valve"][1]
        xa, xb = sorted((lp["ch_from"][0], lp["ch_to"][0]))
        for kind, (hx, hy), r, ci, li in allholes:
            if ci == c["idx"] and li == i:
                continue          # its own holes are supposed to connect
            dx = max(xa - hx, 0, hx - xb)
            d = math.hypot(dx, hy - y) - r - P["ch_w"] / 2
            mn = min(mn, d)
check(mn >= 0.3, f"return channels clear of all foreign holes by >= 0.3 mm (min {mn:.3f})")

# 6 channels of the two loops of one chip don't merge
sep = abs(CH[0]["loops"][0]["valve"][1] - CH[0]["loops"][1]["valve"][1]) - P["ch_w"]
check(sep >= 1.0, f"top/bottom loop channels separated (gap {sep:.2f} mm)")

# 7 outlines / clearances
check(P["win_L"] > P["plate_L"] and P["win_W"] > P["plate_W"], "skirt window and carrier pocket clear the plate footprint")
check(P["cbwin_L"] < P["plate_L"] - 4 and P["cbwin_W"] < P["plate_W"] - 2, "carrier window leaves a ledge for the plate skirt")
sx, sy = P["stud"]
check(sx - P["stud_hole"] / 2 > P["win_L"] / 2 + 2 and sy - P["stud_hole"] / 2 > P["win_W"] / 2 + 2,
      "clamp studs outside the plate window with >= 2 mm wall")
check(sx - 4.5 > P["cover_L"] / 2 or sy - 4.5 > P["cover_W"] / 2, "stud nuts/washers clear of the removable cover")
# wells covered by face gasket and gasket inside plate top
wx = [well_xy(r, c) for r in range(16) for c in range(24)]
fx = max(abs(x) for x, y in wx) + w2
fy = max(abs(y) for x, y in wx) + w2
check(P["fg_L"] / 2 - fx >= 1.5 and P["fg_W"] / 2 - fy >= 1.5, f"face gasket covers every well with >= 1.5 mm margin ({P['fg_L']/2-fx:.2f}, {P['fg_W']/2-fy:.2f})")
check(P["fg_L"] < P["plate_L"] and P["fg_W"] < P["plate_W"], "face gasket fits on the plate top")
# cover gasket covers all compartments, screws outside it
rx = [n["res"] for c in CH for n in c["nodes"].values()]
gx0, gx1 = -P["cg_L"] / 2, P["cg_L"] / 2
gy0, gy1 = 2.25 - P["cg_W"] / 2, 2.25 + P["cg_W"] / 2
m_cg = min(min(x - rs / 2 - P["wall"] - gx0, gx1 - x - rs / 2 - P["wall"], y - rs / 2 - P["wall"] - gy0, gy1 - y - rs / 2 - P["wall"]) for x, y in rx)
check(m_cg >= 1.5, f"cover gasket overlaps the outer compartment walls by >= 1.5 mm beyond wall (min {m_cg:.2f})")
m_sc = min(max(abs(x) - P["cover_screw_clear"] / 2 - gx1, max(y - P["cover_screw_clear"] / 2 - gy1, gy0 - y - P["cover_screw_clear"] / 2))
           for x, y in P["cover_screws"])
check(m_sc >= 1.0, f"cover screws outside cover gasket/membrane (min {m_sc:.2f})")
m_sc2 = min(min(P["cover_L"] / 2 - abs(x), P["cover_W"] / 2 - abs(y)) - P["cover_screw_clear"] / 2 for x, y in P["cover_screws"])
check(m_sc2 >= 1.5, f"cover screw edge distance >= 1.5 mm (min {m_sc2:.2f})")
m_res = min(max(abs(x - a) - rs / 2, abs(y - b) - rs / 2) - P["cover_screw_tap"] / 2 for (x, y) in P["cover_screws"] for (a, b) in rx)
check(m_res >= 3.0, f"M3 holes in F2 clear of compartments (min {m_res:.2f})")
# ports inside compartments and couplers do not clash (pitch)
pitch = min(dist(a, b) for i, a in enumerate(rx) for b in rx[i + 1:])
check(pitch - 1.27 >= 4.0, f"gas-port pitch {pitch:.2f} mm leaves room for tubing")

# 8 z-stack
z = z_stack()
check(abs(pin_length() - 12.75) < 1e-6, f"pin length {pin_length():.2f} mm")
check(z["pin_tip"] > -P["well_depth"] + 2.0, f"pin tip {-z['pin_tip']:.1f} mm deep, >= 2 mm above well bottom")
gap = (z["sk"]) - z["cb_top"]
check(gap > 2.0, f"gap between carrier top and skirt underside {gap:.2f} mm (clamp travel)")

# 9 hydraulics
from hydraulic_calc import r_tube, r_rect, W, H, L
ratio = r_tube(65e-6, pin_length() * 1e-3) / r_rect(W, H, L)
check(ratio > 300, f"R_cap / R_chip = {ratio:.0f} (flow set by resistor, chip changes < {100/ratio:.2f} %)")

# 10 DXF audit + entity census
doc = ezdxf.readfile(DXF)
aud = doc.audit()
check(len(aud.errors) == 0, f"ezdxf audit: {len(aud.errors)} errors, {len(aud.fixes)} fixes")
msp = doc.modelspace()
from collections import Counter
cnt = Counter(e.dxf.layer for e in msp)
for lay, exp in [("F2-THRU", 160 + 1 + 4), ("CVR-THRU", 160 + 1 + 8), ("FG-CUT", 160 + 1), ("CG-CUT", 160 + 1),
                 ("F1-POCKET-0.5-BOTTOM", 80), ("F1-POCKET-0.3-TOP", 80), ("F0-POCKET-1.0-TOP", 80)]:
    check(cnt[lay] == exp, f"layer {lay}: {cnt[lay]} entities (expected {exp})")

# 11 V1 comparison
if V1:
    v1 = ezdxf.readfile(V1)
    sq = []
    for e in v1.modelspace():
        if e.dxftype() == "LWPOLYLINE":
            pts = list(e.get_points())
            if len(pts) == 4:
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                sq.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
    p1 = sorted({(round(x, 2), round(y, 2)) for x, y in sq if x < 3248200})
    xs = sorted({x for x, y in p1})
    ys = sorted({y for x, y in p1}, reverse=True)
    pitch_x = (xs[-1] - xs[0]) / 23
    pitch_y = (ys[0] - ys[-1]) / 14
    print(f"     V1 well pitch x {pitch_x:.4f}  y {pitch_y:.4f} mm (SBS 4.5)")
    print(f"     V1 A1-A24 = {xs[-1]-xs[0]:.2f} mm vs SBS 103.50; worst misalignment if plate is SBS = "
          f"{(xs[-1]-xs[0]-103.5)/2:.2f} mm (x), {(ys[0]-ys[-1]-63.0)/2:.2f} mm (y)")
    # V1 inlet layer = cols 0,3,..; outlet layer = cols 2,5,..
    inl = sorted({round(x, 2) for x, y in sq if 440 + 3248000 < x < 590 + 3248000})
    outl = sorted({round(x, 2) for x, y in sq if 250 + 3248000 < x < 400 + 3248000})
    ci = [round((x - 3248448.062 - 11.075) / pitch_x) for x in inl]
    co = [round((x - 3248261.109 - 11.075) / pitch_x) for x in outl]
    print(f"     V1 inlet-layer columns {ci}  outlet-layer columns {co}")
    check(ci == [0, 3, 6, 9, 12, 15, 18, 21] and co == [2, 5, 8, 11, 14, 17, 20, 23],
          "V1 inlet/outlet layers map onto V2 TI/BI (cols 1,4..) and TO/BO (cols 3,6..)")

print("\nSUMMARY:", "ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILED: {fails}")
