"""
plots_control_U.py -- figures of the Control U practice pages (three versions): the student's yaw
functions against the reference, for the visible cases.  Each figure carries the id of its entry
in 1_edit/21_U_control_page.md (fit, run, metrics, vane, compare); the build checks the ids.

  1. fit      the yawed-BEM power and thrust ratios with the fitted cos^p curve
  2. run      wind direction, nacelle heading, yaw error and yaw rate of a controller run
  3. metrics  the energy and yaw-activity numbers of a run, as values
  4. vane     the tail vane's restoring moment against the heading off the wind
  5. compare  energy lost against yaw travel for the controllers of turbine_dynamics step 10j
              (the small turbine: energy lost for three tail-vane areas)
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


def _compare(curves):
    """Energy lost (%) against yaw travel (deg) over the step-10j runs (one hour of direction)."""
    c = curves["controllers"]
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for k, mk in zip(c, ("s", "o", "o", "o", "D")):
        r = c[k]
        lost = 100 * (1 - r["power_ratio_mean"])
        ax.plot(r["yaw_travel_deg"], lost, mk, color="k" if k == "none" else ("C0" if k.startswith("ind") else "C3"), ms=8)
        name = {"none": "no yawing"}.get(k, k.replace("industrial", "industrial, start at") + (" deg" if k.startswith("ind") else ""))
        off = {"industrial 8": (6, -12), "industrial 12": (-6, 6)}.get(k, (6, 4))   # 8 and 12 deg sit close together
        ax.annotate("%s: %.1f %%" % (name, lost), (r["yaw_travel_deg"], lost), xytext=off, textcoords="offset points", fontsize=8,
                    ha="right" if off[0] < 0 else "left")
    top = max(100 * (1 - r["power_ratio_mean"]) for r in c.values())
    ax.set(ylim=(0, 1.25 * top), xlim=(0, None), xlabel="yaw travel in the hour [deg]", ylabel="energy lost to misalignment [%]",
           title="%s, %g m/s, one hour of turbulent direction: energy against yaw-drive wear" % (curves["turbine_name"], curves["settings"]["U"]))
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def _compare_vane(curves):
    """Energy lost (%) for the tail-vane areas of turbine_dynamics step 10j (the small turbine)."""
    tv = curves["tail_vane"]
    keys = sorted(tv, key=float)
    lost = [100 * (1 - tv[k]["power_ratio_mean"]) for k in keys]
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    ax.bar(range(len(keys)), lost, 0.55, color="0.6")
    for i, v in enumerate(lost):
        ax.annotate("%.1f %%" % v, (i, v), xytext=(0, 3), textcoords="offset points", ha="center")
    ax.set_xticks(range(len(keys)), ["vane area %s m$^2$" % k for k in keys])
    ax.set(ylim=(0, 1.3 * max(lost)), ylabel="energy lost to misalignment [%]",
           title="Small turbine, %g m/s, one hour: a bigger vane follows the flicker too" % curves["settings"]["U"])
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    return fig


def plots(cases, res, curves):
    """List of (figure id from 21_U_control_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "fit_cos_exponent":
            g, r = _a(inp["gamma_deg"]), _a(inp["ratio"])
            gg = np.linspace(g.min(), g.max(), 200)
            fig, ax = plt.subplots(figsize=(7.5, 4.4))
            ax.plot(g, r, "ks", ms=5, label="yawed BEM (table)")
            ax.plot(gg, np.cos(np.radians(gg)) ** ref["p"], "k-", lw=1.2, label="$\\cos^p\\gamma$, p = %.2f (%s)" % (ref["p"], leg("reference_answer")))
            if mine is not None:
                ax.plot(gg, np.cos(np.radians(gg)) ** mine["p"], "--", color="C3", lw=1.2, label="p = %.2f (%s)" % (mine["p"], leg("yours")))
            ax.plot(gg, np.cos(np.radians(gg)) ** 3, ":", color="0.5", lw=1, label="momentum theory (power), p = 3")
            ax.axvspan(-inp["max_deg"], inp["max_deg"], color="C0", alpha=0.06, label="fitted range")
            ax.set(ylim=(0, 1.05), xlabel="yaw misalignment $\\gamma$ [deg]", ylabel="ratio to the aligned value",
                   title="Power and thrust fall with misalignment")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("fit", c["name"], fig))
        elif f == "yaw_run":
            n = len(inp["theta_deg"])
            t = np.arange(n) * inp["dt_s"] / 60
            yaw = _a(ref["yaw_deg"])
            th = yaw + _a(ref["error_deg"])          # the direction drawn within +/-180 deg of the heading (no jumps at north)
            fig, axs = plt.subplots(3, 1, figsize=(10, 7.5), sharex=True)
            axs[0].plot(t, th, color="0.6", lw=0.7, label="wind direction")
            axs[0].plot(t, ref["yaw_deg"], "k-", lw=1.4, label="nacelle heading, " + leg("reference_answer"))
            axs[1].plot(t, ref["error_deg"], "k-", lw=0.8, label=leg("reference_answer"))
            axs[2].plot(t, ref["rate_deg_s"], "k-", lw=0.9, label=leg("reference_answer"))
            if mine is not None:
                for ax, k in zip(axs, ("yaw_deg", "error_deg", "rate_deg_s")):
                    ax.plot(t[::40], _a(mine[k])[::40], "o", color="C3", mfc="none", ms=4, label=leg("yours"))
            if inp["controller"] == "industrial":
                for s in (1, -1):
                    axs[1].axhline(s * inp["params"]["e_start_deg"], color="C1", ls="--", lw=0.8)
            axs[0].set(ylabel="angle [deg]", title="%s controller: the nacelle follows the slow part of the wind direction" % inp["controller"].replace("pi", "PI"))
            axs[1].set(ylabel="yaw error [deg]")
            axs[2].set(xlabel="time $t$ [min]", ylabel="yaw rate [deg/s]")
            for ax in axs:
                ax.grid(alpha=0.3)
                ax.legend(fontsize=8, loc="upper right")
            fig.tight_layout()
            out.append(("run", c["name"], fig))
        elif f == "yaw_metrics":
            keys = (("power_ratio_mean", "mean power ratio", 1), ("yaw_travel_deg", "yaw travel [deg]", 1),
                    ("n_starts", "drive starts", 1), ("time_yawing_s", "time yawing [s]", 1), ("error_rms_deg", "rms yaw error [deg]", 1))
            fig, axs = plt.subplots(1, 5, figsize=(14, 3.6))
            for ax, (k, lab, _) in zip(axs, keys):
                ax.bar([0], [ref[k]], 0.5, color="0.75", label=leg("reference_answer"))
                if mine is not None:
                    ax.plot([0], [mine[k]], "o", color="C3", mfc="none", ms=10, label=leg("yours"))
                ax.annotate("%.4g" % ref[k], (0, ref[k]), xytext=(0, 3), textcoords="offset points", ha="center")
                ax.set(xticks=[], xlim=(-1, 1), ylim=(0, 1.2 * max(ref[k], 1e-9)), title=lab)
                ax.grid(alpha=0.3, axis="y")
            axs[0].legend(fontsize=8)
            fig.suptitle("A 20-minute run: the energy kept and what it cost the yaw drive")
            fig.tight_layout()
            out.append(("metrics", c["name"], fig))
        elif f == "tail_vane_moment":
            d = _a(inp["psi_deg"]) - _a(inp["theta_deg"])
            fig, ax = plt.subplots(figsize=(7.5, 4.4))
            ax.plot(d, ref["M_vane_Nm"], "k-", lw=1.3, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(d, mine["M_vane_Nm"], "o", color="C3", mfc="none", ms=5, label=leg("yours"))
            ax.axhline(0, color="0.5", lw=0.6)
            ax.axvline(0, color="0.5", lw=0.6)
            ax.set(xlabel="heading off the wind $\\psi_y - \\theta_w$ [deg]", ylabel="vane moment $M_v$ [N$\\cdot$m]",
                   title="The vane pushes the nacelle back into the wind (vane area %.2f m$^2$)" % inp["A_v_m2"])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("vane", c["name"], fig))
            out.append(("compare", c["name"], _compare(curves) if curves.get("controllers") else _compare_vane(curves)))
    return out
