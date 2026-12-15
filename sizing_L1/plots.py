"""
plots.py -- figures of the Sizing L practice pages (all three versions): the student's tower-top
and tower functions against the reference, for the visible cases.  Each figure carries the id
of its entry in page.md (rna, moments, yawring, yawdrive, shell, walls, frequency, column); the
build checks the ids.

  1. rna        rotor, nacelle and RNA masses and the center's position (relative bars)
  2. moments    the fore-aft and side-side tower-top moments per wind bin
  3. yawring    equivalent load, life, required revolutions and life ratio (relative bars)
  4. yawdrive   the yaw inertia, friction and drive torque (relative bars)
  5. shell      the buckling reduction chi and the imperfection factor alpha along the height
  6. walls      the wall thickness for each criterion and the governing one along the height
  7. frequency  the first frequency against the 1P and 3P bands and the soft-stiff window
  8. column     the column load against the Euler load
Inputs: the visible cases, the grading results, curves.json.  Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _bars(ax, labels, ref, mine, ylabel):
    x = np.arange(len(labels))
    ax.bar(x, ref, 0.6, color="0.75", label="reference")
    if mine is not None:
        ax.plot(x, mine, "o", color="C3", mfc="none", ms=9, label="yours")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set(ylabel=ylabel)
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)


def _rel(ref, mine, keys):
    r = np.array([ref[k][0] for k in keys], float)
    m = None if mine is None else np.array([mine[k][0] for k in keys], float) / r
    return np.ones_like(r), m


def plots(cases, res, curves):
    """List of (figure id from page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "rna_mass":
            fig, ax = plt.subplots(figsize=(7, 3.4))
            r1, m1 = _rel(ref, mine, ["m_rotor_kg", "m_RNA_kg", "x_cm_m"])
            _bars(ax, ["rotor mass", "RNA mass", "center x"], r1, m1, "yours / reference")
            ax.set_ylim(-1.6, 1.6)
            ax.set_title("RNA %.4g kg, center %.2f m from the tower axis (reference)"
                         % (ref["m_RNA_kg"][0], ref["x_cm_m"][0]), fontsize=10)
            out.append(("rna", c["name"], fig))
        elif f == "tower_top_moments":
            U = inp["U_m_s"]
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(U, ref["M_fa_Nm"], "k-o", ms=4, label="fore-aft (reference)")
            ax.plot(U, ref["M_ss_Nm"], "k--", label="side-side (reference)")
            ax.axhline(ref["M_grav_Nm"][0], color="0.5", ls=":", label="RNA weight alone")
            if mine:
                ax.plot(U, mine["M_fa_Nm"], "o", color="C3", mfc="none", label="fore-aft (yours)")
            ax.set(xlabel="wind speed (m/s)", ylabel="moment (N m)",
                   title="Tower-top moments (design fore-aft %.3g N m)" % ref["M_fa_design_Nm"][0])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("moments", c["name"], fig))
        elif f == "yaw_ring_life":
            fig, ax = plt.subplots(figsize=(8, 3.4))
            r1, m1 = _rel(ref, mine, ["P_a_N", "L10_Mrev", "revs_req", "life_ratio"])
            _bars(ax, ["P_a", "L10", "required revs", "life ratio"], r1, m1, "yours / reference")
            ax.set_ylim(0, 1.6)
            ax.set_title("%s yaw ring: life ratio %.3g (reference)" % (inp["kind"], ref["life_ratio"][0]),
                         fontsize=10)
            out.append(("yawring", c["name"], fig))
        elif f == "yaw_drive_torque":
            fig, ax = plt.subplots(figsize=(7, 3.4))
            r1, m1 = _rel(ref, mine, ["J_yaw_kg_m2", "T_f_Nm", "T_yaw_Nm"])
            _bars(ax, ["yaw inertia", "friction", "drive torque"], r1, m1, "yours / reference")
            ax.set_ylim(0, 1.6)
            ax.set_title("Yaw drive %.3g N m (reference)" % ref["T_yaw_Nm"][0], fontsize=10)
            out.append(("yawdrive", c["name"], fig))
        elif f == "shell_buckling":
            n = np.arange(len(inp["D_m"]))
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(n, ref["chi"], "k-", label="chi (reference)")
            ax.plot(n, ref["alpha"], "k--", label="alpha (reference)")
            if mine:
                ax.plot(n, mine["chi"], "o", color="C3", mfc="none", label="chi (yours)")
            ax.set(xlabel="station (base to top)", ylabel="factor", ylim=(0, 1.1),
                   title="Shell buckling: reduction chi and imperfection factor alpha")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("shell", c["name"], fig))
        elif f == "wall_thickness":
            n = np.arange(len(inp["D_m"]))
            fig, ax = plt.subplots(figsize=(8, 3.6))
            for key, ls, lab in (("t_stress_m", ":", "stress"), ("t_buckling_m", "--", "buckling"),
                                 ("t_fatigue_m", "-.", "weld fatigue")):
                ax.plot(n, 1e3 * np.asarray(ref[key]), "k" + ls, label=lab)
            ax.plot(n, 1e3 * np.asarray(ref["t_m"]), "k-", lw=2, label="wall (reference)")
            if mine:
                ax.plot(n, 1e3 * np.asarray(mine["t_m"]), "o", color="C3", mfc="none", label="yours")
            ax.set(xlabel="station (base to top)", ylabel="wall thickness (mm)",
                   title="The wall each criterion needs; the largest is built")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("walls", c["name"], fig))
        elif f == "tower_frequency":
            fig, ax = plt.subplots(figsize=(8, 2.8))
            n1, n2 = inp["n_min_rpm"] / 60, inp["n_max_rpm"] / 60
            ax.axvspan(n1, n2, color="0.8", label="1P band")
            ax.axvspan(3 * n1, 3 * n2, color="0.55", label="3P band")
            ax.axvline(ref["f1_Hz"][0], color="k", lw=2, label="f1 (reference)")
            if mine:
                ax.axvline(mine["f1_Hz"][0], color="C3", ls="--", lw=1.5, label="f1 (yours)")
            lo, hi = ref["window_lo_Hz"][0], ref["window_hi_Hz"][0]
            ax.set(xlabel="frequency (Hz)", yticks=[],
                   title="First tower frequency %.3g Hz; soft-stiff window %s"
                   % (ref["f1_Hz"][0], "%.3g-%.3g Hz" % (lo, hi) if lo < hi else "none (1P reaches 3P)"))
            ax.set_xlim(0, 1.2 * max(3 * n2, ref["f1_Hz"][0]))
            ax.legend(fontsize=8, loc="upper right")
            out.append(("frequency", c["name"], fig))
        elif f == "euler_buckling":
            fig, ax = plt.subplots(figsize=(6, 3.4))
            r1, m1 = _rel(ref, mine, ["P_cr_N", "utilization"])
            _bars(ax, ["Euler load", "utilization"], r1, m1, "yours / reference")
            ax.set_ylim(0, 1.6)
            ax.set_title("Column utilization %.3f (reference)" % ref["utilization"][0], fontsize=10)
            out.append(("column", c["name"], fig))
    return out
