"""
operating_point.py -- a reference solution of control C (the ideal steady operating point),
written as a student would, from the rules in the starter's docstring only (no tdyn).  Used
by the tests and the Docker check to show that the rules give full marks.
"""

import numpy as np

from windpower.given import cp   # the course's table helper (windpower/given.py: given, do not change)


def operating_points(U_m_s, turbine):
    t = turbine
    tab = t["cp_table"]
    pitches = [b for b in tab["pitch_deg"] if t["pitch_min_deg"] <= b <= t["pitch_max_deg"]]
    # rule 2: best table point
    best, lam_star = -np.inf, None
    for i, lam in enumerate(tab["lambda"]):
        for j, b in enumerate(tab["pitch_deg"]):
            if t["pitch_min_deg"] <= b <= t["pitch_max_deg"] and tab["Cp"][i][j] > best:
                best, lam_star = tab["Cp"][i][j], lam
    out = {k: [] for k in ("pitch_deg", "Omega_rad_s", "P_elec_W", "brake_on", "region", "Cp")}
    R, eta, Pr = t["R_m"], t["generator_efficiency"], t["rated_power_W"]
    for U in U_m_s:
        if U < t["cut_in_m_s"] or U > t["cut_out_m_s"]:                # rule 1: parked
            vals = (t["feather_deg"], 0.0, 0.0, 1, 0, 0.0)
        else:
            q = 0.5 * t["rho_kg_m3"] * np.pi * R**2 * U**3
            W = min(max(lam_star * U / R, t["rotor_speed_min_rad_s"]),
                    t["rotor_speed_rated_rad_s"])
            lam = W * R / U
            cps = [cp(tab, lam, b) for b in pitches]
            k = int(np.argmax(cps))
            if eta * q * cps[k] <= Pr:                                   # rule 3
                vals = (pitches[k], W, eta * q * cps[k], 0, 2, cps[k])
            else:                                                        # rule 4
                W = t["rotor_speed_rated_rad_s"]
                lam = W * R / U
                cps = [cp(tab, lam, b) for b in pitches]
                k = int(np.argmax(cps))
                target = Pr / (eta * q)
                b, c = pitches[k], cps[k]
                if c >= target:
                    for m in range(k, len(pitches) - 1):
                        if cps[m] >= target >= cps[m + 1]:
                            b = pitches[m] + (cps[m] - target) / (cps[m] - cps[m + 1]) * (
                                pitches[m + 1] - pitches[m])
                            c = target
                            break
                vals = (b, W, eta * q * c, 0, 3, c)
        for key, v in zip(out, vals):
            out[key].append(v)
    return out
