"""
plots_control_C.py -- figures of the Control C practice pages (both versions): the student's ideal
steady operating points against the reference, for the visible cases.  Each figure carries
the id of its entry in page_control_C.md (power_curve, schedule, cp_map); the page prints the spec's
title, "look for" and follow-up questions under it, and the build checks that the ids match.

  1. power_curve  electrical power vs wind speed: reference on a fine grid (curves.json, the
                  version's turbine) and at the case's wind speeds (the expected outputs),
                  the student's values; regions shaded from the expected outputs
                  (0 parked, 2 below rated, 3 above rated)
  2. schedule     rotor speed (rpm) and pitch (deg) vs wind speed, reference and student
  3. cp_map       contours of Cp(lambda, pitch) (curves.json cp_map) with the operating
                  points lambda = Omega R / U (reference and student) -- below rated at the
                  top of the hill, above rated moving to lower lambda and higher pitch
Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml

REGION_COLOR = {0: "0.85", 2: "#d5f5e3", 3: "#fdebd0"}


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _shade(ax, U, region):
    """Background colored by the expected region between consecutive wind speeds."""
    U = np.asarray(U, float)
    for k in range(len(U) - 1):
        ax.axvspan(U[k], U[k + 1], color=REGION_COLOR.get(int(region[k]), "white"), lw=0,
                   zorder=0)


def plots(cases, res, curves):
    """List of (figure id from page_control_C.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        if c["function"] != "operating_points":
            continue
        mine = _student(res, i)
        U = np.asarray(c["inputs"]["U_m_s"], float)
        ref = c["outputs"]
        tb = c["inputs"]["turbine"]
        same_turbine = bool(curves) and abs(curves.get("rated_power_W", 0)
                                            - tb["rated_power_W"]) < 1.0
        # 1. power curve
        fig, ax = plt.subplots(figsize=(8, 4))
        _shade(ax, U, ref["region"])
        if same_turbine:
            ax.plot(curves["U_m_s"], np.asarray(curves["P_elec_W"]) / 1e6, "k-", lw=1.2,
                    label=(leg("reference") + ", %s") % curves.get("turbine_name", ""))
        ax.plot(U, np.asarray(ref["P_elec_W"]) / 1e6, "kx", ms=7, label="reference at the "
                "case's wind speeds")
        if mine:
            ax.plot(U, np.asarray(mine["P_elec_W"], float) / 1e6, "o", color="C3", ms=5,
                    label=leg("yours"))
        ax.axhline(tb["rated_power_W"] / 1e6, color="0.5", ls=":", lw=0.8)
        ax.set(xlabel=axl("wind_speed"), ylabel=axl("elec_power"),
               title="Power curve (green: below rated, orange: above rated, gray: parked)")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8, loc="upper left")
        out.append(("power_curve", c["name"], fig))
        # 2. schedule
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
        rpm = 30 / np.pi
        for a in ax:
            _shade(a, U, ref["region"])
        if same_turbine:
            ax[0].plot(curves["U_m_s"], np.asarray(curves["Omega_rad_s"]) * rpm, "k-", lw=1.2,
                       label=leg("reference"))
            ax[1].plot(curves["U_m_s"], curves["pitch_deg"], "k-", lw=1.2, label=leg("reference"))
        ax[0].plot(U, np.asarray(ref["Omega_rad_s"]) * rpm, "kx", ms=7)
        ax[1].plot(U, ref["pitch_deg"], "kx", ms=7)
        if mine:
            ax[0].plot(U, np.asarray(mine["Omega_rad_s"], float) * rpm, "o", color="C3", ms=5,
                       label=(leg("yours") + " (converted to rpm)"))
            ax[1].plot(U, np.asarray(mine["pitch_deg"], float), "o", color="C3", ms=5,
                       label=leg("yours"))
        ax[0].set(xlabel=axl("wind_speed"), ylabel=axl("rotor_speed"),
                  title="Rotor speed: minimum, proportional to U, rated")
        ax[1].set(xlabel=axl("wind_speed"), ylabel=axl("pitch"),
                  title="Pitch: best value below rated, feathering above",
                  ylim=(-5, 35))
        for a in ax:
            a.grid(alpha=0.3)
            a.legend(fontsize=8, loc="upper left")
        out.append(("schedule", c["name"], fig))
        # 3. Cp map with the operating path
        fig, ax = plt.subplots(figsize=(8, 4.5))
        if curves and "cp_map" in curves:
            m = curves["cp_map"]
            L, B = np.meshgrid(m["lambda"], m["pitch_deg"], indexing="ij")
            C = np.asarray(m["Cp"], float)
            cs = ax.contour(L, B, C, levels=[0.05, 0.1, 0.2, 0.3, 0.4, 0.45, 0.48],
                            colors="0.55", linewidths=0.8)
            ax.clabel(cs, fontsize=7, fmt="%.2f")
        run = np.asarray(ref["region"]) > 0
        lam_ref = np.asarray(ref["Omega_rad_s"]) * tb["R_m"] / U
        ax.plot(lam_ref[run], np.asarray(ref["pitch_deg"])[run], "kx", ms=7,
                label=(leg("reference") + " operating points"))
        if mine:
            Om = np.asarray(mine["Omega_rad_s"], float)
            ok = run & (U > 0)
            ax.plot(Om[ok] * tb["R_m"] / U[ok], np.asarray(mine["pitch_deg"], float)[ok], "o",
                    color="C3", ms=5, label=leg("yours"))
        ax.set(xlabel=axl("tsr"), ylabel=axl("pitch"),
               xlim=(0, 16), ylim=(-2, 30),
               title="Operating points on the $C_P$ map (gray contours: $C_P$)")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8, loc="upper right")
        out.append(("cp_map", c["name"], fig))
    return out
