"""
plots_control_H.py -- figures of the Control H practice page ("your suite": the student's whole
windpower package): the student's controller against the reference controller in each
visible case's wind, and the student's own performance tables fed forward to the operating
schedule.  Each figure carries the id of its entry in page_control_H.md (timeline, feedforward); the
page prints the spec's title, "look for" and follow-up questions under it, and the build
checks that the ids match.

  1. timeline     for each simulation case, against time: the wind (rotor average and
                  nacelle) (top); the rotor speed (rpm) with the trip speed; the pitch; the
                  electrical power (bottom) -- reference (black) and the student's (red
                  dashed, from the run's history when it ran on the page)
  2. feedforward  the power coefficient against tip-speed ratio at two pitches, from the
                  course's table and from the student's tables.py (left); the ideal steady
                  power curve (control C's rules, the reference operating_point) computed
                  from each table (right)
Inputs: the visible cases, the grading results, curves.json (the reference histories, the
course's table on the coarse grid and its power curve; the page adds "student_tables" and
"power_student" after running the student's tables.py).
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d.get("history") if d.get("ok") else None


def plots(cases, res, curves):
    """List of (figure id from page_control_H.md, case name, matplotlib figure)."""
    out = []
    ref_all = curves.get("reference", {})
    Wr = curves.get("Omega_ref_rad_s", 1.0)
    rpm = 30 / np.pi
    for i, c in enumerate(cases):
        if c.get("kind") != "simulation":
            continue
        ref = ref_all.get(c["name"])
        mine = _student(res, i)
        fig, ax = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
        if ref:
            ax[0].plot(ref["t_s"], ref["U"], "-", color="0.65", lw=1, label="rotor average")
            ax[0].plot(ref["t_s"], ref["U_nacelle"], "-", color="0.35", lw=0.8,
                       label="at the nacelle (measured)")
            ax[1].plot(ref["t_s"], rpm * np.asarray(ref["Omega"]), "k-", lw=1.3,
                       label=leg("reference"))
            ax[2].plot(ref["t_s"], ref["pitch"], "k-", lw=1.3, label=leg("reference"))
            ax[3].plot(ref["t_s"], 1e-6 * np.asarray(ref["P_elec"]), "k-", lw=1.3,
                       label=leg("reference"))
        if mine:
            ax[1].plot(mine["t_s"], rpm * np.asarray(mine["Omega"]), "--", color="C3", lw=1.2,
                       label=leg("yours"))
            ax[2].plot(mine["t_s"], mine["pitch"], "--", color="C3", lw=1.2, label=leg("yours"))
            ax[3].plot(mine["t_s"], 1e-6 * np.asarray(mine["P_elec"]), "--", color="C3",
                       lw=1.2, label=leg("yours"))
        ax[1].axhline(rpm * curves.get("trip", 1.2) * Wr, color="0.5", ls=":", lw=0.9)
        ax[0].set(ylabel=axl("wind_speed"), title="Capstone: %s" % c["name"].split(": ", 1)[-1])
        ax[1].set(ylabel=axl("rotor_speed"))
        ax[2].set(ylabel=axl("pitch"))
        ax[3].set(ylabel=axl("power"), xlabel=axl("time"))
        for a in ax:
            a.grid(alpha=0.3)
            a.legend(fontsize=7, loc="upper right")
        out.append(("timeline", c["name"], fig))
    ct = curves.get("course_table")
    if ct:
        st = curves.get("student_tables")
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.9))
        lam = np.asarray(ct["lambda"])
        for j, b in enumerate(ct["pitch_deg"]):
            if b not in (0.0, 10.0):
                continue
            ax[0].plot(lam, np.asarray(ct["Cp"])[:, j], "k-" if b == 0 else "k:", lw=1.4,
                       label="course, pitch %g deg" % b)
            if st:
                ax[0].plot(lam, np.asarray(st["Cp"])[:, j], "o", color="C3", mfc="none",
                           ms=5, label="your tables.py, pitch %g deg" % b)
        ax[0].set(xlabel=axl("tsr"), ylabel=axl("cp"),
                  ylim=(-0.2, 0.6), title="Your performance table")
        pc = curves.get("power_course")
        if pc:
            ax[1].plot(pc["U_m_s"], 1e-6 * np.asarray(pc["P_elec_W"]), "k-", lw=1.4,
                       label="from the course's table")
        ps = curves.get("power_student")
        if ps:
            ax[1].plot(ps["U_m_s"], 1e-6 * np.asarray(ps["P_elec_W"]), "--", color="C3",
                       lw=1.3, label="from your table")
        ax[1].set(xlabel=axl("wind_speed"), ylabel=axl("elec_power"),
                  title="The ideal operating schedule fed by each table")
        for a in ax:
            a.grid(alpha=0.3)
            a.legend(fontsize=7)
        if not st:
            ax[0].text(0.5, 0.06, "(no tables.py found in your package)", fontsize=8,
                       transform=ax[0].transAxes, ha="center", color="C3")
        out.append(("feedforward", "your tables", fig))
    return out
