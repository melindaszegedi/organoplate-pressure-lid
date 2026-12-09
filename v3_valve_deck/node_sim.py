"""V3 valve-deck lid: time-domain model of one inlet pressure node (pulse-on-demand control).

Node = inlet compartment headspace + 0.81 mL buffer pocket in B1 + passages.
    supply gallery --[R_f fill restrictor]--+--[2/2 NC valve]--+ node --[R_b bleed]-- base gallery
                                                                |
                                                        compartment liquid --> capillary pin --> chip
The controller reads the node sensor at f_s and fires one short valve pulse whenever the pressure falls
below the setpoint minus a dead band. Isothermal gas, laminar restrictors (Poiseuille).

Run:  python node_sim.py            -> prints a summary and writes node_sim.json
"""
import json
import math
import sys

import numpy as np

MU_G = 1.89e-5        # Pa s, air / 5 % CO2 at 37 C
MU_L = 0.75e-3        # Pa s, medium at 37 C
RHO, G = 1007.0, 9.81
P_ATM = 101325.0
UL_MIN = 1e-9 / 60


def r_tube(d, L, mu):
    return 128 * mu * L / (math.pi * d ** 4)


# ---------------------------------------------------------------- design values (V3)
D = dict(
    pocket_uL=809.0,          # B1 pocket 12.3 x 5.55 R1, 12 mm high
    passage_uL=15.0,          # M1 hole + gasket holes + PCB hole
    comp_area_mm2=30.0,       # F2 compartment 5.55 x 5.55 R1
    comp_h_mm=16.0,
    vb_uL=20.0,               # valve outlet dead volume (Lee 2-port plug-in, estimate)
    fill_d_um=125.0, fill_L_mm=5.0,      # PEEK 1/32" x 125 um, 5.0 mm (M2-L4..L6)
    bleed_d_um=25.0, bleed_L_mm=2.0,     # PEEKsil 1/32" x 25 um, 2.0 mm (M2-L6)
    cap_d_um=65.0, cap_L_mm=12.75,       # inlet pin (V2)
    pin_d_um=250.0,                      # outlet pin (V2)
    t_min_ms=4.0, t_max_ms=30.0,         # valve pulse limits
    t_dead_ms=2.0,                       # opening delay (spike drive, estimate)
    f_s_hz=50.0,                         # sensor rate
    noise_pa=0.5,                        # DPS368 high-precision mode, 1 sigma
    lockout_ms=60.0,
    p_spike_w=0.86, p_hold_w=0.31,       # LHDB1242115H: 12 V spike / 7.2 V hold, 167 ohm coil
    life_cycles=10e6,                    # Lee 2-port LHD, minimum
)

CASES = {
    # name: (flow uL/min, supply above SP mbar, base below SP mbar, dead band mbar, fill start mm, minutes)
    "top (TI, 26 uL/min = 1 dyn/cm2)": (26.0, 20.0, 10.0, 0.40, 11.0, 14.0),
    "bottom (BI, 2 uL/min)": (2.0, 4.0, 2.0, 0.08, 11.0, 30.0),
}


