"""
plots_aero_tables.py -- figures of the performance-tables practice pages (all versions): the student's
steady BEM against the reference, for the visible cases.  Each figure carries the id of its
entry in page_aero_tables.md (sections, loads, sweep, tables, sensitivity); the page prints the spec's
title, "look for" and follow-up questions under it, and the build checks that the ids match.

  1. sections     axial and tangential induction a, a' and the angle of attack along the
                  span at one operating point: reference (black) and the student's (red);
                  Betz's a = 1/3 dotted for comparison
  2. loads        the normal and tangential force per unit span, Fn and Ft (N/m), along the
                  span: reference and the student's
  3. sweep        power and thrust at the case's wind speeds (the design tip-speed ratio):
                  reference (crosses) and the student's (red circles)
  4. tables       Cp against tip-speed ratio, one line per pitch of the grid: reference
                  (gray lines and black crosses) and the student's (red circles); the
                  reference curve at pitch 0 on a fine grid (curves.json) for context
  5. sensitivity  the frozen-wake dP/dbeta at the case's operating points against pitch,
                  and the straight-line fit dP/dbeta = dP0 (1 + beta/theta_K): reference
                  and the student's
Inputs: the visible cases, the grading results, curves.json (r_m of the sections, the Cp
curve at pitch 0).
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _short(name):
    return name.split(": ", 1)[-1]


def plots(cases, res, curves):
    """List of (figure id from page_aero_tables.md, case name, matplotlib figure)."""
    out = []
    R = curves.get("R_m", 1.0)
    rR = np.asarray(curves.get("design", {}).get("r_m", []), float) / R
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref = c["inputs"], c["outputs"]
        if c["function"] == "bem_sections" and len(rR) == len(ref["a"]):
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
            ax[0].axhline(1 / 3, color="0.6", ls=":", lw=1, label="Betz, $a = 1/3$")
            ax[0].plot(rR, ref["a"], "k-", lw=1.4, label=("$a$, " + leg("reference")))
            ax[0].plot(rR, ref["ap"], "k--", lw=1.2, label=("$a'$, " + leg("reference")))
            ax[1].plot(rR, ref["alpha_deg"], "k-", lw=1.4, label=leg("reference"))
            if mine:
                ax[0].plot(rR, np.asarray(mine["a"], float), "o", color="C3", mfc="none",
                           ms=5, label=("$a$, " + leg("yours")))
                ax[0].plot(rR, np.asarray(mine["ap"], float), "s", color="C3", mfc="none",
                           ms=4, label=("$a'$, " + leg("yours")))
                ax[1].plot(rR, np.asarray(mine["alpha_deg"], float), "o", color="C3",
                           mfc="none", ms=5, label=leg("yours"))
            ax[0].set(xlabel=axl("r_over_R"), ylabel=axl("induction"), ylim=(-0.05, 0.8),
                      title="Induction along the blade")
            ax[1].set(xlabel=axl("r_over_R"), ylabel=axl("aoa"),
                      title="Angle of attack along the blade")
            for a in ax:
                a.grid(alpha=0.3)
                a.legend(fontsize=8)
            fig.suptitle("%s: $U$ = %g m/s, $\\Omega$ = %.4g rad/s, pitch $\\beta$ = %g deg"
                         % (_short(c["name"]), inp["U_m_s"], inp["Omega_rad_s"],
                            inp["pitch_deg"]), fontsize=10)
            out.append(("sections", c["name"], fig))
            fig, ax = plt.subplots(figsize=(8, 3.8))
            ax.plot(rR, ref["Fn_N_m"], "k-", lw=1.4, label=("$F_n$, " + leg("reference")))
            ax.plot(rR, ref["Ft_N_m"], "k--", lw=1.2, label=("$F_t$, " + leg("reference")))
            if mine:
                ax.plot(rR, np.asarray(mine["Fn_N_m"], float), "o", color="C3", mfc="none",
                        ms=5, label=("$F_n$, " + leg("yours")))
                ax.plot(rR, np.asarray(mine["Ft_N_m"], float), "s", color="C3", mfc="none",
                        ms=4, label=("$F_t$, " + leg("yours")))
            ax.set(xlabel=axl("r_over_R"), ylabel=axl("force_span"),
                   title="Section loads: normal (thrust) and tangential (torque) per blade")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("loads", c["name"], fig))
        elif c["function"] == "rotor_coefficients":
            U = np.asarray(inp["U_m_s"], float)
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
            for a, key, sc, lab in ((ax[0], "P_W", 1e-3, axl("aero_power", unit="kW")),
                                    (ax[1], "T_N", 1e-3, axl("thrust", unit="kN"))):
                a.plot(U, sc * np.asarray(ref[key]), "kx-", ms=8, lw=0.8, label=leg("reference"))
                if mine:
                    a.plot(U, sc * np.asarray(mine[key], float), "o", color="C3", mfc="none",
                           ms=6, label=leg("yours"))
                a.set(xlabel=axl("wind_speed"), ylabel=lab)
                a.grid(alpha=0.3)
            ax[0].legend(fontsize=8)
            fig.suptitle("Rotor sweep at the design tip-speed ratio: %s" % _short(c["name"]),
                         fontsize=10)
            out.append(("sweep", c["name"], fig))
        elif c["function"] == "performance_tables":
            lam = np.asarray(inp["lambda_"], float)
            Cp = np.asarray(ref["Cp"], float)
            fig, ax = plt.subplots(figsize=(8, 4.2))
            if curves.get("lambda"):
                ax.plot(curves["lambda"], curves["Cp"], "-", color="0.8", lw=3,
                        label=(leg("reference") + ", pitch 0, fine grid"))
            for j, b in enumerate(inp["pitch_deg"]):
                ax.plot(lam, Cp[:, j], "x-", color="0.35", lw=0.8, ms=7)
                ax.annotate("%g deg" % b, (lam[-1], Cp[-1, j]), fontsize=7,
                            xytext=(4, 0), textcoords="offset points", va="center")
            if mine:
                m = np.asarray(mine["Cp"], float)
                if m.shape == Cp.shape:
                    for j in range(Cp.shape[1]):
                        ax.plot(lam, m[:, j], "o", color="C3", mfc="none", ms=6,
                                label=leg("yours") if j == 0 else None)
            ax.plot([], [], "x-", color="0.35", label=(leg("reference") + ", the grid's pitches"))
            ax.axhline(16 / 27, color="0.6", ls=":", lw=1, label=leg("betz"))
            lo = min(0.0, np.nanmin(Cp))
            ax.set(xlabel=axl("tsr"), ylabel=axl("cp"),
                   ylim=(max(lo, -0.6), 0.65), title="$C_P$ table: %s" % _short(c["name"]))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8, loc="lower left")
            out.append(("tables", c["name"], fig))
        elif c["function"] == "pitch_sensitivity":
            b = np.asarray(inp["pitch_deg"], float)
            fig, ax = plt.subplots(figsize=(8, 4.0))
            bb = np.linspace(0.0, b.max() * 1.1, 50)
            d0, tk = ref["dPdbeta0_W_rad"], ref["theta_K_deg"]
            ax.plot(bb, 1e-6 * d0 * (1 + bb / tk), "-", color="0.6", lw=1.2,
                    label="reference fit, $\\theta_K$ = %.2f deg" % tk)
            ax.plot(b, 1e-6 * np.asarray(ref["dPdbeta_W_rad"]), "kx", ms=8,
                    label=(leg("reference") + ", frozen wake"))
            if mine:
                ax.plot(b, 1e-6 * np.asarray(mine["dPdbeta_W_rad"], float), "o", color="C3",
                        mfc="none", ms=6, label="yours ($\\theta_K$ = %.2f deg)"
                        % float(mine["theta_K_deg"]))
            ax.axhline(0, color="0.5", lw=0.8)
            ax.set(xlabel=axl("pitch"), ylabel=axl("dp_dbeta"),
                   title="Pitch sensitivity along the rated-power line")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("sensitivity", c["name"], fig))
    return out
