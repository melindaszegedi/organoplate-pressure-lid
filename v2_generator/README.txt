OrganoPlate 3-lane 40 - Active pressure lid V2 : parametric generator
=====================================================================
All dimensions live in v2geom.py -> dict P (mm). Change a value, re-run, and every
sheet, the 3D model and the node map update together.

  pip install ezdxf shapely matplotlib cadquery
  python build_dxf.py  OrganoPlate3L40_PressureLid_V2.dxf      # AutoCAD drawing set (4 sheets + 4 plot layouts)
  python build_step.py OrganoPlate3L40_PressureLid_V2_3D.step  # 3D assembly (AutoCAD: IMPORT command)
  python export_csv.py node_map.csv                             # 160 nodes: wells, pin/port XY, bank channel
  python verify.py OrganoPlate3L40_PressureLid_V2.dxf           # clearance / consistency checks

Typical edits
  pitch           4.5    -> set to your measured well pitch if the plate is not SBS
  tip_depth       8.0    -> pin tip depth below plate top (keep it under the liquid surface)
  t_f2            16.0   -> compartment height (volume ~ 30 mm2 x t_f2)
  valve_seat_d    4.0    -> match the umbrella valve you buy
  plate_H         14.40  -> measured OrganoPlate height (sets clamp gap)
Hydraulic assumptions (channel 400 x 220 um x 9 mm, viscosity 0.75 mPa s) are in hydraulic_calc.py.
