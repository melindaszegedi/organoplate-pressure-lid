"""V3 fabrication pack: one 1:1 DXF per laser-cut part and per PCB outline.
python fabpack_v3.py outdir"""
import os
import sys
import ezdxf
from dxfkit import text, rrect
from dxfkit3 import paint, draw_geom, draw_prim
from v3geom import P3, m2_thickness, layer_depth
import v3shapes as S

OUT = sys.argv[1] if len(sys.argv) > 1 else "PressureLid_V3_fabrication_pack"
LAY = {"CUT": 7, "HOLES_DRILL": 1, "CNC_AFTER_BONDING": 6, "PCB_OUTLINE": 3, "PCB_DRILL": 1,
       "COMPONENT_REF_BOTTOM": 8, "INFO_DO_NOT_CUT": 8}


def new():
    doc = ezdxf.new("R2018", setup=True, units=4)
    doc.header["$MEASUREMENT"] = 1
    for n, c in LAY.items():
        doc.layers.add(n, color=c)
    doc.layers.get("INFO_DO_NOT_CUT").dxf.plot = 0
    if "CAD" not in doc.styles:
        doc.styles.add("CAD", font="arial.ttf")
    for n in ("01-TEXT",):
        doc.layers.add(n, color=8)
    return doc


def info(sp, lines):
    for i, s in enumerate(lines):
        t = sp.add_text(s, height=3.0 if i == 0 else 2.2, dxfattribs={"layer": "INFO_DO_NOT_CUT", "style": "CAD"})
        t.set_placement((-P3["L"] / 2, P3["W"] / 2 + 14 - 5 * i))


PARTS = [
    ("M1a_chamber_layer_2mm", "M1A", "cast acrylic 2.0 mm, qty 1", ["Bond to M1b (solvent cement, keep it out of the slots)."]),
    ("M1b_chamber_cap_3mm", "M1B", "cast acrylic 3.0 mm, qty 1", []),
    ("B1_buffer_block_4mm_x3", "B1", "cast acrylic 4.0 mm, qty 3 (identical), bond on M3 rods", []),
    ("G1_pocket_gasket_0p5mm", "G1", "Pt-cured silicone 0.5 mm Shore A 40, qty 1 (laser or knife)", []),
    ("G2_manifold_gasket_0p5mm", "G2", "Pt-cured silicone 0.5 mm Shore A 40, qty 1 (laser; holes may be punched 1.2 mm)", []),
]
for nm, _ in P3["m2_layers"]:
    a, b = layer_depth(nm)
    PARTS.append((f"M2_{nm}_valve_manifold_{b - a:g}mm".replace(".", "p"), "M2" + nm,
                  f"cast acrylic {b - a:g} mm, qty 1 - part of the M2 stack (depth {a:g}-{b:g} mm below the top face)",
                  ["Bond L1..L6 in order on M3 rods, then CNC the 80 bosses (layer CNC_AFTER_BONDING, Lee tool TTTA0000250B)",
                   "and drill the d0.80 restrictor holes through L4-L6 / L6 (layer HOLES_DRILL)."]))


def main():
    os.makedirs(OUT, exist_ok=True)
    for fname, key, spec, notes in PARTS:
        doc = new()
        sp = doc.modelspace()
        rrect(sp, 0, 0, P3["L"], P3["W"], P3["r"], "CUT")
        feats = S.LAYERS[key]()
        pilot = P3["boss_pilot"] if key.startswith("M2") else None
        paint(sp, feats, 0, 0, "CUT", drill_layer="HOLES_DRILL" if key not in ("G1", "G2") else "CUT",
              cnc_layer="CNC_AFTER_BONDING", colors=False, pilot=pilot)
        info(sp, [f"OP3L40 pressure lid V3 - {fname}", spec, "1:1, mm, top view, A1 corner top-left. Layers: CUT / HOLES_DRILL / "
                  "CNC_AFTER_BONDING (do not laser) / INFO_DO_NOT_CUT"] + notes)
        p = os.path.join(OUT, "laser_dxf", fname + ".dxf")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        doc.saveas(p)
    for fname, key, tab_note in (("PCB-S_sensor_board_outline_drill", "PCBS", "sensors on the BOTTOM side"),
                                 ("PCB-V_valve_board_outline_drill", "PCBV", "valve pins soldered from the top")):
        doc = new()
        sp = doc.modelspace()
        draw_geom(sp, S.outline_tab().simplify(0.01), 0, 0, "PCB_OUTLINE")
        feats = S.LAYERS[key]()
        paint(sp, feats, 0, 0, "PCB_OUTLINE", drill_layer="PCB_DRILL", colors=False)
        if key == "PCBS":
            for net, g in S.sensors():
                draw_prim(sp, S.prim_of(g), 0, 0, "COMPONENT_REF_BOTTOM")
        info(sp, [f"OP3L40 pressure lid V3 - {fname}", f"FR4 1.6 mm; {tab_note}; mechanical layer for the PCB house",
                  "PCB_OUTLINE = board edge and cut-outs, PCB_DRILL = plated/non-plated holes as noted on sheet 1/2"])
        p = os.path.join(OUT, "pcb_dxf", fname + ".dxf")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        doc.saveas(p)
    print("fab pack ->", OUT)


if __name__ == "__main__":
    main()
