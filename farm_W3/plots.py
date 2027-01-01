"""
plots_farm_W.py -- figures of the Farm W practice pages (all four versions): the student's
resource functions against the reference, for the visible cases.  Each figure carries the id of
its entry in 1_edit/23_W_farm_page.md (weibull, moments, mle, rose, shear, aep, lcoe); the build
checks the ids.

  1. weibull  density and cumulative probability with the measured histogram
  2. moments  A and k by moments (bars; yours as circles)
  3. mle      A and k by maximum likelihood, and the fitted density over the histogram
  4. rose     sector frequency (polar) and sector scale
  5. shear    the power-law profile through the mast and the hub
  6. aep      power curve, density and energy per wind speed; AEP and CF
  7. lcoe     the cost of energy and its capital and operating parts
Real values.  Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _a(x):
    return np.asarray(x, dtype=float)


def _pdf(u, A, k):
    u = _a(u)
    return np.where(u > 0, (k / A) * (np.maximum(u, 1e-12) / A) ** (k - 1) * np.exp(-(np.maximum(u, 0) / A) ** k), 0.0)


def _hist(ax, curves):
    e = _a(curves.get("hist_edges", []))
    if e.size:
        ax.stairs(curves["hist"], e, color="0.6", label="records (%s)" % {"scada": "measured", "era5": "ERA5 reanalysis"}.get(curves.get("kind"), "synthetic"))


def _ab_bars(ax, ref, mine, title):
    x = np.arange(2)
    ax.bar(x, [ref["A_m_s"], ref["k"]], 0.6, color="0.75", label=leg("reference_answer"))
    if mine is not None:
        ax.plot(x, [mine["A_m_s"], mine["k"]], "o", color="C3", mfc="none", ms=9, label=leg("yours"))
    for xi, v in zip(x, [ref["A_m_s"], ref["k"]]):
        ax.annotate("%.3f" % v, (xi, v), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(["scale $A$ [m/s]", "shape $k$"])
    ax.set_title(title, fontsize=9)
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)


def plots(cases, res, curves):
    """List of (figure id from 23_W_farm_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "weibull":
            U = _a(inp["U_m_s"])
            fig, axs = plt.subplots(1, 2, figsize=(12, 4))
            _hist(axs[0], curves)
            axs[0].plot(U, ref["pdf"], "k-", lw=1.8, label=leg("reference_answer"))
            axs[1].plot(U, ref["cdf"], "k-", lw=1.8, label=leg("reference_answer"))
            if mine is not None:
                axs[0].plot(U[::3], _a(mine["pdf"])[::3], "o", color="C3", mfc="none", ms=6, label=leg("yours"))
                axs[1].plot(U[::3], _a(mine["cdf"])[::3], "o", color="C3", mfc="none", ms=6, label=leg("yours"))
            axs[0].set(xlabel=axl("wind_speed"), ylabel="probability density $f(U)$ [s/m]",
                       title="Weibull density, $A$ = %.2f m/s, $k$ = %.2f" % (inp["A_m_s"], inp["k"]))
            axs[1].set(xlabel=axl("wind_speed"), ylabel="cumulative probability $F(U)$", ylim=(0, 1.02),
                       title="Cumulative probability")
            for a_ in axs:
                a_.grid(alpha=0.3)
                a_.legend(fontsize=8)
            fig.tight_layout()
            out.append(("weibull", c["name"], fig))
        elif f == "weibull_moments":
            fig, ax = plt.subplots(figsize=(6, 3.8))
            _ab_bars(ax, ref, mine, "Method of moments: $k = (\\sigma/\\bar U)^{-1.086}$, $A = \\bar U / \\Gamma(1+1/k)$")
            out.append(("moments", c["name"], fig))
        elif f == "weibull_mle":
            fig, axs = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={"width_ratios": [1, 1.6]})
            _ab_bars(axs[0], ref, mine, "Maximum likelihood")
            _hist(axs[1], curves)
            u = np.linspace(0, 25, 300)
            axs[1].plot(u, _pdf(u, ref["A_m_s"], ref["k"]), "k-", lw=1.8, label="fit, " + leg("reference_answer"))
            if mine is not None:
                axs[1].plot(u, _pdf(u, mine["A_m_s"], mine["k"]), "--", color="C3", lw=1.3, label="fit, " + leg("yours"))
            axs[1].set(xlabel=axl("wind_speed"), ylabel="probability density $f(U)$ [s/m]",
                       title="%s: fitted density over the records" % curves.get("farm_name", ""))
            axs[1].grid(alpha=0.3)
            axs[1].legend(fontsize=8)
            fig.tight_layout()
            out.append(("mle", c["name"], fig))
        elif f == "sector_rose":
            n = int(inp["n_sectors"])
            th = np.radians(np.arange(n) * 360.0 / n)
            fig = plt.figure(figsize=(11, 4.4))
            ax = fig.add_subplot(1, 2, 1, projection="polar")
            ax.set_theta_zero_location("N")
            ax.set_theta_direction(-1)
            ax.bar(th, 100 * _a(ref["f"]), width=np.radians(360.0 / n) * 0.85, color="0.7", label=leg("reference_answer"))
            if mine is not None:
                ax.plot(th, 100 * _a(mine["f"]), "o", color="C3", mfc="none", ms=7, label=leg("yours"))
            ax.set_title("Frequency of each sector [%]", fontsize=9)
            ax.legend(fontsize=7, loc="lower left", bbox_to_anchor=(-0.25, -0.15))
            ax2 = fig.add_subplot(1, 2, 2)
            x = np.arange(n) * 360.0 / n
            ax2.bar(x, ref["A_m_s"], 0.8 * 360 / n, color="0.75", label="$A$, " + leg("reference_answer"))
            if mine is not None:
                ax2.plot(x, mine["A_m_s"], "o", color="C3", mfc="none", ms=7, label="$A$, " + leg("yours"))
            ax2.set(xlabel="sector center, wind from [deg]",
                    ylabel="Weibull scale $A$ [m/s]", title="Which directions bring the strong winds")
            ax2.set_xticks(x)
            ax2.tick_params(axis="x", labelsize=7)
            ax2.grid(alpha=0.3, axis="y")
            ax2.legend(fontsize=8)
            fig.tight_layout()
            out.append(("rose", c["name"], fig))
        elif f == "shear":
            z = np.linspace(1, max(inp["z_m"], inp["z2_m"]) * 1.3, 200)
            fig, ax = plt.subplots(figsize=(6, 4.6))
            ax.plot(inp["U2_m_s"] * (z / inp["z2_m"]) ** ref["alpha"], z, "k-", lw=1.6,
                    label="power law, $\\alpha_s$ = %.3f" % ref["alpha"])
            ax.plot([inp["U1_m_s"], inp["U2_m_s"]], [inp["z1_m"], inp["z2_m"]], "s", color="C0", ms=8, label="mast")
            ax.plot(ref["U_m_s"], inp["z_m"], "k*", ms=12, label="hub, " + leg("reference_answer"))
            if mine is not None:
                ax.plot(mine["U_m_s"], inp["z_m"], "o", color="C3", mfc="none", ms=11, label="hub, " + leg("yours"))
            ax.set(xlabel=axl("wind_speed"), ylabel=axl("height"), title="Shear: the wind grows with height")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("shear", c["name"], fig))
        elif f == "aep":
            u = np.linspace(0, 30, 601)
            P = np.interp(u, inp["power_U_m_s"], inp["power_kW"], left=0, right=0)
            dens = sum(fs * _pdf(u, As, ks) for fs, As, ks in zip(inp["f"], inp["A_m_s"], inp["k"])
                       if fs > 0 and np.isfinite(As))
            fig, ax = plt.subplots(figsize=(9, 4.4))
            ax.plot(u, P, "k-", lw=1.4, label="power curve $P(U)$")
            ax.set(xlabel=axl("wind_speed"), ylabel=axl("power", unit="kW"), xlim=(0, 30))
            ax2 = ax.twinx()
            ax2.fill_between(u, 0, 8766 * inp["availability"] * P * dens / 1e3, color="C0", alpha=0.35,
                             label="energy per m/s of wind [MWh/(m/s)]")
            ax2.plot(u, dens * 8766, color="C2", lw=1.2, label="hours per m/s of wind")
            ax2.set(ylabel="per m/s of wind speed")
            h1, l1 = ax.get_legend_handles_labels()
            h2, l2 = ax2.get_legend_handles_labels()
            ax.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper right")
            txt = "AEP %.0f MWh, CF %.1f %% (reference)" % (ref["AEP_kWh"] / 1e3, 100 * ref["CF"])
            if mine is not None:
                txt += "\nyours: AEP %.0f MWh, CF %.1f %%" % (mine["AEP_kWh"] / 1e3, 100 * mine["CF"])
            ax.set_title("Annual energy of one turbine, no wakes\n" + txt, fontsize=9)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("aep", c["name"], fig))
        elif f == "lcoe":
            cap = inp["capex_per_kW"] * inp["fcr"] / inp["aep_MWh_per_MW"] * 1000
            opx = inp["opex_per_kW_yr"] / inp["aep_MWh_per_MW"] * 1000
            fig, ax = plt.subplots(figsize=(6.5, 4))
            ax.bar([0], [cap], 0.5, color="C0", label="capital: CapEx $\\times$ FCR")
            ax.bar([0], [opx], 0.5, bottom=[cap], color="C1", label="operation: OpEx")
            ax.plot([0], [ref["LCOE_per_MWh"]], "k_", ms=40, mew=2, label=leg("reference_answer"))
            if mine is not None:
                ax.plot([0], [mine["LCOE_per_MWh"]], "o", color="C3", mfc="none", ms=10, label=leg("yours"))
            ax.set_xticks([])
            ax.set(ylabel="cost of energy LCOE [USD/MWh]", xlim=(-1, 1.6),
                   title="%.0f USD/MWh = (%.0f x %.4g + %.0f) / %.0f x 1000" % (
                       ref["LCOE_per_MWh"], inp["capex_per_kW"], inp["fcr"], inp["opex_per_kW_yr"], inp["aep_MWh_per_MW"]))
            ax.legend(fontsize=8, loc="upper right")
            ax.grid(alpha=0.3, axis="y")
            out.append(("lcoe", c["name"], fig))
    return out
