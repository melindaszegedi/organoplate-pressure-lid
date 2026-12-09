OrganoPlate 3-lane 40 - Pressure lid V3 "valve deck" : parametric generator
=========================================================================

V3 = the V2 reservoir lid (unchanged) + a new stack above the membrane that carries the valves:
M1a/M1b outlet chambers, B1 buffer pockets, PCB-S sensor board, M2 valve manifold, 80 Lee valves, PCB-V.

  pip install ezdxf shapely matplotlib numpy cadquery vtk pillow
  python run_all.py              # everything -> out_v3/
  python run_all.py --no-3d      # drawings, PDF, CSV, fab pack only (fast)

Files
  v2geom.py, dxfkit.py, sheet2_section.py, sheet3_pid.py, build_step.py   V2 code reused (reservoir lid, symbols)
  v3geom.py        ALL V3 dimensions (dict P3) + feature positions per chip
  v3shapes.py      2D shapes of every V3 layer, tagged by pneumatic net (drawings, 3D and checks use these)
  verify_v3.py     clearance / connectivity checks - run after every change
  node_sim.py      time-domain model of one inlet node (valve pulses, ripple, coil power, valve life)
  budget_v3.py     restrictors, heat and gas estimates for the tables
  sheet1_v3.py ... sheet5_v3.py, dxfkit3.py, build_dxf_v3.py   AutoCAD drawing set (5 sheets + layouts)
  build_step_v3.py 3D STEP assembly;  render3d_v3.py  offscreen renders
  export_csv_v3.py node map;  fabpack_v3.py  per-part laser / PCB DXFs;  render_v3.py, zoom_v3.py  PDF / checks

Typical edits (v3geom.py, P3)
  boss              Lee 2-port plug-in boss depths/diameters - set from the current Lee drawing LCFX0300250B
  valve_ins, vpin_sp  valve nose length, contact-pin spacing - from the Lee valve drawing
  m2_layers         M2 laminate thicknesses (L2 must stay inside the Port A relief zone; verify_v3 checks it)
  fill / bleed      restrictor bore and length (fill length = M2 thickness - boss depth; bleed length = L6)
  pocket_w/h, t_b1_layer, n_b1   buffer pocket size (node volume -> valve pulse rate, see node_sim.py)
  RISERS / PURGE    tube ports and purge bleeds on the M2 top face
