"""V3 design numbers used in the tables: restrictors, volumes, heat, gas, comparison with V2.

All estimates are first-order and say so; the node control numbers come from node_sim.py.
"""
import json
import math
import os
from v2geom import P
from v3geom import P3, CH3, z3
import v3shapes as S
from shapely.ops import unary_union

MU_G = 1.89e-5
P_ATM = 101325.0


def r_tube(d, L, mu=MU_G):
    return 128 * mu * L / (math.pi * d ** 4)


def compute(node_sim_json=None):
    out = {}
    # restrictors (air at 37 C)
    rf = r_tube(P3["fill"]["id_um"] * 1e-6, P3["fill"]["L"] * 1e-3)
    rb = r_tube(P3["bleed"]["id_um"] * 1e-6, P3["bleed"]["L"] * 1e-3)
    v_node = (809 + 15 + 30 * 8) * 1e-9            # pocket + passages + half-full compartment headspace
    c_node = v_node / (P_ATM + 5000)
    out["restrictors"] = [
        ("R_f fill (80)", f"PEEK 1/32in x {P3['fill']['id_um']:.0f} um x {P3['fill']['L']:.1f} mm", rf,
         f"dose 0.5-1 mbar per 4-10 ms pulse; tau {rf * c_node * 1e3:.0f} ms"),
        ("R_b bleed (80)", f"PEEKsil 1/32in x {P3['bleed']['id_um']:.0f} um x {P3['bleed']['L']:.1f} mm", rb,
         f"node -> base gallery; tau {rb * c_node:.0f} s"),
        ("purge TO/BO (4)", "PEEK 1/32in x 0.25 mm x 18 mm", r_tube(0.25e-3, 18e-3), "5 mL/min at 3 mbar"),
        ("purge TI-B (1)", "PEEK 1/32in x 64 um x 2.5 mm", r_tube(63.5e-6, 2.5e-3), "5 mL/min at 100 mbar"),
        ("purge BI-B (1)", "PEEK 1/32in x 125 um x 3.0 mm", r_tube(125e-6, 3.0e-3), "5 mL/min at 8 mbar"),
    ]
    # chamber volumes
    segs = S.layer_m1a()
    vol = {}
    for net in ("TO-L", "TO-R", "BO-L", "BO-R"):
        u = unary_union([g for n, g, k, *_ in segs if n == net])
        vol[net] = u.area * P3["t_m1a"] / 1000.0          # mL
    out["chamber_slot_mL"] = vol
    # heat: node simulation (valve coils) + electronics, thermal network
    ns = None
    if node_sim_json and os.path.exists(node_sim_json):
        ns = json.load(open(node_sim_json))
    coils = ns["lid_totals"]["valve_coils_W"] if ns else 0.25
    elec = 0.12
    q = coils + elec
    h = 8.0                                 # W/m2K natural convection + radiation at 37 C
    a_air = 2 * 0.136 * 0.096 + 80 * math.pi * P3["valve_d"] * P3["valve_h"] * 1e-6 + 0.0
    r_air = 1 / (h * a_air)
    A = 0.136 * 0.096
    k_acr, k_air = 0.19, 0.027
    t_m2 = sum(t for _, t in P3["m2_layers"]) * 1e-3
    frac_pocket = 80 * (P3["pocket_w"] * P3["pocket_h"]) / (136 * 96)
    k_b1 = (1 - frac_pocket) * k_acr + frac_pocket * k_air
    r_down = (t_m2 / (k_acr * A) + 2.6e-3 / (0.3 * A) + 12e-3 / (k_b1 * A) + 5e-3 / (k_acr * A))
    frac_down = r_air / (r_air + r_down)
    r_lid = 2.2                              # whole lid + plate assembly to air (K/W), V2-class estimate
    out["heat"] = dict(valve_coils_W=coils, electronics_W=elec, total_W=q, R_air_K_W=r_air, R_down_K_W=r_down,
                       fraction_into_plate=frac_down, deck_rise_K=q * (r_air * r_down / (r_air + r_down)),
                       medium_rise_K=q * frac_down * r_lid,
                       v2_on_lid_if_160_pwm_W=160 * 0.31 * 0.5)
    # gas use (estimate): box nodes bleed through their own restrictors; lid purges and node bleeds
    r_box = r_tube(125e-6, 10e-3)

    def box_node(p_set, p_rail):
        """mean gas use (mL/min) of a V2-type PWM node: P (P_rail - P) / (P_rail R), pressures in mbar."""
        return (p_set * 100) * ((p_rail - p_set) * 100) / (p_rail * 100) / r_box * 6e7

    box = [box_node(115, 300), box_node(11, 300), box_node(85, 300), box_node(5, 300)] + [box_node(3, 150)] * 4
    purges = 6 * 5.0
    bleeds = 40 * (1000 / rb) * 6e7 + 40 * (200 / rb) * 6e7
    out["gas"] = dict(box_nodes_mL_min=sum(box), purges_mL_min=purges, node_bleeds_mL_min=bleeds,
                      total_mL_min=sum(box) + purges + bleeds,
                      v2_estimate_mL_min=80 * box_node(100, 120) + 80 * box_node(3, 3.6))
    out["cylinder_days_10L_200bar"] = 2000e3 / out["gas"]["total_mL_min"] / 1440
    out["v2_cylinder_days"] = 2000e3 / out["gas"]["v2_estimate_mL_min"] / 1440
    out["z"] = z3()
    out["node_sim"] = ns
    return out


if __name__ == "__main__":
    import pprint
    b = compute("/home/claude/v3/out/node_sim.json")
    b.pop("z")
    b.pop("node_sim")
    pprint.pprint(b)
