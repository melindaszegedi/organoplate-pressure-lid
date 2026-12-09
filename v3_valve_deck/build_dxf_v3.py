"""Build the V3 valve-deck drawing set (AutoCAD DXF R2018, 5 sheets + 5 plot layouts)."""
import os
import sys
from dxfkit3 import new_doc
import sheet1_v3, sheet2_v3, sheet3_v3, sheet4_v3, sheet5_v3

OUT = sys.argv[1] if len(sys.argv) > 1 else "OrganoPlate3L40_PressureLid_V3.dxf"
NODE_SIM = sys.argv[2] if len(sys.argv) > 2 else "node_sim.json"
NAMES = ["S1 Pneumatic layers", "S2 Valve manifold", "S3 Detail+Section", "S4 Schematic", "S5 Tables"]
SHEETS = [(i * 900, 0) for i in range(len(NAMES))]


def main():
    doc = new_doc()
    n = len(NAMES)
    sheet1_v3.build(doc, *SHEETS[0], n_sheets=n)
    sheet2_v3.build(doc, *SHEETS[1], n_sheets=n)
    sheet3_v3.build(doc, *SHEETS[2], n_sheets=n)
    sheet4_v3.build(doc, *SHEETS[3], n_sheets=n)
    sheet5_v3.build(doc, *SHEETS[4], n_sheets=n, node_sim_json=NODE_SIM)
    vl = doc.layers.add("VPORTS", color=8)
    vl.dxf.plot = 0
    for i, nm in enumerate(NAMES):
        lay = doc.layouts.new(nm)
        lay.page_setup(size=(841, 594), margins=(0, 0, 0, 0), units="mm")
        lay.add_viewport(center=(420.5, 297), size=(841, 594), view_center_point=(i * 900 + 420.5, 297),
                         view_height=594, dxfattribs={"layer": "VPORTS"})
    if "Layout1" in doc.layouts:
        doc.layouts.delete("Layout1")
    doc.set_modelspace_vport(height=650, center=(2220, 297))
    doc.saveas(OUT)
    print("saved", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
