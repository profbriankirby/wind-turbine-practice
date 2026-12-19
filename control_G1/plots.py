"""
plots_control_G.py -- figures of the Control G practice pages (both versions): the student's supervisor
against the reference, for the visible cases.  Each figure carries the id of its entry in
page_control_G.md (feather, timeline); the page prints the spec's title, "look for" and follow-up
questions under it, and the build checks that the ids match.

  1. feather   the standstill torque coefficient CQ against pitch (curves.json, gray), with
               the reference feather pitch (black) and the student's (red dashed)
  2. timeline  for each supervisor case, against time: the wind (measured, and the filtered
               wind of the reference and the student's) with the cut-in, cut-out and restart
               speeds (top); the rotor speed with the overspeed trip and the brake speed
               (middle); the mode (reference black, student red dashed), with the brake as a
               gray band (bottom)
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
    """List of (figure id from page_control_G.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref = c["inputs"], c["outputs"]
        if c["function"] == "feather_pitch":
            st = curves.get("standstill") or {}
            fig, ax = plt.subplots(figsize=(8, 3.8))
            if st:
                ax.plot(st["pitch_deg"], st["CQ"], "-", color="0.6", lw=1.8,
                        label="$C_Q$ at standstill ($\\lambda$ = %g)" % st["lambda"])
            ax.axhline(0, color="0.4", lw=0.8)
            ax.axvline(ref["feather_deg"], color="k", lw=1.4,
                       label=(leg("reference") + " feather %.2f deg") % ref["feather_deg"])
            if mine:
                ax.axvline(float(mine["feather_deg"]), color="C3", ls="--", lw=1.4,
                           label=(leg("yours") + " %.2f deg") % float(mine["feather_deg"]))
            ax.set(xlabel=axl("pitch"), ylabel=axl("cq"), xlim=(0, 92),
                   title="Feather pitch: zero aerodynamic torque with the rotor at rest")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("feather", c["name"], fig))
        elif c["function"] == "supervisor":
            p = inp["params"]
            n = len(inp["U_meas_m_s"])
            t = np.arange(n) * inp["dt_s"]
            fig, ax = plt.subplots(3, 1, figsize=(9, 7.2), sharex=True)
            ax[0].plot(t, inp["U_meas_m_s"], "-", color="0.75", lw=1, label=leg("measured_wind"))
            ax[0].plot(t, ref["U_f_m_s"], "k-", lw=1.4, label=("filtered, " + leg("reference")))
            if mine:
                ax[0].plot(t, mine["U_f_m_s"], "--", color="C3", lw=1.2, label=("filtered, " + leg("yours")))
            for v, lab in ((p["U_cut_in_m_s"], "cut-in"), (p["U_cut_out_m_s"], "cut-out"),
                           (p["U_restart_m_s"], "restart")):
                ax[0].axhline(v, color="0.5", ls=":", lw=0.9)
                ax[0].annotate(lab, (t[-1], v), fontsize=7, ha="right", va="bottom")
            ax[0].set(ylabel=axl("wind_speed"), title="Supervisor: %s" % c["name"].split(": ", 1)[-1])
            ax[0].legend(fontsize=7, loc="upper left")
            rpm = 30 / np.pi
            ax[1].plot(t, rpm * np.asarray(inp["Omega_rad_s"]), "k-", lw=1.3)
            ax[1].axhline(rpm * p["overspeed_trip"] * p["Omega_ref_rad_s"], color="0.5", ls=":",
                          lw=0.9)
            ax[1].axhline(rpm * p["brake_speed_fraction"] * p["Omega_ref_rad_s"], color="0.5",
                          ls="--", lw=0.8)
            ax[1].set(ylabel=axl("rotor_speed"))
            ax[2].fill_between(t, -0.4, 3.4, where=np.asarray(ref["brake_on"]) > 0,
                               color="0.88", step="post", label=("brake on (" + leg("reference") + ")"))
            ax[2].step(t, ref["mode"], "k-", where="post", lw=1.5, label=leg("reference"))
            if mine:
                ax[2].step(t, mine["mode"], "--", color="C3", where="post", lw=1.3,
                           label=leg("yours"))
            ax[2].set(xlabel=axl("time"), ylabel=axl("mode"), ylim=(-0.4, 3.4),
                      yticks=[0, 1, 2, 3],
                      yticklabels=["parked", "starting", "running", "stopping"])
            ax[2].legend(fontsize=7, loc="upper right")
            for a in ax:
                a.grid(alpha=0.3)
            out.append(("timeline", c["name"], fig))
    return out
