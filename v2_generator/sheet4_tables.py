"""Sheet 4 - node map, hydraulic sizing, BOM, notes."""
from dxfkit import text, mtext, frame, table
from v2geom import P, chips, pin_length
from hydraulic_calc import capillary_table, chip_numbers

CH = chips()


def node_rows():
    rows = [["#", "Chip", "TI", "BI", "TO", "BO", "Gel (sealed)", "IN nodes", "OUT nodes", "TI port X", "TI port Y"]]
    for c in CH:
        n = c["nodes"]
        rows.append([f"{c['num']:02d}", c["id"], n["TI"]["well"], n["BI"]["well"], n["TO"]["well"], n["BO"]["well"],
                     "/".join(c["gel"]), f"{n['TI']['bank']}/{n['BI']['bank'][3:]}",
                     f"{n['TO']['bank']}/{n['BO']['bank'][4:]}",
                     f"{n['TI']['port'][0]:.3f}", f"{n['TI']['port'][1]:.3f}"])
    return rows


def build(doc, ox, oy):
    sp = doc.modelspace()
    frame(sp, ox, oy, "Sheet 4 - Node map, hydraulic sizing, BOM, notes", 4, 4, "NTS")
    # node map
    text(sp, "NODE MAP  (ports on cover, plate-centre coordinates, mm)", ox + 20, oy + 552, 3.2, "01-TEXT", "BL")
    table(sp, ox + 20, oy + 548, [8, 12, 10, 10, 10, 10, 20, 24, 26, 16, 16], 6.2, node_rows(), h=2.2)
    text(sp, "BI port = TI + (0, -6.75)   TO port = TI + (6.75, 0)   BO port = TI + (6.75, -6.75)",
         ox + 20, oy + 290, 2.4, "01-TEXT", "ML")
    text(sp, "Node numbering: chip n -> IN-(2n-1) = TI, IN-2n = BI, OUT-(2n-1) = TO, OUT-2n = BO",
         ox + 20, oy + 284, 2.4, "01-TEXT", "ML")

    # hydraulics
    cn = chip_numbers()
    text(sp, "HYDRAULIC SIZING  (flow Q uL/min  /  wall shear dyn/cm2, for P_IN - P_OUT)", ox + 200, oy + 552, 3.2, "01-TEXT", "BL")
    rows, cols = capillary_table(pin_length() * 1e-3)
    table(sp, ox + 200, oy + 548, cols, 7.0, rows, h=2.3)
    hyd = (
        f"Assumed chip perfusion channel: {cn['w_um']:.0f} x {cn['h_um']:.0f} um, {cn['L_mm']:.0f} mm long (VERIFY with MIMETAS spec), "
        f"medium viscosity {cn['mu_mPas']} mPa s at 37 C -> R_chip = {cn['Rchip']:.1e} Pa s/m3.\\P"
        f"Wall shear 1 dyn/cm2 needs ~{cn['Q_1dyn']:.0f} uL/min but only ~{cn['dP_1dyn']:.0f} Pa across the chip - "
        "far too small to control directly, hence the series capillary resistor (pin length "
        f"{pin_length():.2f} mm, R_cap >> R_chip).\\P"
        f"Compartment 5.55 x 5.55 x 16 mm = ~{cn['res_uL']:.0f} uL; full-height hydrostatic head = {cn['res_head_mbar']:.1f} mbar "
        "(corrected in software from integrated flow).\\P"
        "Capillary ID is the range selector: 50 um for 0.5-30 uL/min, 65 um for 1-80 uL/min, 100 um for high-shear Mode R. "
        "R_cap scales with 1/d^4 -> calibrate every pin on the bench (gravimetric or a thermal flow sensor) and store R per node."
    )
    mtext(sp, hyd, ox + 200, oy + 500, 2.4, 330, "01-TEXT")

    # BOM
    bom = [["Item", "Qty", "Description / specification"],
           ["1-8", "1 ea", "Lid stack parts per sheet 1 (CB Al 6061; SK/F0/F1/F2/CVR PMMA or PC; FG/CG Pt-silicone; MEM PTFE 0.2 um)"],
           ["9", "80+", "Inlet pins = capillary resistors: PEEK tubing 1/32in OD x 0.0025in (65 um) ID, 12.75 mm, square-cut"],
           ["10", "80+", "Outlet pins: PEEK tubing 1/32in OD x 0.010in (0.25 mm) ID, 12.75 mm"],
           ["11", "80", "Mode S blanking plugs for drain holes: 1/32in PEEK/PTFE rod, 4 mm, press-fit"],
           ["12", "80", "Mode R check valves: silicone umbrella valve <= d4 mm, low cracking pressure (match seat to datasheet)"],
           ["13", "160", "Gas couplers: 18G (1.27 mm OD) blunt stainless tube, 12 mm, press-fit in cover"],
           ["14", "160", "Gas lines: 1/16in OD PTFE/PU, blue = IN, red = OUT, silicone sleeve onto coupler"],
           ["15", "4 + 8", "M4 x 50 studs + springs + knurled nuts (plate clamp); M3 x 10 + heat-set inserts (cover)"],
           ["16", "20", "Node boards (8 nodes): 3/2 NC mini solenoid valves, gauge sensors, 5 mL buffers, driver, I2C mux"],
           ["17", "2", "Rail regulators: electronic proportional (IN 0-600 mbar, OUT 0-100 mbar) or microfluidic controllers"],
           ["18", "1", "Gas: 5% CO2/air premix + regulator, 37 C humidifier, 0.2 um filters, 0.8 bar relief valve"],
           ["19", "1", "MCU + PC software (setpoints, level tracking, return pulses, logging, alarms)"]]
    text(sp, "BILL OF MATERIALS (prototype)", ox + 200, oy + 436, 3.2, "01-TEXT", "BL")
    table(sp, ox + 200, oy + 432, [14, 14, 202], 6.4, bom, h=2.25)

    from hydraulic_calc import worked_example
    ex = worked_example()
    wex = (
        "WORKED EXAMPLE - one chip, 65 um capillaries, Mode R\\P"
        f"Targets: top (vascular) channel {ex['q_top']:.0f} uL/min (= {ex['tau_top']:.1f} dyn/cm2), bottom (brain-side) "
        f"channel {ex['q_bot']:.0f} uL/min, chip pressure {ex['p_chip']:.1f} mbar, transmural top>bottom {ex['dp_tm']:.1f} mbar. "
        f"Compartment levels: inlet 11 mm, outlet 2 mm above floor.\\P"
        f"OUT-01 (TO) = P_chip - rho g h(TO surface -> chip, {ex['head_out']:.2f} mbar) = {ex['P_TO']:.2f} mbar\\P"
        f"OUT-02 (BO) = P_TO - transmural = {ex['P_BO']:.2f} mbar\\P"
        f"IN-01 (TI)  = P_TO + Q_top x R_total - level difference ({ex['d_level']:.2f} mbar) = {ex['P_TI']:.1f} mbar\\P"
        f"IN-02 (BI)  = P_BO + Q_bot x R_total - level difference = {ex['P_BI']:.2f} mbar\\P"
        f"Compartment endurance (90 % of ~480 uL): top {ex['t_top_min']:.0f} min at this shear -> needs Mode R return "
        f"pulses (~every 10 min); bottom {ex['t_bot_h']:.1f} h -> Mode S possible with periodic sampling.\\P"
        "Resolution: +/-0.2 mbar on IN-01 = +/-0.2 % flow; outlet-node sensors in the 0-50 mbar / +/-10 mbar class "
        "give ~0.05 mbar (5 Pa) on chip and transmural pressure."
    )
    mtext(sp, wex, ox + 20, oy + 270, 2.6, 580, "01-TEXT")

    notes = (
        "VERIFY BEFORE CUTTING\\P"
        "1. Well pitch 4.50 mm (V1 used 4.565). Measure A1-A24 = 103.5 mm.\\P"
        "2. Plate height (14.40 assumed), well depth (11.5), well opening (3.6) and that the plate top is flat "
        "enough for a face seal (no raised rim above the wells).\\P"
        "3. Perfusion channel cross-section and length (sets R_chip and shear).\\P"
        "4. Umbrella valve seat geometry vs. chosen part.\\P"
        "5. Microscope stage insert accepts 160 x 110 mm carrier; objective clearance at edge chips.\\P\\P"
        "ASSEMBLY / USE\\P"
        "a. Glue pins flush with F1 top (UV epoxy, biocompatible); check tip height 8.0 below FG face with a gauge.\\P"
        "b. Bond SK+F0+F1+F2 (solvent/thermal for PMMA) - leak test each compartment at 300 mbar.\\P"
        "c. Load gel + cells as usual. Fill each perfusion well with >= 70 uL so pin tips are submerged.\\P"
        "d. Lower lid onto plate (pins enter wells), clamp to 0.20-0.25 mm gasket compression.\\P"
        "e. Fill TI/BI compartments with medium; leave TO/BO empty (Mode S) or fill for Mode R.\\P"
        "f. Fit membrane + cover gasket + cover; connect IN (blue) / OUT (red) harness.\\P"
        "g. Medium change / sampling: remove cover (8 screws), pipette, refit - plate stays sealed.\\P\\P"
        "STERILISATION\\P"
        "PMMA: 70% EtOH + UV or EtO (no autoclave). PC/PEEK/316L/silicone parts: EtO or low-temp methods. "
        "Gas side is behind 0.2 um membrane.\\P\\P"
        "V1 -> V2\\P"
        "V1: one port, shared cavities -> all wells at one pressure, no flow control.\\P"
        "V2: 160 isolated compartments, separate IN/OUT domains, flow set by capillary resistor + "
        "node pressure, chip pressure and transmural pressure set per chip, gel wells sealed.\\P\\P"
        "VALIDATION PLAN\\P"
        "1) Dye test on 2 chips: confirm unidirectional flow & no inlet-outlet crosstalk.\\P"
        "2) Gravimetric flow vs P_IN for each capillary class.\\P"
        "3) 72 h sterile run with medium only (evaporation, pH, leaks).\\P"
        "4) Cells: compare tubule barrier (TEER / dextran) rocker vs Mode S vs Mode R."
    )
    mtext(sp, notes, ox + 640, oy + 552, 2.4, 188, "01-TEXT")
