"""Hydraulic sizing used on sheet 4 (all SI internally)."""
import math

MU = 0.75e-3      # Pa s, culture medium at 37 C (assumed)
RHO, G = 1007.0, 9.81
W, H, L = 400e-6, 220e-6, 9e-3   # ASSUMED perfusion channel (verify)
UL_MIN = 1e-9 / 60


def r_rect(w, h, l, mu=MU):
    a, b = max(w, h), min(w, h)
    return 12 * mu * l / (a * b ** 3 * (1 - 0.630 * b / a))


def r_tube(d, l, mu=MU):
    return 128 * mu * l / (math.pi * d ** 4)


def shear(q):
    return 6 * MU * q / (W * H ** 2)      # Pa


def chip_numbers():
    rch = r_rect(W, H, L)
    q1 = 0.1 * W * H ** 2 / (6 * MU)       # 1 dyn/cm2 = 0.1 Pa
    area = 5.55 ** 2 - (4 - math.pi) * 1.0 ** 2
    return dict(w_um=W * 1e6, h_um=H * 1e6, L_mm=L * 1e3, mu_mPas=MU * 1e3, Rchip=rch,
                Q_1dyn=q1 / UL_MIN, dP_1dyn=q1 * rch, res_uL=area * 16, res_head_mbar=RHO * G * 0.016 / 100)


def capillary_table(l_pin):
    rch = r_rect(W, H, L)
    ps = [5, 10, 30, 100, 300]
    rows = [["Capillary ID", "R_cap Pa s/m3"] + [f"{p} mbar" for p in ps]]
    for d in (50, 65, 100):
        r = r_tube(d * 1e-6, l_pin)
        row = [f"{d} um", f"{r:.2e}"]
        for p in ps:
            q = p * 100 / (r + rch)
            row.append(f"{q / UL_MIN:.1f} / {shear(q) * 10:.2f}")
        rows.append(row)
    return rows, [22, 26] + [22] * len(ps)


if __name__ == "__main__":
    print(chip_numbers())
    for r in capillary_table(12.75e-3)[0]:
        print(r)


def worked_example(z_floor=4.75, z_chip=-11.61, d_cap=65e-6, l_pin=12.75e-3,
                   q_top_ulmin=None, q_bot_ulmin=2.0, p_chip_mbar=5.0, dp_tm_mbar=0.5,
                   h_in_mm=11.0, h_out_mm=2.0):
    """Node pressures for one chip. Returns dict (mbar)."""
    rch = r_rect(W, H, L)
    rcap = r_tube(d_cap, l_pin)
    rpin = r_tube(0.25e-3, l_pin)
    rtot = rcap + rch + rpin
    if q_top_ulmin is None:
        q_top_ulmin = chip_numbers()["Q_1dyn"]
    rg = RHO * G / 100.0 / 1000.0           # mbar per mm
    head_out = (z_floor + h_out_mm - z_chip) * rg
    p_to = p_chip_mbar - head_out
    p_bo = p_to - dp_tm_mbar
    d_level = (h_in_mm - h_out_mm) * rg
    p_ti = p_to + q_top_ulmin * UL_MIN * rtot / 100 - d_level
    p_bi = p_bo + q_bot_ulmin * UL_MIN * rtot / 100 - d_level
    vol = chip_numbers()["res_uL"] * 0.9
    return dict(q_top=q_top_ulmin, q_bot=q_bot_ulmin, p_chip=p_chip_mbar, dp_tm=dp_tm_mbar,
                head_out=head_out, d_level=d_level, P_TO=p_to, P_BO=p_bo, P_TI=p_ti, P_BI=p_bi,
                t_top_min=vol / q_top_ulmin, t_bot_h=vol / q_bot_ulmin / 60,
                tau_top=shear(q_top_ulmin * UL_MIN) * 10)