def simulate(q_ul, dp_sup, dp_base, band, h0, minutes, d=D, seed=1):
    rng = np.random.default_rng(seed)
    R_f = r_tube(d["fill_d_um"] * 1e-6, d["fill_L_mm"] * 1e-3, MU_G)
    R_b = r_tube(d["bleed_d_um"] * 1e-6, d["bleed_L_mm"] * 1e-3, MU_G)
    R_cap = r_tube(d["cap_d_um"] * 1e-6, d["cap_L_mm"] * 1e-3, MU_L)
    R_pin = r_tube(d["pin_d_um"] * 1e-6, d["cap_L_mm"] * 1e-3, MU_L)
    R_chip = 4.2e10
    R_liq = R_cap + R_pin + R_chip
    sp = q_ul * UL_MIN * R_liq           # node set point (Pa, gauge), heads lumped into the set point
    p_sup, p_base = sp + dp_sup * 100, sp - dp_base * 100
    dt = 1e-4
    n = int(minutes * 60 / dt)
    t_s = 1.0 / d["f_s_hz"]
    h = h0                               # liquid height in the compartment (mm)
    p = sp                               # node pressure (gauge, Pa)
    open_until = -1.0
    lock_until = -1.0
    next_sample = 0.0
    pulses, e_j, t_open_tot = 0, 0.0, 0.0
    trace_t, trace_p, trace_q = [], [], []
    vb_pending = 0.0                     # trapped valve volume still to empty into the node (m3 at p_sup)
    for i in range(n):
        t = i * dt
        v_node = (d["pocket_uL"] + d["passage_uL"] + d["comp_area_mm2"] * (d["comp_h_mm"] - h)) * 1e-9
        pabs = p + P_ATM
        # liquid leaving the compartment
        q = max(p, 0.0) / R_liq
        h -= q * dt / (d["comp_area_mm2"] * 1e-6) * 1e3
        dvol = q * dt                    # headspace grows by the liquid volume
        # gas flows (volumetric at node pressure)
        g_in = 0.0
        if t < open_until:
            g_in = (p_sup - p) / R_f
        g_out = (p - p_base) / R_b
        # trapped outlet volume of the valve empties after closing (tau ~ R_f * C_vb, short)
        dump = 0.0
        if vb_pending > 0 and t >= open_until:
            dump = min(vb_pending, vb_pending * dt / 0.02)
            vb_pending -= dump
        dp = pabs / v_node * ((g_in - g_out) * dt - dvol) + dump * (p_sup + P_ATM) / v_node
        p += dp
        if t >= next_sample:
            next_sample += t_s
            meas = p + rng.normal(0, d["noise_pa"])
            if t >= lock_until and meas < sp - band * 100 / 2:
                # dose needed to land at SP + band/2: restrictor flow plus trapped-volume dump
                need = (sp + band * 100 / 2 - meas)
                cvb = d["vb_uL"] * 1e-9 * (p_sup - p) / v_node
                rate = pabs / v_node * (p_sup - p) / R_f        # Pa/s while open
                t_on = max(d["t_min_ms"] * 1e-3, min(d["t_max_ms"] * 1e-3, max(need - cvb, 0) / rate + d["t_dead_ms"] * 1e-3))
                open_until = t + d["t_dead_ms"] * 1e-3 + (t_on - d["t_dead_ms"] * 1e-3)
                # flow only starts after the dead time: model as shorter open window
                open_until = t + (t_on - d["t_dead_ms"] * 1e-3)
                lock_until = t + d["lockout_ms"] * 1e-3
                vb_pending = d["vb_uL"] * 1e-9 * (p_sup - p) / (p_sup + P_ATM)
                pulses += 1
                e_j += d["p_spike_w"] * min(t_on, 0.010) + d["p_hold_w"] * max(0.0, t_on - 0.010)
                t_open_tot += t_on
        if i % 50 == 0:
            trace_t.append(t)
            trace_p.append(p)
            trace_q.append(q / UL_MIN)
        if h < 1.0:
            n = i
            break
    T = n * dt
    P = np.array(trace_p)
    Q = np.array(trace_q)
    k0 = len(P) // 10                     # skip the first 10 %
    rate = pulses / T
    res = dict(
        setpoint_mbar=sp / 100, supply_mbar=p_sup / 100, base_mbar=p_base / 100,
        R_fill=R_f, R_bleed=R_b, tau_bleed_s=R_b * (d["pocket_uL"] + 200) * 1e-9 / (P_ATM + sp),
        sim_minutes=T / 60, pulses_per_s=rate,
        mean_error_mbar=float(P[k0:].mean() - sp) / 100,
        ripple_pp_mbar=float(np.percentile(P[k0:], 99.5) - np.percentile(P[k0:], 0.5)) / 100,
        flow_mean_uL_min=float(Q[k0:].mean()),
        flow_ripple_pp_percent=float((np.percentile(Q[k0:], 99.5) - np.percentile(Q[k0:], 0.5)) / Q[k0:].mean() * 100),
        energy_per_pulse_mJ=e_j / max(pulses, 1) * 1e3, coil_power_mW=e_j / T * 1e3,
        duty_percent=t_open_tot / T * 100,
        valve_life_days_at_min_spec=d["life_cycles"] / rate / 86400 if rate > 0 else float("inf"),
    )
    return res, (np.array(trace_t), P / 100, Q)


def main(out="node_sim.json"):
    allres = {}
    for name, (q, ds, db, band, h0, mins) in CASES.items():
        r, _ = simulate(q, ds, db, band, h0, mins)
        allres[name] = r
        print(f"\n{name}")
        for k, v in r.items():
            print(f"  {k:32s} {v:.4g}" if isinstance(v, float) else f"  {k:32s} {v}")
    top = allres[list(CASES)[0]]["coil_power_mW"]
    bot = allres[list(CASES)[1]]["coil_power_mW"]
    lid_valves_w = 40 * top / 1e3 + 40 * bot / 1e3
    allres["lid_totals"] = dict(valve_coils_W=lid_valves_w, electronics_W=0.12, total_W=lid_valves_w + 0.12)
    print("\nLid heat:", allres["lid_totals"])
    with open(out, "w") as f:
        json.dump(allres, f, indent=1)
    return allres


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "node_sim.json")
