"""Independent geometric checks of the V3 valve deck (run before cutting anything).

python verify_v3.py            -> prints PASS/FAIL lines, exit code 1 if anything fails
"""
import itertools
import math
import sys
from collections import defaultdict
from shapely.geometry import Point
from shapely.ops import unary_union
from v2geom import P
from v3geom import P3, Q, CH3, RISERS, PURGE, z3, layer_depth, m2_thickness
import v3shapes as S

fails = []
LAND = 1.0          # minimum land between different nets in acrylic layers (mm)
LAND_SOFT = 0.8     # gaskets / PCB


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def by_net(features, mapper=lambda n: n):
    d = defaultdict(list)
    for net, g, kind in features:
        d[mapper(net)].append(g)
    return {k: unary_union(v) for k, v in d.items()}


def min_cross_distance(nets, ignore=lambda a, b: False):
    best = (1e9, None, None)
    keys = list(nets)
    for a, b in itertools.combinations(keys, 2):
        if a == "SCREW" and b == "SCREW":
            continue
        if ignore(a, b):
            continue
        ga, gb = nets[a], nets[b]
        if ga.distance(gb) > 6:      # quick reject
            continue
        d = ga.distance(gb)
        if d < best[0]:
            best = (d, a, b)
    return best


def node_of(net):
    return net.split("/")[0]


# ------------------------------------------------------------------ per layer land between nets
for lname, fn in S.LAYERS.items():
    feats = fn()
    if lname == "M2L2":
        mapper = lambda n: ("TI-S" if n.endswith("TI/A") else "BI-S" if n.endswith("BI/A") else n)
    else:
        mapper = node_of
    nets = by_net(feats, mapper)
    soft = lname in ("G1", "G2", "PCBS", "PCBV")
    lim = LAND_SOFT if soft else LAND
    d, a, b = min_cross_distance(nets)
    check(d >= lim, f"{lname:5s} land between different nets >= {lim} mm (min {d:.2f} mm, {a} / {b})")
    allg = unary_union([g for _, g, _ in feats])
    ol = S.outline_tab() if lname in ("PCBS", "PCBV") else S.outline()
    edge = ol.exterior.distance(allg) if ol.contains(allg) else -1
    check(edge >= 2.0, f"{lname:5s} every feature inside the outline with >= 2.0 mm edge (min {edge:.2f})")

# ------------------------------------------------------------------ M1a chambers
segs = S.layer_m1a()
cham = by_net([f for f in segs if f[0][:2] in ("TO", "BO")])
cg = S.cg_outline()
m = min(cg.exterior.distance(g) for g in cham.values())
check(all(cg.contains(g) for g in cham.values()) and m >= 1.0,
      f"M1a chamber slots inside the cover-gasket / membrane outline with >= 1.0 mm (min {m:.2f})")
for net, g in cham.items():
    n_parts = 1 if g.geom_type == "Polygon" else len(g.geoms)
    x, y, _, _ = RISERS[net]
    check(n_parts == 1 and g.contains(Point(x, y)), f"chamber {net}: one connected network that reaches its riser ({n_parts} part)")
bad_in, bad_out = 1e9, []
for c, r, hole in S.cg_holes():
    if r in ("TI", "BI"):
        bad_in = min(bad_in, min(g.distance(hole) for g in cham.values()))
    else:
        net = ("TO-" if r == "TO" else "BO-") + c["zone"]
        if not cham[net].buffer(1e-6).contains(hole):
            bad_out.append(f"{c['id']}-{r}")
        for other, g in cham.items():
            if other != net and g.distance(hole) < 1.0:
                bad_out.append(f"{c['id']}-{r} near {other}")
check(bad_in >= 1.0, f"inlet compartments (TI, BI) sealed from every chamber slot by >= 1.0 mm (min {bad_in:.2f})")
check(not bad_out, f"every outlet compartment opens into its own zone chamber only ({len(bad_out)} errors)")
counts = defaultdict(int)
for c, r, hole in S.cg_holes():
    if r in ("TO", "BO"):
        counts[("TO-" if r == "TO" else "BO-") + c["zone"]] += 1
check(all(v == 20 for v in counts.values()), f"20 outlet compartments per chamber: {dict(counts)}")

# ------------------------------------------------------------------ B1 pockets contain their node features
worst = 1e9
for c in CH3:
    for r in ("TI", "BI"):
        pk = S.pocket_shape(c, r)
        feats = [S.circle(*c["node_hole"][r], P3["node_hole"]), S.circle(*c["valve"][r], P3["pcb_hole"]),
                 S.circle(*c["bleed"][r], P3["pcb_hole"])]
        w, h, _ = P3["sensor_wh"]
        x, y = c["sensor"][r]
        feats.append(S.rrect(x, y, h, w, 0))
        for f in feats:
            if not pk.contains(f):
                worst = -1
            else:
                worst = min(worst, pk.exterior.distance(f))
check(worst >= 0.5, f"each buffer pocket holds its node hole, fill exit, bleed hole and sensor with >= 0.5 mm (min {worst:.2f})")
mins = 1e9
for c in CH3:
    for r in ("TI", "BI"):
        x, y = c["sensor"][r]
        for f in (S.circle(*c["valve"][r], P3["pcb_hole"]), S.circle(*c["bleed"][r], P3["pcb_hole"])):
            mins = min(mins, S.rrect(x, y, P3["sensor_wh"][1], P3["sensor_wh"][0], 0).distance(f))
