"""
plots_farm_X.py -- figures of the Farm X practice pages (all three versions): the student's wake
functions against the reference, for the visible cases.  Each figure carries the id of its entry
in 1_edit/24_X_farm_page.md (jensen, gaussian, average, ti, pair); the build checks the ids.

  1. jensen    deficit map behind the rotor (reference) and the axis deficit (reference, yours)
  2. gaussian  the same for the Gaussian wake
  3. average   the rotor-averaged deficit as a value (bar; yours as a circle)
  4. ti        added and total turbulence against x/D
  5. pair      power ratio against the wind angle, with the measured SCADA dip where there is one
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


def _map(inp, ref, mine, title):
    x, r, d = _a(inp["x_m"]) / inp["D_m"], _a(inp["r_m"]) / inp["D_m"], _a(ref["delta"])
    nx = np.unique(x).size
    X, R, Dl = x.reshape(nx, -1), r.reshape(nx, -1), d.reshape(nx, -1)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4))
    pc = axs[0].pcolormesh(X, R, Dl, shading="nearest", cmap="Blues", vmin=0, vmax=np.nanmax(Dl))
    fig.colorbar(pc, ax=axs[0], label="velocity deficit $\\delta$")
    axs[0].set(xlabel="distance downstream $x/D$", ylabel="distance from the axis $r/D$", title=title)
    j0 = int(np.argmin(np.abs(R[0])))
    axs[1].plot(X[:, j0], Dl[:, j0], "k-", lw=1.8, label="axis, " + leg("reference_answer"))
    if mine is not None:
        axs[1].plot(X[:, j0], _a(mine["delta"]).reshape(nx, -1)[:, j0], "o", color="C3", mfc="none", ms=7, label="axis, " + leg("yours"))
    axs[1].set(xlabel="distance downstream $x/D$", ylabel="velocity deficit $\\delta = 1 - U_w/U$", ylim=(0, None),
               title="Deficit on the wake axis")
    axs[1].grid(alpha=0.3)
    axs[1].legend(fontsize=8)
    fig.tight_layout()
    return fig


def plots(cases, res, curves):
    """List of (figure id from 24_X_farm_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "jensen":
            out.append(("jensen", c["name"], _map(inp, ref, mine, "Jensen top-hat, $C_T$ = %.2f, $k_w$ = %.3g" % (inp["CT"], inp["k_w"]))))
        elif f == "gaussian":
            out.append(("gaussian", c["name"], _map(inp, ref, mine, "Gaussian, $C_T$ = %.2f, TI = %.2f" % (inp["CT"], inp["TI"]))))
        elif f == "rotor_average":
            fig, ax = plt.subplots(figsize=(5.5, 3.8))
            ax.bar([0], [ref["delta_avg"]], 0.5, color="0.75", label=leg("reference_answer"))
            if mine is not None:
                ax.plot([0], [mine["delta_avg"]], "o", color="C3", mfc="none", ms=10, label=leg("yours"))
            ax.annotate("%.4f" % ref["delta_avg"], (0, ref["delta_avg"]), xytext=(0, 3), textcoords="offset points", ha="center")
            ax.set_xticks([])
            ax.set(ylabel="rotor-averaged deficit", xlim=(-1, 1),
                   title="%s model, %.1f D downstream, %.2f D to the side" % (inp["model"], inp["x_m"] / inp["D_m"],
                                                                         inp["y_c_m"] / inp["D_m"]))
            ax.grid(alpha=0.3, axis="y")
            ax.legend(fontsize=8)
            out.append(("average", c["name"], fig))
        elif f == "added_ti":
            x = _a(inp["x_m"]) / inp["D_m"]
            fig, ax = plt.subplots(figsize=(7.5, 4))
            ax.plot(x, ref["TI"], "k-", lw=1.8, label="total, " + leg("reference_answer"))
            ax.plot(x, ref["TI_add"], "k--", lw=1.2, label="added, " + leg("reference_answer"))
            if mine is not None:
                ax.plot(x, mine["TI"], "o", color="C3", mfc="none", ms=6, label="total, " + leg("yours"))
                ax.plot(x, mine["TI_add"], "s", color="C3", mfc="none", ms=5, label="added, " + leg("yours"))
            ax.axhline(inp["TI_amb"], color="0.5", ls=":", label="ambient")
            ax.set(xlabel="distance downstream $x/D$", ylabel="turbulence intensity $TI$", ylim=(0, None),
                   title="Turbulence added by the wake (Crespo-Hernandez)")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("ti", c["name"], fig))
        elif f == "pair_ratio":
            th = _a(inp["theta_deg"])
            fig, ax = plt.subplots(figsize=(8.5, 4.4))
            if curves.get("measured_ratio") is not None:
                mr = np.array([np.nan if v is None else v for v in curves["measured_ratio"]], float)
                ax.plot(curves["measured_theta"], mr, "k.", ms=6, label="measured SCADA (5-10 m/s)")
            ax.plot(th, ref["ratio"], "-", color="C0", lw=1.8, label="Gaussian, " + leg("reference_answer"))
            if curves.get("jensen_ratio") is not None and len(curves["jensen_ratio"]) == th.size:
                ax.plot(th, curves["jensen_ratio"], "-", color="C1", lw=1.2, label="Jensen (reference)")
            if mine is not None:
                ax.plot(th, mine["ratio"], "o", color="C3", mfc="none", ms=5, label="Gaussian, " + leg("yours"))
            ax.set(xlabel="wind angle from the line joining the pair [deg]",
                   ylabel="power ratio $P_\\mathrm{down}/P_\\mathrm{up}$", ylim=(0, 1.4),
                   title="%s, %.1f D apart, %.1f m/s" % (curves.get("pair", ""), inp["L_m"] / inp["D_m"], inp["U_m_s"]))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("pair", c["name"], fig))
    return out
