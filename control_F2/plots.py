"""
plots_control_F.py -- figures of the Control F practice pages (both versions): the student's pitch
controller against the reference, for the visible cases.  Each figure carries the id of its
entry in page_control_F.md (gains, start, controller); the page prints the spec's title, "look for"
and follow-up questions under it, and the build checks that the ids match.

  1. gains       the scheduled gains Kp and Ki against pitch: reference (black crosses) and
                 the student's (red circles), the schedule's held range shaded
  2. start       the start-up pitch against tip-speed ratio: the reference schedule on the
                 table's grid (curves.json, gray), the reference at the case's points
                 (crosses) and the student's (red circles)
  3. controller  for each pitch_controller case, against time: the filtered speed relative to
                 the set point (top), the demanded and actual pitch (bottom), reference
                 (black) and student (red dashed)
Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def plots(cases, res, curves):
    """List of (figure id from page_control_F.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref = c["inputs"], c["outputs"]
        if c["function"] == "pitch_gains":
            b = np.asarray(inp["beta_deg"], float)
            lo, hi = inp["params"]["schedule_range_deg"]
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
            for a, key, lab in ((ax[0], "Kp_deg_s", axl("kp")),
                                (ax[1], "Ki_deg", axl("ki"))):
                a.axvspan(lo, hi, color="0.93", lw=0, label="schedule's range")
                a.plot(b, ref[key], "kx", ms=8, label=leg("reference"))
                if mine:
                    a.plot(b, np.asarray(mine[key], float), "o", color="C3", mfc="none",
                           ms=6, label=leg("yours"))
                a.set(xlabel=axl("pitch"), ylabel=lab)
                a.grid(alpha=0.3)
            ax[0].legend(fontsize=8)
            fig.suptitle("Scheduled gains: %s" % c["name"].split(": ", 1)[-1], fontsize=10)
            out.append(("gains", c["name"], fig))
        elif c["function"] == "start_pitch":
            lam = np.asarray(inp["lambda_"], float)
            fig, ax = plt.subplots(figsize=(8, 3.8))
            if curves:
                s = curves["start_schedule"]
                ax.plot(s["lambda"], s["pitch_deg"], "-", color="0.7", lw=2,
                        label=(leg("reference") + " schedule (%s)") % curves.get("turbine_name", ""))
            ax.plot(lam, ref["pitch_deg"], "kx", ms=8, label=(leg("reference") + " at the case's points"))
            if mine:
                ax.plot(lam, np.asarray(mine["pitch_deg"], float), "o", color="C3",
                        mfc="none", ms=6, label=leg("yours"))
            ax.set(xlabel=axl("tsr"), ylabel=axl("start_pitch"),
                   xlim=(0, max(lam.max(), 12)),
                   title="Start-up pitch of largest torque coefficient $C_Q$")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("start", c["name"], fig))
        elif c["function"] == "pitch_controller":
            n = len(inp["Omega_f_rad_s"])
            t = np.arange(n) * inp["dt_s"]
            Om = inp["params"]["Omega_ref_rad_s"]
            fig, ax = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True)
            ax[0].plot(t, 100 * (np.asarray(inp["Omega_f_rad_s"]) / Om - 1), "k-", lw=1.2)
            ax[0].axhline(0, color="0.5", lw=0.8)
            ax[0].set(ylabel=axl("speed_error"),
                      title="Pitch controller: %s" % c["name"].split(": ", 1)[-1])
            ax[1].plot(t, ref["beta_dem_deg"], "-", color="0.6", lw=1.2, label=("demand, " + leg("reference")))
            ax[1].plot(t, ref["beta_deg"], "k-", lw=1.4, label=("pitch $\\beta$, " + leg("reference")))
            if mine:
                ax[1].plot(t, np.asarray(mine["beta_deg"], float), "--", color="C3", lw=1.3,
                           label=("pitch $\\beta$, " + leg("yours")))
            ax[1].set(xlabel=axl("time"), ylabel=axl("pitch"))
            for a in ax:
                a.grid(alpha=0.3)
            ax[1].legend(fontsize=8, loc="best")
            out.append(("controller", c["name"], fig))
    return out