check(mins >= 0.8, f"sensor body clear of the board holes by >= 0.8 mm (min {mins:.2f})")
vol = (P3["pocket_w"] * P3["pocket_h"] - (4 - math.pi) * P3["pocket_r"] ** 2) * P3["t_b1_layer"] * P3["n_b1"]
check(700 <= vol <= 900, f"buffer pocket volume {vol:.0f} uL (design 0.81 mL)")

# ------------------------------------------------------------------ M2 galleries
l2 = S.m2_layer("L2")
sup = by_net([f for f in l2 if f[0] in ("TI-S", "BI-S")])
for net, g in sup.items():
    n_parts = 1 if g.geom_type == "Polygon" else len(g.geoms)
    check(n_parts == 1, f"supply gallery {net} is one connected network ({n_parts} part)")
ok_conn, ok_iso = True, 1e9
for c in CH3:
    for r in ("TI", "BI"):
        x, y = c["valve"][r]
        relief = S.circle(x, y, S.boss_d_at(*layer_depth("L2")))
        own, other = ("TI-S", "BI-S") if r == "TI" else ("BI-S", "TI-S")
        ok_conn &= relief.intersects(sup[own])
        ok_iso = min(ok_iso, relief.distance(sup[other]))
check(ok_conn, "every valve's Port A relief is cut by its own supply gallery (TI valves -> TI-S, BI valves -> BI-S)")
check(ok_iso >= LAND, f"no valve relief within {LAND} mm of the other supply gallery (min {ok_iso:.2f})")
d0, d1 = layer_depth("L2")
rel = [b for b in P3["boss"] if abs(b[2] - 6.76) < 1e-6 and b[0] > 0][0]
check(rel[0] <= d0 and d1 <= rel[1], f"L2 gallery layer {d0:.2f}-{d1:.2f} mm lies inside the Port A relief zone {rel[0]:.2f}-{rel[1]:.2f} mm")
l5 = S.m2_layer("L5")
base = by_net([f for f in l5 if f[0] in ("TI-B", "BI-B")])
for net, g in base.items():
    n_parts = 1 if g.geom_type == "Polygon" else len(g.geoms)
    check(n_parts == 1, f"base gallery {net} is one connected network ({n_parts} part)")
ok = True
for c in CH3:
    for r in ("TI", "BI"):
        own = "TI-B" if r == "TI" else "BI-B"
        ok &= base[own].contains(Point(*c["bleed"][r]))
check(ok, "every bleed capillary opens into its own base gallery stub")
bottom = P3["boss"][-1][1]
l4from, l4to = layer_depth("L4")
check(abs(l4from - bottom) < 1e-6, f"solid floor L4 starts at the boss bottom ({bottom} mm): base galleries cannot reach a boss")
fillL = m2_thickness() - bottom
check(abs(fillL - P3["fill"]["L"]) < 1e-6, f"fill restrictor = boss bottom to M2 bottom = {fillL:.1f} mm (spec {P3['fill']['L']})")
l6 = layer_depth("L6")
check(abs((l6[1] - l6[0]) - P3["bleed"]["L"]) < 1e-6, f"bleed capillary = L6 thickness = {l6[1]-l6[0]:.1f} mm (spec {P3['bleed']['L']})")

# ------------------------------------------------------------------ valves
vs = [c["valve"][r] for c in CH3 for r in ("TI", "BI")]
dmin = min(math.dist(a, b) for a, b in itertools.combinations(vs, 2))
check(dmin >= P3["lee_min_pitch"], f"valve centre spacing >= Lee minimum {P3['lee_min_pitch']} mm (min {dmin:.2f})")
wall = dmin - max(b[2] for b in P3["boss"])
check(wall >= 2.0, f"acrylic wall between neighbouring bosses >= 2.0 mm (min {wall:.2f})")
tube_clear = min(math.dist(v, (x, y)) - P3["valve_d"] / 2 - 1.0 for v in vs for (x, y, _, _) in RISERS.values())
check(tube_clear >= 1.5, f"valve bodies clear of the tube fittings (2 mm tube) by >= 1.5 mm (min {tube_clear:.2f})")
pc = min(math.dist(v, b) - P3["valve_d"] / 2 - 0.4 for v in vs for (b, _) in PURGE.values())
check(pc >= 1.0, f"valve bodies clear of the purge capillaries by >= 1.0 mm (min {pc:.2f})")
sc = min(math.dist(v, s) - P3["valve_d"] / 2 - 3.2 for v in vs for s in P3["screws"])
check(sc >= 1.0, f"valve bodies clear of the M3 nuts/spacers by >= 1.0 mm (min {sc:.2f})")

# ------------------------------------------------------------------ z stack
z = z3()
check(abs(z["m1a"] - (P["t_fg_comp"] + P["t_f0"] + P["t_f1"] + P["t_f2"] + P["t_cg"] + P["t_mem"])) < 1e-6,
      f"M1a sits on the V2 membrane at z = {z['m1a']:.2f} mm")
stud = z["pcbv_top"] + 4 - (z["f2"] + P["t_f2"] - 6)
print(f"     stack: M2 top (valve datum) z = {z['m2_top']:.2f}, valve tops {z['valve_top']:.2f}, board top {z['pcbv_top']:.2f}")
print(f"     M3 stud length from F2 insert (6 mm engaged) to above the valve board: ~{stud:.0f} mm")

print()
print("ALL CHECKS PASSED" if not fails else f"{len(fails)} CHECK(S) FAILED")
sys.exit(1 if fails else 0)
