"""Build the V2 drawing set (AutoCAD DXF R2018)."""
import sys
from dxfkit import new_doc
import sheet1_parts

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/out/OrganoPlate3L40_PressureLid_V2.dxf"


def main():
    doc = new_doc()
    sheet1_parts.build(doc, 0, 0)
    try:
        import sheet2_section
        sheet2_section.build(doc, 900, 0)
    except ImportError:
        pass
    try:
        import sheet3_pid
        sheet3_pid.build(doc, 1800, 0)
    except ImportError:
        pass
    try:
        import sheet4_tables
        sheet4_tables.build(doc, 2700, 0)
    except ImportError:
        pass
    # paper-space layouts: one A1 sheet per frame, viewport 1:1
    vl = doc.layers.add("VPORTS", color=8)
    vl.dxf.plot = 0
    names = ["S1 Parts", "S2 Section", "S3 Schematic", "S4 Tables"]
    for i, nm in enumerate(names):
        lay = doc.layouts.new(nm)
        lay.page_setup(size=(841, 594), margins=(0, 0, 0, 0), units="mm")
        lay.add_viewport(center=(420.5, 297), size=(841, 594),
                         view_center_point=(i * 900 + 420.5, 297), view_height=594,
                         dxfattribs={"layer": "VPORTS"})
    if "Layout1" in doc.layouts:
        doc.layouts.delete("Layout1")
    doc.set_modelspace_vport(height=650, center=(1770, 297))
    doc.saveas(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
