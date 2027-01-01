"""
plots_farm_AA.py -- figures of the Farm AA practice pages (all five versions): the student's cost
functions against the reference, for the visible cases.  Each figure carries the id of its entry
in 1_edit/27_AA_farm_page.md (cost, power, energy, plant, sweep, spacing, uncertainty); the build
checks the ids.

  1. cost         the turbine's cost by component (horizontal bars), reference and yours
  2. power        the generic power curve
  3. energy       gross and net annual energy at the hub and on the taller tower
  4. plant        the plant's CapEx per kW and its cost of energy
  5. sweep        cost of energy against rotor diameter, rating and hub height
  6. spacing      cost of energy against grid spacing
  7. uncertainty  the tornado chart and the cost of energy at P50 and P90
Real values; every axis from zero.  Inputs: the visible cases, the grading results, curves.json.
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


def _mark(ax, x, y, mine_y):
    if mine_y is not None:
        ax.plot(x, mine_y, "o", color="C3", mfc="none", ms=7, label=leg("yours"))


def plots(cases, res, curves):
    """List of (figure id from 27_AA_farm_page.md, case name, matplotlib figure)."""
    out = []
    sweeps = [(i, c) for i, c in enumerate(cases) if c["function"] == "design_sweep"]
    if sweeps:
        fig, axs = plt.subplots(1, len(sweeps), figsize=(5 * len(sweeps), 4.2))
        for ax, (i, c) in zip(np.atleast_1d(axs), sweeps):
            inp, ref, mine = c["inputs"], c["outputs"], _student(res, i)
            key, lab, sc = (("D_m", "rotor diameter $D$ [m]", 1.0) if "rotor" in c["name"] else
                            ("P_kW", "rating $P_r$ [MW]", 1e-3) if "rating" in c["name"] else
                            ("H_m", "hub height $z_{hub}$ [m]", 1.0))
            x = _a(inp[key]) * sc
            y = _a(ref["lcoe_usd_MWh"])
            ax.plot(x, y, "k-o", ms=4, label=leg("reference_answer"))
            _mark(ax, x, y, None if mine is None else _a(mine["lcoe_usd_MWh"]))
            b = int(ref["best"])
            ax.plot(x[b], y[b], "*", color="C2", ms=14, label="lowest: %.0f USD/MWh" % y[b])
            ax.axvline({"D_m": curves["D_m"], "P_kW": curves["P_kW"] * 1e-3, "H_m": curves["H_m"]}[key],
                       color="0.5", ls="--", lw=1, label="the farm's %s" % curves["turbine_name"])
            ax.set(xlabel=lab, ylabel="cost of energy [USD/MWh]", ylim=(0, 1.15 * y.max()), xlim=(0, None))
            ax.legend(fontsize=7)
            ax.grid(alpha=0.3)
        fig.suptitle("%s: what each design choice does to the cost of energy" % curves["farm_name"], fontsize=10)
        fig.tight_layout()
        out.append(("sweep", sweeps[0][1]["name"], fig))
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "turbine_cost":
            comp = curves["components"]
            v = _a(ref["cost_usd"]) / 1e3 / inp["P_kW"] * 1e3            # USD per kW
            order = np.argsort(v)
            fig, ax = plt.subplots(figsize=(8, 5.4))
            ax.barh(np.arange(len(comp)), v[order], 0.7, color="0.7", label=leg("reference_answer"))
            if mine is not None:
                ax.plot((_a(mine["cost_usd"]) / inp["P_kW"])[order], np.arange(len(comp)), "o", color="C3", mfc="none",
                        ms=7, label=leg("yours"))
            ax.set_yticks(np.arange(len(comp)), [comp[k].replace("_", " ") for k in order], fontsize=8)
            ax.set(xlabel="cost per kW installed [USD/kW]", xlim=(0, None),
                   title="%.0f USD/kW: rotor %.0f, nacelle %.0f, tower %.0f USD/kW" % (
                       ref["turbine_usd"] / inp["P_kW"], ref["rotor_usd"] / inp["P_kW"], ref["nacelle_usd"] / inp["P_kW"],
                       ref["tower_usd"] / inp["P_kW"]))
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3, axis="x")
            fig.tight_layout()
            out.append(("cost", c["name"], fig))
        elif f == "power_curve":
            U = _a(inp["U_m_s"])
            fig, ax = plt.subplots(figsize=(8, 4.2))
            ax.plot(U, _a(ref["P_kW"]) / 1e3, "k-", lw=1.6, label=leg("reference_answer"))
            _mark(ax, U, None, None if mine is None else _a(mine["P_kW"]) / 1e3)
            ax.set(xlabel="wind speed $U$ [m/s]", ylabel="power $P$ [MW]", ylim=(0, None), xlim=(0, 30),
                   title="Generic power curve: $C_P$ = %.3g, $\\eta$ = %.3g, rated %.2f MW" % (inp["Cp"], inp["eta"], inp["P_kW"] / 1e3))
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("power", c["name"], fig))
        elif f == "aep":
            fig, ax = plt.subplots(figsize=(6.5, 4.2))
            v = [ref["gross_MWh"] / 1e3, ref["net_MWh"] / 1e3]
            ax.bar([0, 1], v, 0.55, color=["0.85", "0.55"])
            for q_, vv in enumerate(v):
                ax.text(q_, vv / 2, "%.2f GWh" % vv, ha="center", va="center", fontsize=9)
            if mine is not None:
                ax.plot([0, 1], [mine["gross_MWh"] / 1e3, mine["net_MWh"] / 1e3], "o", color="C3", mfc="none", ms=9)
            ax.set_xticks([0, 1], ["gross", "net"])
            ax.set(ylabel="annual energy of one turbine $E$ [GWh]", ylim=(0, 1.15 * max(v)),
                   title="Hub %.0f m: capacity factor %.1f %% (circles: yours)" % (inp["H_m"], 100 * ref["CF"]))
            ax.grid(alpha=0.3, axis="y")
            fig.tight_layout()
            out.append(("energy", c["name"], fig))
        elif f == "plant_lcoe":
            NP = inp["N"] * inp["P_kW"]
            parts = [("turbines", inp["N"] * inp["turbine_usd"] / NP), ("balance of system", inp["bos_per_kW"]),
                     ("soft costs", inp["soft_per_kW"]), ("array cable", inp["cable_m"] * inp["cable_usd_per_m"] / NP),
                     ("lease area", inp["area_km2"] * inp["area_usd_per_km2"] / NP)]
            fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
            left = 0.0
            for k, (lab, v) in enumerate(parts):
                axs[0].barh(0, v, left=left, color="C%d" % k, label="%s %.0f" % (lab, v))
                left += v
            if mine is not None:
                axs[0].plot(mine["capex_per_kW"], 0, "o", color="C3", mfc="none", ms=10)
            axs[0].set(xlabel="capital expenditure [USD/kW]", xlim=(0, 1.1 * left), yticks=[],
                       title="CapEx %.0f USD/kW" % ref["capex_per_kW"])
            axs[0].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=3)
            axs[1].bar([0], [ref["lcoe_usd_MWh"]], 0.5, color="0.6")
            if mine is not None:
                axs[1].plot([0], [mine["lcoe_usd_MWh"]], "o", color="C3", mfc="none", ms=10)
            axs[1].set_xticks([0], [curves["farm_name"]])
            axs[1].set(ylabel="cost of energy [USD/MWh]", ylim=(0, 1.3 * ref["lcoe_usd_MWh"]),
                       title="%.0f USD/MWh" % ref["lcoe_usd_MWh"])
            axs[1].grid(alpha=0.3, axis="y")
            fig.tight_layout()
            out.append(("plant", c["name"], fig))
        elif f == "spacing_lcoe":
            s = _a(inp["spacings_D"])
            y = _a(ref["lcoe_usd_MWh"])
            fig, ax = plt.subplots(figsize=(8, 4.2))
            ax.plot(s, y, "k-o", ms=4, label=leg("reference_answer"))
            _mark(ax, s, y, None if mine is None else _a(mine["lcoe_usd_MWh"]))
            ax.axvline(ref["best_spacing_D"], color="C2", ls="--", lw=1, label="lowest at %g D" % ref["best_spacing_D"])
            ax.set(xlabel="grid spacing $s/D$", ylabel="cost of energy [USD/MWh]", ylim=(0, 1.15 * y.max()), xlim=(0, None),
                   title="Closer: more wake loss.  Farther: more cable and area.")
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("spacing", c["name"], fig))
        elif f == "uncertainty":
            names = ["CapEx", "fixed charge rate", "OpEx", "energy"]
            base = ref["lcoe_P50"]
            lo, hi = _a(ref["tornado_low"]) - base, _a(ref["tornado_high"]) - base
            order = np.argsort(np.abs(hi - lo))
            fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
            yk = np.arange(4)
            axs[0].barh(yk, lo[order], 0.6, color="C0", label="input %d %% lower" % round(100 * inp["delta"]))
            axs[0].barh(yk, hi[order], 0.6, color="C1", label="input %d %% higher" % round(100 * inp["delta"]))
            axs[0].axvline(0, color="k", lw=0.8)
            axs[0].set_yticks(yk, [names[k] for k in order])
            axs[0].set(xlabel="change of the cost of energy [USD/MWh]", title="Tornado around %.0f USD/MWh" % base)
            axs[0].legend(fontsize=8)
            axs[0].grid(alpha=0.3, axis="x")
            v = [ref["lcoe_P50"], ref["lcoe_P90"]]
            axs[1].bar([0, 1], v, 0.55, color=["0.7", "0.45"])
            for q_, vv in enumerate(v):
                axs[1].text(q_, vv / 2, "%.0f" % vv, ha="center", va="center", color="w" if q_ else "k")
            if mine is not None:
                axs[1].plot([0, 1], [mine["lcoe_P50"], mine["lcoe_P90"]], "o", color="C3", mfc="none", ms=9)
            axs[1].set_xticks([0, 1], ["P50", "P90"])
            axs[1].set(ylabel="cost of energy [USD/MWh]", ylim=(0, 1.2 * max(v)),
                       title="Energy uncertainty %.1f %%: P90 costs %.0f %% more" % (100 * ref["sigma"], 100 * (v[1] / v[0] - 1)))
            axs[1].grid(alpha=0.3, axis="y")
            fig.tight_layout()
            out.append(("uncertainty", c["name"], fig))
    return out
