"""
plots.py -- figures of the Sizing I practice pages (all three versions): the student's
design-load functions against the reference, for the visible cases.  Each figure carries the
id of its entry in page.md (gust, bins, fatigue, frame, table, slm); the page prints the
spec's title, "look for" and follow-up questions under it, and the build checks the ids.

  1. gust     the extreme operating gust against time: reference (black) and yours (red)
  2. bins     the Rayleigh bin probabilities: reference (gray bars) and yours (red circles)
  3. fatigue  for the lifetime case, the load histories (top) and the DEL and cycle count
              (bottom, bars); for the short ASTM example, the history with its numbers
  4. frame    the blade-frame flapwise and edgewise moments against pitch
  5. table    the design load per channel (bars, labelled with the governing case)
  6. slm      the simplified load model: flapwise root moment of cases B, C, H, I and the
              four design loads, reference (gray) and yours (red)
Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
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


def plots(cases, res, curves):
    """List of (figure id from page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref = c["inputs"], c["outputs"]
        f = c["function"]
        if f == "eog_wind":
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(inp["t_s"], ref["U_m_s"], "k-", lw=1.5,
                    label="reference (V_gust %.2f m/s)" % ref["V_gust_m_s"][0])
            if mine:
                ax.plot(inp["t_s"], mine["U_m_s"], "--", color="C3", lw=1.3,
                        label="yours (V_gust %.2f m/s)" % mine["V_gust_m_s"][0])
            ax.set(xlabel="time (s)", ylabel="hub-height wind (m/s)",
                   title="Extreme operating gust: %s" % c["name"].split(": ", 1)[-1])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("gust", c["name"], fig))
        elif f == "rayleigh_bins":
            e = np.asarray(inp["edges_m_s"], float)
            mid = 0.5 * (e[1:] + e[:-1])
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.bar(mid, ref["p"], 0.8 * np.diff(e), color="0.75", label="reference")
            if mine:
                ax.plot(mid, mine["p"], "o", color="C3", mfc="none", ms=8, label="yours")
            ax.set(xlabel="mean wind of the bin (m/s)", ylabel="probability",
                   title="Rayleigh bins, mean wind %.1f m/s (sum %.3f)"
                   % (inp["V_ave_m_s"], sum(ref["p"])))
            ax.grid(alpha=0.3, axis="y")
            ax.legend(fontsize=8)
            out.append(("bins", c["name"], fig))
        elif f == "fatigue_del":
            fig, ax = plt.subplots(2, 1, figsize=(8, 5.6),
                                   gridspec_kw={"height_ratios": [2, 1]})
            for k, x in enumerate(inp["histories"]):
                ax[0].plot(np.asarray(x, float), lw=0.8, color=str(0.15 + 0.25 * k),
                           label="history %d (x %.3g in the life)" % (k + 1, inp["repeats"][k]))
            ax[0].set(xlabel="sample", ylabel="load",
                      title="Fatigue: %s" % c["name"].split(": ", 1)[-1])
            ax[0].legend(fontsize=7)
            ax[0].grid(alpha=0.3)
            _bars(ax[1], ["DEL (m %g, N_eq %.3g)" % (inp["m"], inp["n_eq"])], ref["DEL"],
                  mine["DEL"] if mine else None, "DEL")
            ax[1].set_title("cycles counted: reference %.4g%s" % (
                ref["cycles"][0], ", yours %.4g" % mine["cycles"][0] if mine else ""),
                fontsize=9)
            ax[1].legend(fontsize=8)
            out.append(("fatigue", c["name"], fig))
        elif f == "blade_frame":
            b = np.asarray(inp["pitch_deg"], float)
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(b, ref["M_flap_b_Nm"], "kx-", label="flapwise, reference")
            ax.plot(b, ref["M_edge_b_Nm"], "k+--", label="edgewise, reference")
            if mine:
                ax.plot(b, mine["M_flap_b_Nm"], "o", color="C3", mfc="none", label="flapwise, yours")
                ax.plot(b, mine["M_edge_b_Nm"], "s", color="C3", mfc="none", label="edgewise, yours")
            ax.set(xlabel="pitch (deg)", ylabel="root moment in the blade frame (N m)",
                   title="The same rotor-frame moments seen by the pitched blade")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("frame", c["name"], fig))
        elif f == "design_table":
            names = [cc["name"] for cc in inp["cases"]]
            fig, ax = plt.subplots(figsize=(9, 3.8))
            ref_d = np.asarray(ref["design"], float)
            scale = np.where(ref_d > 0, ref_d, 1.0)
            _bars(ax, inp["channels"], ref_d / scale,
                  None if not mine else np.asarray(mine["design"], float) / scale,
                  "design load / reference")
            for k, g in enumerate(ref["governing"]):
                ax.annotate(names[int(g)].split(" ")[0], (k, 1.06), ha="center", va="bottom",
                            fontsize=7)
            ax.set_ylim(0, 1.4)
            ax.set_title("Design table: governing case above each channel's bar", fontsize=10)
            ax.legend(fontsize=8)
            out.append(("table", c["name"], fig))
        elif f == "slm_loads":
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
            _bars(ax[0], ["B yaw", "C yaw err", "H parked", "I exposure"], ref["flap_BCHI_Nm"],
                  mine["flap_BCHI_Nm"] if mine else None, "flapwise root moment (N m)")
            ax[0].set_title("Flapwise root moment by load case", fontsize=10)
            ref_d = np.asarray(ref["design"], float)
            _bars(ax[1], ["flapwise", "thrust", "torque", "bending"], ref_d / ref_d,
                  None if not mine else np.asarray(mine["design"], float) / ref_d,
                  "design load / reference")
            ax[1].set_ylim(0, 1.4)
            ax[1].set_title("Design loads (x 3.0): N m, N, N m, N m", fontsize=10)
            ax[0].legend(fontsize=8)
            out.append(("slm", c["name"], fig))
    return out
