"""V3 sheet 5 - tables: parts and processes, nets, restrictors, node control, budgets, V2 vs V3, open checks."""
from dxfkit import text, mtext, table
from dxfkit3 import frame3
from v2geom import P
from v3geom import P3, PURGE, RISERS, m2_thickness
from budget_v3 import compute


def build(doc, ox, oy, n_sheets=5, node_sim_json=None):
    sp = doc.modelspace()
    frame3(sp, ox, oy, "Sheet 5 - Tables: parts, nets, sizing, budgets, V2 vs V3", 5, n_sheets, "-")
    b = compute(node_sim_json)
    z = b["z"]
    ns = b["node_sim"] or {}

    def title(s, x, y):
        text(sp, s, ox + x, oy + y, 3.0, "01-TEXT", "BL")

    # 1 parts ------------------------------------------------------------------
    title("1  NEW PARTS (above the V2 membrane) AND HOW TO MAKE THEM", 25, 548)
    rows = [["#", "Part", "Thk", "Material", "Process", "Qty", "Function"],
            ["1", "M1a chamber layer", "2.0", "cast PMMA", "laser cut", "1", "joins outlet compartments into 4 zone chambers"],
            ["2", "M1b chamber cap", "3.0", "cast PMMA", "laser cut, bond to M1a", "1", "closes slots, passes 80 node holes"],
            ["3", "B1 buffer block", "3 x 4.0", "cast PMMA", "laser cut, bond 3", "3", "80 buffer pockets 0.81 mL"],
            ["4", "G1 pocket gasket", "0.5", "Pt silicone A40", "laser / knife", "1", "seals pockets to PCB-S"],
            ["5", "PCB-S sensor board", "1.6", "FR4 4-layer", "PCB + SMT", "1", "80 DPS368 inside the pockets"],
            ["6", "G2 manifold gasket", "0.5", "Pt silicone A40", "laser / punch", "1", "seals PCB-S to M2"],
            ["7-12", "M2 valve manifold L1-L6", f"{m2_thickness():.1f}", "cast PMMA", "laser, bond, CNC bosses, drill", "1 set",
             "80 valve bosses, galleries, restrictors"],
            ["13", "PCB-V valve board", "1.6", "FR4 2-layer", "PCB + SMT", "1", "valve drivers, cable"],
            ["-", "Lee LHD 2-port NC plug-in", "-", "LHDB1242115H", "buy (Lee Products UK)", "80", "fill valve per inlet node"],
            ["-", "Infineon DPS368", "-", "2.0x2.5x1.1", "buy", "81", "node sensors + 1 ambient reference"],
            ["-", "PEEK 125 um x 5.0 / PEEKsil 25 um x 2.0", "-", "1/32in OD", "cut, glue", "80+80", "fill / bleed restrictors"],
            ["-", "18G couplers, purge capillaries", "-", "SS / PEEK", "press / glue", "8 + 6", "tube ports, purge bleeds"],
            ["-", "M3 studs, nuts, 17.8 mm spacers", "-", "SS / Al", "buy", "8", "clamp stack into V2 F2 inserts"]]
    table(sp, ox + 25, oy + 543, [10, 62, 14, 28, 50, 12, 92], 7.0, rows, h=2.1)

    # 2 nets -------------------------------------------------------------------
    title("2  PNEUMATIC NETS ON THE LID", 25, 432)
    rows = [["Net", "Layer", "Serves", "Driven by (box)", "Typical", "Lid port"],
            ["TI-S", "M2-L2", "40 TI valves (Port A)", "N1", "SP + 20 mbar", f"({RISERS['TI-S'][0]}, {RISERS['TI-S'][1]})"],
            ["BI-S", "M2-L2", "40 BI valves (Port A)", "N2", "SP + 4 mbar", f"({RISERS['BI-S'][0]}, {RISERS['BI-S'][1]})"],
            ["TI-B", "M2-L5", "40 TI node bleeds", "N3 + purge", "SP - 10 mbar", f"({RISERS['TI-B'][0]}, {RISERS['TI-B'][1]})"],
            ["BI-B", "M2-L5", "40 BI node bleeds", "N4 + purge", "SP - 2 mbar", f"({RISERS['BI-B'][0]}, {RISERS['BI-B'][1]})"],
            ["TO-L / TO-R", "M1a", "20 TO compartments each", "N5 / N7 + purge", "chip P", "(-40.5, 38.5) / (50.0, 38.5)"],
            ["BO-L / BO-R", "M1a", "20 BO compartments each", "N6 / N8 + purge", "chip P - dP_tm", "(-47.25, -34) / (47.25, -34)"],
            ["N01-TI ... N40-BI", "M1-B1-PCB-S", "1 compartment + pocket", "lid valve", "per lane", "-"]]
    table(sp, ox + 25, oy + 427, [34, 26, 46, 30, 30, 54], 7.0, rows, h=2.1)

    # 3 restrictors -------------------------------------------------------------
    title("3  RESTRICTORS (air, 37 C, Poiseuille)", 25, 358)
    rows = [["Name", "Spec", "R (Pa s/m3)", "Role"]]
    for name, spec, R, role in b["restrictors"]:
        rows.append([name, spec, f"{R:.2e}", role])
    table(sp, ox + 25, oy + 353, [34, 62, 24, 100], 7.0, rows, h=2.1)

    # 4 node control ------------------------------------------------------------
    title("4  INLET NODE CONTROL (node_sim.py, pulse-on-demand, isothermal)", 25, 302)
    rows = [["Quantity", "Top lane TI", "Bottom lane BI"]]
    keys = [("setpoint_mbar", "set point (mbar)", "{:.1f}"), ("supply_mbar", "supply gallery (mbar)", "{:.1f}"),
            ("base_mbar", "base gallery (mbar)", "{:.1f}"), ("flow_mean_uL_min", "mean flow (uL/min)", "{:.2f}"),
            ("pulses_per_s", "valve pulses per second", "{:.2f}"), ("ripple_pp_mbar", "node ripple p-p (mbar)", "{:.2f}"),
            ("flow_ripple_pp_percent", "flow ripple p-p (%)", "{:.2f}"), ("tau_bleed_s", "bleed time constant (s)", "{:.0f}"),
            ("coil_power_mW", "coil power per valve (mW)", "{:.1f}"),
            ("valve_life_days_at_min_spec", "days to 10 M cycles (Lee min.)", "{:.0f}")]
    names = [k for k in ns if not k.startswith("lid")]
    for key, lab, fmt in keys:
        rows.append([lab] + [fmt.format(ns[n][key]) if ns else "-" for n in names[:2]])
    table(sp, ox + 25, oy + 297, [62, 34, 34], 7.0, rows, h=2.1)
    mtext(sp, "Model: node = compartment headspace + 0.81 mL pocket; drain through the 65 um pin at 26 / 2 uL/min; "
              "valve opens 4-30 ms (2 ms dead time), 20 uL trapped outlet volume empties after each pulse; "
              "sensor 50 Hz, 0.5 Pa noise. Run time limited by the compartment (~12 min at 1 dyn/cm2 in Mode S).",
          ox + 160, oy + 297, 2.1, 110, "01-TEXT-NOTE")

    # 5 budgets -----------------------------------------------------------------
    h = b["heat"]
    g = b["gas"]
    title("5  HEAT AND GAS ON THE LID", 25, 212)
    rows = [["Item", "Value", "Note"],
            ["valve coils (80)", f"{h['valve_coils_W']:.2f} W", "12 V pulses, from node_sim"],
            ["sensors + drivers", f"{h['electronics_W']:.2f} W", "81 DPS368 at 50 Hz, 10 shift-register drivers"],
            ["total on the lid", f"{h['total_W']:.2f} W", f"V2 valves moved onto the lid with PWM: ~{h['v2_on_lid_if_160_pwm_W']:.0f} W"],
            ["deck temperature rise", f"{h['deck_rise_K']:.1f} K", "keeps the manifold above dew point"],
            ["share reaching the plate", f"{h['fraction_into_plate'] * 100:.0f} %", "B1 air pockets insulate"],
            ["medium temperature rise", f"~{h['medium_rise_K']:.1f} K", "check with a dummy-well thermocouple"],
            ["gas use, V3", f"{g['total_mL_min']:.0f} mL/min", f"10 L / 200 bar cylinder ~{b['cylinder_days_10L_200bar']:.0f} days"],
            ["gas use, V2 (same method)", f"{g['v2_estimate_mL_min']:.0f} mL/min", f"~{b['v2_cylinder_days']:.0f} days"]]
    table(sp, ox + 25, oy + 207, [50, 24, 96], 7.0, rows, h=2.1)

    # 6 comparison --------------------------------------------------------------
    title("6  V2 vs V3", 440, 548)
    rows = [["", "V2 (valves in the box)", "V3 (valve deck)"],
            ["tubes through the incubator port", "160", "8"],
            ["valves / sensors", "160 S070 / 160 ABP2", "80 Lee LHD + 8 S070 / 81 DPS368 + 8 ABP2"],
            ["node boards in the box", "20", "1"],
            ["flow control", "every lane", "every lane"],
            ["chip + transmural pressure", "every chip", "per zone (2 x 20 chips)"],
            ["humid gas in tubes", "80 outlet tubes carry it", "none (purged reference lines)"],
            ["heat inside the incubator", "~0 (box outside)", f"{h['total_W']:.2f} W on the lid"],
            ["lid height above plate", f"{P['t_fg_comp'] + P['t_f0'] + P['t_f1'] + P['t_f2'] + P['t_cg'] + P['t_mem'] + P['t_c']:.0f} mm + tubing",
             f"{z['pcbv_top']:.0f} mm"],
            ["valve switching", "continuous PWM (all 160)", "~1 pulse/s; ~100 days to Lee 10 M-cycle min."],
            ["machining", "laser + optional CNC (Mode R)", "laser + CNC for 80 Lee bosses"],
            ["rough cost, full plate", "~GBP 18.8k (SMC) / 5.7k (budget)", "~GBP 7-9k if a Lee valve is ~GBP 50"]]
    table(sp, ox + 440, oy + 543, [66, 70, 98], 7.0, rows, h=2.1)

    # 7 numbering ---------------------------------------------------------------
    title("7  NUMBERING AND WIRING", 440, 452)
    mtext(sp, "Chip n = 1..40 row-major from A1 (as V2). Valve / sensor index v = 2(n-1) + 0 (TI) or + 1 (BI).\\P"
              "TI valve over the TI compartment (cx-3.375, cy+3.375); BI valve over the BO compartment (cx+3.375, cy-3.375) "
              "- checkerboard, 9.55 mm between valves (Lee minimum 7.62).\\P"
              "TI sensor at (cx, cy+3.375), BI sensor at (cx, cy-3.375); bleeds at (cx+3.375, cy+3.375) and (cx-3.375, cy-3.375).\\P"
              "Driver U(v div 8 + 1), output v mod 8 (10x TPIC6B595). Sensor chip-select = v (11x 74HC595 on the PCB-S tab).\\P"
              "Every coordinate: OrganoPlate3L40_PressureLid_V3_node_map.csv.",
          ox + 440, oy + 446, 2.3, 385, "01-TEXT")

    # 8 open checks -------------------------------------------------------------
    title("8  ASSUMPTIONS AND CHECKS BEFORE CUTTING", 440, 398)
    mtext(sp, "1. Lee boss: diameters / depths drawn from LCFX0300250B as read from the public drawing; Port B position and the "
              "valve nose length (6.9 mm) are assumed. Get the current Lee drawing and the valve envelope before CNC.\\P"
              "2. Valve price and lead time: ask Lee Products Ltd (UK). The 10 M-cycle figure is Lee's minimum for the 2-port valve; "
              "at ~1 pulse/s that is ~100 days of continuous running per valve. Valves are plug-in and replaceable.\\P"
              "3. Contact-pin spacing (3.5 mm) and pin length are assumed: confirm before ordering PCB-V.\\P"
              "4. DPS368 range 300-1200 hPa absolute: node set points up to ~180 mbar gauge at sea level. Sensors are zeroed "
              "against the reference sensor whenever the base galleries are vented (all nodes at ambient).\\P"
              "5. Heat and medium-temperature figures are first-order (natural convection 8 W/m2K): measure on the 2-chip prototype.\\P"
              "6. Outlet chambers make chip and transmural pressure common to a zone of 20 chips. Per-chip outlet levels still differ "
              "by hydrostatics (0.1 mbar per mm) - track levels or return frequently in Mode R.\\P"
              "7. Mode R: raise both chambers of a zone together (transmural stays ~0) and vent the base galleries; bottom lanes "
              "see a brief reverse flow during each pulse.\\P"
              "8. PCB-S vias inside pocket areas must be filled and capped; the gaskets seal on solder mask. Conformal-coat both boards "
              "(37 C, high humidity).\\P"
              "9. Inherited from V2: well pitch 4.50, plate height 14.4, pin depth - measure the plate first.",
          ox + 440, oy + 392, 2.2, 385, "01-TEXT")

    # 9 operating sequence ------------------------------------------------------
    title("9  OPERATING SEQUENCE", 440, 318)
    mtext(sp, "1. Leak test, dry: all lid valves closed, raise TI-S / BI-S to 150 mbar, fill each node with a few pulses and "
              "watch its pressure decay (< 0.1 mbar/min). A leaking pocket shows up as two nodes moving together.\\P"
              "2. Zero: N3/N4 base galleries and N5-N8 chambers to 0 mbar; after ~3 min every node is at ambient - store each "
              "sensor's offset against the reference sensor on the PCB-S tab.\\P"
              "3. Fill the compartments (V2 volumes), close the lid. Set N5-N8 (chip pressure, transmural pressure per zone), "
              "then N3/N4 to set point - 10 / - 2 mbar and N1/N2 to set point + 20 / + 4 mbar.\\P"
              "4. Run: the lid controller holds each inlet node with short valve pulses; the outer loop moves set points as the "
              "compartment levels change (integrated flow / area) and corrects each capillary from its bench calibration.\\P"
              "5. Medium change or stop: N1/N2 to 0, N3/N4 to 0 - nodes vent through their bleeds in ~2-3 min; then open the lid.\\P"
              "6. Mode R (with the V2 check valves fitted): every few minutes raise both chambers of a zone together above the inlet "
              "set points and drop N3/N4 to 0 for ~1 min; effluent returns TO->TI and BO->BI through the check valves.",
          ox + 440, oy + 312, 2.2, 385, "01-TEXT")
