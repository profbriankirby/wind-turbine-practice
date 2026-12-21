"""
plots_control_R.py -- figures of the Control R practice pages (both versions): the student's
tower-damping functions against the reference, for the visible cases.  Each figure carries the
id of its entry in 1_edit/19_R_control_page.md (rhs, slope, gains, notch, fa, ss, effect); the
build checks the ids.

  1. rhs     the tower-top accelerations against the displacement (reference, yours)
  2. slope   dT/dbeta along the rated-power line against wind speed
  3. gains   the fore-aft gain schedule against pitch, the side-side gain as a number
  4. notch   the rotor-speed history before and after the notch
  5. fa      acceleration, velocity estimate and pitch increment of the fore-aft decay
  6. ss      velocity estimate and torque increment of the side-side swing, limits drawn
  7. effect  turbine_dynamics step 10h: damping ratios and tower-base DELs with and without
             the dampers (reference results, drawn with the fa case)
Real values.  Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _a(x):
    return np.asarray(x, dtype=float)


def _t(n, dt):
    return np.arange(n) * dt


def _effect(curves):
    """Step-10h results: decay damping ratios and tower-base DELs."""
    dec, tb = curves["decays"], curves["turbulence"]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.2))
    keys = [("off", "reference\ncontroller"), ("notch", "+ notch"), ("fa", "+ notch +\nfore-aft"), ("ss", "+ side-side"),
            ("both", "+ both")]
    x = np.arange(len(keys))
    axs[0].bar(x - 0.2, [dec[k]["zeta_fa"] for k, _ in keys], 0.4, color="C0", label="fore-aft mode")
    axs[0].bar(x + 0.2, [dec[k]["zeta_ss"] for k, _ in keys], 0.4, color="C2", label="side-side mode")
    axs[0].set_xticks(x, [lab for _, lab in keys], fontsize=8)
    axs[0].set(ylabel="damping ratio $\\zeta$", title="Free decays at %.0f m/s (step 10h)" % curves["U_above"])
    axs[0].legend(fontsize=8)
    axs[0].grid(alpha=0.3, axis="y")
    for j, (q, lab) in enumerate((("DEL_fa_MNm", "fore-aft"), ("DEL_ss_MNm", "side-side"))):
        ax = axs[1 + j]
        cases = [("%.0f off" % curves["U_above"], "%.0f m/s\nreference" % curves["U_above"]),
                 ("%.0f both" % curves["U_above"], "%.0f m/s\n+ both" % curves["U_above"]),
                 ("%.0f off" % curves["U_below"], "%.0f m/s\nreference" % curves["U_below"]),
                 ("%.0f both" % curves["U_below"], "%.0f m/s\n+ both" % curves["U_below"])]
        v = [tb[c][q] for c, _ in cases]
        ax.bar(range(4), v, 0.6, color=["0.6", "C3", "0.6", "C3"])
        for k_, vv in enumerate(v):
            ax.text(k_, vv, "%.3g" % vv, ha="center", va="bottom", fontsize=8)
        ax.set_xticks(range(4), [lab_ for _, lab_ in cases], fontsize=8)
        ax.set(ylabel="tower-base %s DEL [MN$\\cdot$m]" % lab, title="%s fatigue in 10-min turbulence" % lab.capitalize())
        ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    return fig


def plots(cases, res, curves):
    """List of (figure id from 19_R_control_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "tower_rhs":
            fig, axs = plt.subplots(1, 2, figsize=(12, 4))
            for ax, xk, ak, lab in ((axs[0], "x_fa_m", "dv_fa", "fore-aft"), (axs[1], "x_ss_m", "dv_ss", "side-side")):
                ax.plot(_a(inp[xk]) * 100, ref[ak], "ks", ms=7, mfc="0.8", label=leg("reference_answer"))
                if mine is not None:
                    ax.plot(_a(inp[xk]) * 100, mine[ak], "o", color="C3", mfc="none", ms=7, label=leg("yours"))
                ax.set(xlabel="%s top displacement [cm]" % lab, ylabel="%s acceleration [m/s$^2$]" % lab,
                       title="%s mode: acceleration at each state" % lab.capitalize())
                ax.grid(alpha=0.3)
                ax.legend(fontsize=8)
            fig.tight_layout()
            out.append(("rhs", c["name"], fig))
        elif f == "thrust_slope":
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(inp["U_m_s"], _a(ref["dT_dbeta_N_rad"]) / 1e6, "k-o", ms=4, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(inp["U_m_s"], _a(mine["dT_dbeta_N_rad"]) / 1e6, "o", color="C3", mfc="none", ms=8, label=leg("yours"))
            ax.set(xlabel="wind speed $U$ [m/s]", ylabel="$\\partial T/\\partial\\beta$ [MN/rad]", ylim=(None, 0),
                   title="Thrust sensitivity to pitch along the rated-power line")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("slope", c["name"], fig))
        elif f == "damper_gains":
            fig, ax = plt.subplots(figsize=(8, 4))
            k = np.arange(len(ref["G_fa_deg_per_m_s"]))
            ax.plot(k, ref["G_fa_deg_per_m_s"], "k-o", ms=4, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(k, mine["G_fa_deg_per_m_s"], "o", color="C3", mfc="none", ms=8, label=leg("yours"))
            ax.set(xlabel="point of the rated-power line (low to high wind)", ylabel="fore-aft gain [deg/(m/s)]", ylim=(0, None),
                   title="Fore-aft gain; side-side gain %.3g N$\\cdot$m/(m/s)%s" % (
                       ref["G_ss_Nm_per_m_s"], "" if mine is None else " (yours %.3g)" % mine["G_ss_Nm_per_m_s"]))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("gains", c["name"], fig))
        elif f == "notch_filter":
            t = _t(len(inp["x"]), inp["dt_s"])
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(t, inp["x"], color="0.6", lw=1, label="input: measured speed")
            ax.plot(t, ref["y"], "k-", lw=1.6, label="notched, " + leg("reference_answer"))
            if mine is not None:
                ax.plot(t[::15], _a(mine["y"])[::15], "o", color="C3", mfc="none", ms=5, label="notched, " + leg("yours"))
            ax.set(xlabel="time $t$ [s]", ylabel="rotor speed $\\Omega$ [rad/s]",
                   title="The notch removes the ripple at %.3f Hz and passes the slow change" % (inp["omega_n_rad_s"] / 2 / np.pi))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("notch", c["name"], fig))
        elif f == "fa_damper":
            t = _t(len(inp["a_fa_m_s2"]), inp["dt_s"])
            fig, axs = plt.subplots(3, 1, figsize=(10, 7.5), sharex=True)
            axs[0].plot(t, inp["a_fa_m_s2"], "k-", lw=1)
            axs[0].set(ylabel="$\\ddot x_{fa}$ [m/s$^2$]", title="Fore-aft damper: accelerometer in, pitch increment out")
            axs[1].plot(t, ref["v_est_m_s"], "k-", lw=1.4, label=leg("reference_answer"))
            axs[2].plot(t, ref["dbeta_deg"], "k-", lw=1.4, label=leg("reference_answer"))
            if mine is not None:
                axs[1].plot(t[::20], _a(mine["v_est_m_s"])[::20], "o", color="C3", mfc="none", ms=4, label=leg("yours"))
                axs[2].plot(t[::20], _a(mine["dbeta_deg"])[::20], "o", color="C3", mfc="none", ms=4, label=leg("yours"))
            ax2 = axs[2].twinx()
            ax2.plot(t, inp["pitch_deg"], ":", color="C1", lw=1)
            ax2.axhline(inp["params"]["on_deg"], color="C1", lw=0.6)
            ax2.set_ylabel("pitch $\\beta$ [deg] (dotted)", color="C1")
            axs[1].set(ylabel="$\\hat v_{fa}$ [m/s]")
            axs[2].set(ylabel="$\\Delta\\beta$ [deg]", xlabel="time $t$ [s]")
            for ax in axs:
                ax.grid(alpha=0.3)
            axs[1].legend(fontsize=8)
            fig.tight_layout()
            out.append(("fa", c["name"], fig))
            if curves.get("decays"):
                out.append(("effect", c["name"], _effect(curves)))
        elif f == "ss_damper":
            t = _t(len(inp["a_ss_m_s2"]), inp["dt_s"])
            fig, axs = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
            axs[0].plot(t, ref["v_est_m_s"], "k-", lw=1.4, label=leg("reference_answer"))
            axs[1].plot(t, _a(ref["dQ_Nm"]) / 1e3, "k-", lw=1.4, label=leg("reference_answer"))
            if mine is not None:
                axs[0].plot(t[::20], _a(mine["v_est_m_s"])[::20], "o", color="C3", mfc="none", ms=4, label=leg("yours"))
                axs[1].plot(t[::20], _a(mine["dQ_Nm"])[::20] / 1e3, "o", color="C3", mfc="none", ms=4, label=leg("yours"))
            lim = inp["params"]["limit_Nm"] / 1e3
            axs[1].axhline(lim, color="C1", ls="--", lw=0.8)
            axs[1].axhline(-lim, color="C1", ls="--", lw=0.8, label="torque limit")
            off = [k for k, gflag in enumerate(inp["generating"]) if not gflag]
            if off:
                for ax in axs:
                    ax.axvspan(t[off[0]], t[off[-1]], color="0.9", zorder=0)
            axs[0].set(ylabel="$\\hat v_{ss}$ [m/s]", title="Side-side damper (gray: not generating)")
            axs[1].set(ylabel="$\\Delta Q_{gen}$ [kN$\\cdot$m]", xlabel="time $t$ [s]")
            for ax in axs:
                ax.grid(alpha=0.3)
                ax.legend(fontsize=8)
            fig.tight_layout()
            out.append(("ss", c["name"], fig))
    return out
