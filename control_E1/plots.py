"""
plots_control_E.py -- figures of the Control E practice pages (both versions): the student's generator
torque law and torque controller against the reference, for the visible cases.  Each figure
carries the id of its entry in page_control_E.md (law, controller); the page prints the spec's title,
"look for" and follow-up questions under it, and the build checks that the ids match.

  1. law         generator torque magnitude T = -Q_gen against rotor speed for each
                 generator_torque case: the reference law at pitch 0 on a fine grid
                 (curves.json), the reference at the case's points (crosses, colored by
                 region) and the student's (red dots)
  2. controller  for each torque_controller case, against time: measured and filtered
                 speed (top) and torque (bottom), reference (black) and student (red dashed)
Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml

RPM = 30 / np.pi                                    # rad/s -> rpm
REGION_COLOR = {1.0: "0.6", 1.5: "C0", 2.0: "C2", 2.5: "C1", 3.0: "C4"}


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def plots(cases, res, curves):
    """List of (figure id from page_control_E.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref = c["inputs"], c["outputs"]
        if c["function"] == "generator_torque":
            W = np.asarray(inp["Omega_f_rad_s"], float) * RPM
            fig, ax = plt.subplots(figsize=(8, 4))
            if curves:
                ax.plot(np.asarray(curves["Omega_rad_s"]) * RPM,
                        -np.asarray(curves["Q_gen_Nm"]) / 1e6, "-", color="0.75", lw=2,
                        label="law at pitch 0 (%s)" % curves.get("turbine_name", ""))
            for reg, col in REGION_COLOR.items():
                sel = np.asarray(ref["region"]) == reg
                if sel.any():
                    ax.plot(W[sel], -np.asarray(ref["Q_gen_Nm"])[sel] / 1e6, "x", color=col,
                            ms=8, label=(leg("reference") + ", region %g") % reg)
            if mine:
                ax.plot(W, -np.asarray(mine["Q_gen_Nm"], float) / 1e6, "o", color="C3",
                        mfc="none", ms=6, label=leg("yours"))
            ax.set(xlabel=axl("filtered_speed"), ylabel=axl("gen_torque_neg"),
                   title="Torque law: %s" % c["name"].split(": ", 1)[-1])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8, loc="upper left")
            out.append(("law", c["name"], fig))
        elif c["function"] == "torque_controller":
            n = len(inp["Omega_meas_rad_s"])
            t = np.arange(n) * inp["dt_s"]
            fig, ax = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True)
            ax[0].plot(t, np.asarray(inp["Omega_meas_rad_s"]) * RPM, color="0.7", lw=1,
                       label=leg("measured"))
            ax[0].plot(t, np.asarray(ref["Omega_f_rad_s"]) * RPM, "k-", lw=1.3,
                       label=("filtered, " + leg("reference")))
            ax[1].plot(t, -np.asarray(ref["Q_gen_Nm"]) / 1e6, "k-", lw=1.3, label=leg("reference"))
            if mine:
                ax[0].plot(t, np.asarray(mine["Omega_f_rad_s"], float) * RPM, "--",
                           color="C3", lw=1.2, label=("filtered, " + leg("yours")))
                ax[1].plot(t, -np.asarray(mine["Q_gen_Nm"], float) / 1e6, "--", color="C3",
                           lw=1.2, label=leg("yours"))
            ax[0].set(ylabel=axl("rotor_speed"),
                      title="Torque controller: %s" % c["name"].split(": ", 1)[-1])
            ax[1].set(xlabel=axl("time"), ylabel=axl("gen_torque_neg"))
            for a in ax:
                a.grid(alpha=0.3)
                a.legend(fontsize=8, loc="best")
            out.append(("controller", c["name"], fig))
    return out
