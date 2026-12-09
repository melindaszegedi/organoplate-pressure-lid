# Active pressure lid for the MIMETAS OrganoPlate 3-lane 40

Parametric CAD generators for a lid that **actively controls pressure and flow** in each chip of a MIMETAS OrganoPlate 3-lane 40, in place of a single-port passive lid. I designed it during my placement in the Salman lab (University of Oxford) for blood-brain-barrier models under controlled flow.

![V3 assembled](renders/V3_assembled.png)

## Two designs

### `v2_generator/`: 160 sealed compartments
One sealed compartment per inlet and outlet well, each fed through a **capillary flow resistor**, with valves and sensors in a control box outside the incubator.

```bash
pip install ezdxf shapely matplotlib cadquery
python build_dxf.py  OrganoPlate3L40_PressureLid_V2.dxf      # AutoCAD drawing set (4 sheets)
python build_step.py OrganoPlate3L40_PressureLid_V2_3D.step  # 3D assembly
python export_csv.py node_map.csv                             # 160 pressure nodes
python verify.py OrganoPlate3L40_PressureLid_V2.dxf           # clearance and consistency checks
```

All dimensions are in `v2geom.py`. Change one value and every sheet, the 3D model and the node map update together.

### `v3_valve_deck/`: valves on the lid
80 two-port valves and 80 sensors sit **on the lid**, outlet compartments merge into 4 shared chambers, and the 160 tubes become 8 tubes and 1 cable. Per-lane flow control is kept, at roughly a quarter of the gas use. `python run_all.py` builds the 5-sheet DXF set, the STEP model, laser-cut fabrication files and the renders. See `v3_valve_deck/README_V3.txt` for the numbers.

| | V2 | V3 |
|---|---|---|
| Valves | 160, off-lid | 80, on-lid |
| Tubes to lid | 160 | 8 + 1 cable |
| Gas use (est.) | ~261 mL/min | ~61 mL/min |
| Heat on lid | ~0 W | 0.37 W (+0.7 K deck) |

![V3 exploded](renders/V3_exploded.png)

## Related
The flow inside each chip was simulated in **[organoplate-chip-cfd](https://github.com/melindaszegedi/organoplate-chip-cfd)**, an OpenFOAM-validated CFD and dextran transport model.

## Status and credits
This is a research design, not a validated product: key numbers are first-order estimates. OrganoPlate is a trademark of MIMETAS B.V.; this project is independent and not endorsed by MIMETAS. Designed in the Salman lab, University of Oxford, with help from Claude.
