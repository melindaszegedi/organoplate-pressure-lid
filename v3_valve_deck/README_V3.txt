OrganoPlate 3-lane 40 - PRESSURE LID V3 "VALVE DECK"  (alternative to V2 with the valves on the lid)
=====================================================================================================
Drawn 2026-11-20. Base: V2 reservoir lid OP3L40-PLV2 (everything below the membrane is unchanged).

WHAT CHANGES COMPARED WITH V2
  V2: 160 valves + 160 sensors in a box outside the incubator, 160 gas tubes to the lid.
  V3: 80 Lee 2-port valves + 80 sensors ON the lid (one per inlet compartment, TI and BI),
      outlet compartments joined into 4 shared chambers (2 zones x TO/BO), 8 tubes + 1 cable to a small box.
  Flow is still set per lane on every chip. Chip pressure and transmural pressure become per ZONE
  (2 zones of 20 chips, left / right half of the plate) instead of per chip.

FILES
  OrganoPlate3L40_PressureLid_V3.dxf          AutoCAD drawing set, 5 sheets + 5 print layouts (S1-S5)
  OrganoPlate3L40_PressureLid_V3_sheets.pdf   the same 5 sheets as an A1 PDF
  OrganoPlate3L40_PressureLid_V3_3D_step.zip  3D model of the whole lid (STEP; AutoCAD: IMPORT)
  OrganoPlate3L40_PressureLid_V3_node_map.csv every node: compartment, valve, sensor, bleed, gallery, driver channel
  renders/                                   exploded, assembled and cut-away views
  PressureLid_V3_fabrication_pack/           one 1:1 DXF per laser-cut part and per PCB outline
  PressureLid_V3_generator.zip               Python scripts that build all of the above (python run_all.py)

  Sheet 1  pneumatic layers M1a, M1b, B1, G1, PCB-S, G2 (1:1)
  Sheet 2  valve manifold M2 (six laminate layers L1-L6), valve board PCB-V, Lee boss detail (10:1)
  Sheet 3  chip detail with every layer (5:1), section A-A through an inlet node (5:1), stack elevation
  Sheet 4  pneumatic / fluidic schematic (control box, incubator wall, lid)
  Sheet 5  tables: parts and processes, nets, restrictors, node control, heat and gas, V2 vs V3, checks, sequence

OPEN IN AUTOCAD
  OPEN -> Files of type: DXF -> pick the .dxf.  SAVEAS -> AutoCAD 2018 Drawing (*.dwg) for a DWG.
  Layer names say how each line is made: <PART>-THRU (laser through-cut), HOLES-DRILL (drill after bonding),
  M2-CNC-BOSS-AFTER-BONDING (finish the valve bosses on a CNC). Colours show the pneumatic nets.

KEY NUMBERS (first-order estimates - see sheet 5)
  valve pulses        top lane 1.1/s, bottom lane 0.7/s (node_sim.py)
  node ripple         top 0.59 mbar p-p (0.6 % flow), bottom 0.13 mbar p-p (1.7 % flow)
  heat on the lid     0.37 W -> deck +0.7 K, medium ~+0.1 K
                      (moving V2's 160 PWM valves onto the lid would be ~25 W)
  valve life          ~102 days continuous at Lee's 10 M-cycle minimum (plug-in, replaceable)
  gas use             ~61 mL/min (V2 estimate ~261 mL/min)
  lid height          73 mm above the plate top (V2 cover: 27 mm + tubing)

CHECK BEFORE CUTTING
  1. Lee boss: get the current Lee drawings LCFX0300250B (boss) and the valve outline; the boss depths, the
     valve nose length (6.9 mm) and the contact-pin spacing (3.5 mm) here are layout values. Bosses are cut
     on a CNC with Lee tool TTTA0000250B after the six M2 layers are bonded.
  2. Lee valve price / lead time: ask Lee Products Ltd (UK). Costs on sheet 5 assume ~GBP 50 per valve.
  3. DPS368 sensors read 300-1200 hPa absolute: inlet set points up to ~180 mbar gauge.
  4. Measure the medium temperature on the first 2-chip prototype (thermocouple in a dummy well).
  5. Everything inherited from V2: well pitch, plate height, pin depth.
