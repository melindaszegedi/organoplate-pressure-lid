"""Node map of the V3 valve deck: one row per lid node (80) plus the 8 box nodes / lid ports.
python export_csv_v3.py OrganoPlate3L40_PressureLid_V3_node_map.csv"""
import csv
import sys
from v3geom import CH3, RISERS, PURGE

OUT = sys.argv[1] if len(sys.argv) > 1 else "OrganoPlate3L40_PressureLid_V3_node_map.csv"
rows = [["node", "chip_no", "chip_id", "lane", "compartment_well", "zone",
         "compartment_x_mm", "compartment_y_mm", "valve_x_mm", "valve_y_mm", "sensor_x_mm", "sensor_y_mm",
         "bleed_x_mm", "bleed_y_mm", "supply_gallery", "base_gallery", "outlet_chamber",
         "valve_index_v", "driver_ic", "driver_output", "sensor_cs"]]
for c in CH3:
    for r in ("TI", "BI"):
        v = c["v_index"][r]
        out_ch = ("TO-" if r == "TI" else "BO-") + c["zone"]
        cx, cy = c["comp"][r]
        rows.append([f"N{c['num']:02d}-{r}", c["num"], c["id"], "top (vascular)" if r == "TI" else "bottom (brain side)",
                     c["nodes"][r]["well"], c["zone"], f"{cx:.3f}", f"{cy:.3f}",
                     f"{c['valve'][r][0]:.3f}", f"{c['valve'][r][1]:.3f}",
                     f"{c['sensor'][r][0]:.3f}", f"{c['sensor'][r][1]:.3f}",
                     f"{c['bleed'][r][0]:.3f}", f"{c['bleed'][r][1]:.3f}",
                     "TI-S" if r == "TI" else "BI-S", "TI-B" if r == "TI" else "BI-B", out_ch,
                     v, f"U{v // 8 + 1}", v % 8, v])
rows.append([])
rows.append(["lid_port", "net", "box_node", "x_mm", "y_mm", "purge_bleed_x_mm", "purge_bleed_y_mm", "purge_bleed_spec"])
box = {"TI-S": "N1", "BI-S": "N2", "TI-B": "N3", "BI-B": "N4", "TO-L": "N5", "BO-L": "N6", "TO-R": "N7", "BO-R": "N8"}
for name, (x, y, src, net) in RISERS.items():
    pb = PURGE.get(name)
    rows.append([name, net, box[name], f"{x:.3f}", f"{y:.3f}",
                 f"{pb[0][0]:.3f}" if pb else "", f"{pb[0][1]:.3f}" if pb else "", pb[1] if pb else "no purge (gas flows in)"])
with open(OUT, "w", newline="") as f:
    csv.writer(f).writerows(rows)
print(len(CH3) * 2, "lid nodes +", len(RISERS), "ports ->", OUT)
