"""
plots_control_D.py -- figures of the Control D practice pages (both versions): the student's rotor
dynamics against the reference, for the visible cases.  Each figure carries the id of its
entry in page_control_D.md (speed_history, torques); the page prints the spec's title, "look for" and
follow-up questions under it, and the build checks that the ids match.

  1. speed_history  rotor speed (rpm) against time for each simulate case: the reference
                    (black), the student's (red, dashed), and for the table cases the speed
                    of the best tip-speed ratio, lambda* U(t) / R (gray dotted), which the
                    rotor follows with a lag of a few seconds (its time constant
                    tau = J Omega / (3 Q) at lambda*, turbine_dynamics step 10b); for the
                    constant-torque cases the closed-form solution is the reference itself
  2. torques        aerodynamic and generator torque against rotor speed for each
                    rotor_acceleration case: reference (crosses) and the student's (dots);
                    where Q_aero = -Q_gen the acceleration is zero
Inputs: the visible cases, the grading results, curves.json (lambda* and the turbine's name).
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml

RPM = 30 / np.pi                                    # rad/s -> rpm


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def plots(cases, res, curves):
    """List of (figure id from page_control_D.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp = c["inputs"]
        if c["function"] == "simulate":
            n = len(c["outputs"]["Omega_rad_s"])
            t = np.arange(n) * inp["dt_s"]
            fig, ax = plt.subplots(figsize=(8, 3.8))
            ax.plot(t, np.asarray(c["outputs"]["Omega_rad_s"]) * RPM, "k-", lw=1.5,
                    label=(leg("reference") + " (RK4)"))
            if inp["turbine"]["aero"]["kind"] == "table" and curves:
                U = np.interp(t, inp["wind"]["t_s"], inp["wind"]["U_m_s"])
                ax.plot(t, curves["lambda_star"] * U / inp["turbine"]["R_m"] * RPM, ":",
                        color="0.5", lw=1.2, label="speed at $\\lambda^*$ (%g) for the wind"
                        % curves["lambda_star"])
            if mine:
                ax.plot(t[:len(mine["Omega_rad_s"])],
                        np.asarray(mine["Omega_rad_s"], float) * RPM, "--", color="C3",
                        lw=1.3, label=leg("yours"))
            ax.set(xlabel=axl("time"), ylabel=axl("rotor_speed"),
                   title="Rotor speed: %s" % c["name"].split(": ", 1)[-1])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8, loc="lower right")
            out.append(("speed_history", c["name"], fig))
        elif c["function"] == "rotor_acceleration":
            W = np.asarray(inp["Omega_rad_s"], float) * RPM
            ref = c["outputs"]
            fig, ax = plt.subplots(figsize=(8, 3.8))
            ax.plot(W, np.asarray(ref["Q_aero_Nm"]) / 1e6, "kx", ms=8, label=("$Q_\\mathrm{aero}$, " + leg("reference")))
            ax.plot(W, np.asarray(ref["Q_gen_Nm"]) / 1e6, "k+", ms=9, label=("$Q_\\mathrm{gen}$, " + leg("reference")))
            if mine:
                ax.plot(W, np.asarray(mine["Q_aero_Nm"], float) / 1e6, "o", color="C3", ms=5,
                        mfc="none", label=("$Q_\\mathrm{aero}$, " + leg("yours")))
                ax.plot(W, np.asarray(mine["Q_gen_Nm"], float) / 1e6, "s", color="C3", ms=5,
                        mfc="none", label=("$Q_\\mathrm{gen}$, " + leg("yours")))
            ax.axhline(0, color="0.5", lw=0.8)
            ax.set(xlabel=axl("rotor_speed"), ylabel=axl("rotor_torque"),
                   title="Torques: %s" % c["name"].split(": ", 1)[-1])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8, loc="best")
            out.append(("torques", c["name"], fig))
    return out
