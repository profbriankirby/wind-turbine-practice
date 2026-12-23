"""
plots_farm_AB.py -- figures of the Farm AB practice pages (all five versions): the student's storage
and grid functions against the reference, for the visible cases.  Each figure carries the id of its
entry in 1_edit/28_AB_farm_page.md (revenue, curtail, dispatch, economics, firming, capacity,
reactive); the build checks the ids.

  1. revenue    hourly price against output; the capture and baseload prices
  2. curtail    the output's duration curve with the export limit; the curtailed energy
  3. dispatch   one busy week of the store: price and thresholds, output and export, state of charge
                (hydrogen: the whole year)
  4. economics  annual cost against revenue gain of the three stores
  5. firming    how far below full the firming store is, through the year
  6. capacity   output in the scarcity hours against the year's mean
  7. reactive   the capability curve Q(P) against the grid code's requirement
Real values; magnitudes from zero (prices and money that change sign are exempt).  Inputs: the
visible cases, the grading results, curves.json.  Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import legend as leg   # labels from 1_edit/00_legend_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _a(x):
    return np.asarray(x, dtype=float)


def _busy_week(inp, ref):
    """Start index of the 168-h window in which the store discharges most."""
    soc = _a(ref["soc_MWh"])
    out = np.maximum(-np.diff(np.concatenate([[soc[0]], soc])), 0.0)
    w = np.convolve(out, np.ones(168), "valid")
    return int(np.argmax(w))


def plots(cases, res, curves):
    """List of (figure id from 28_AB_farm_page.md, case name, matplotlib figure)."""
    out = []
    econ = [(i, c) for i, c in enumerate(cases) if c["function"] == "storage_economics"]
    if econ:
        fig, ax = plt.subplots(figsize=(8.5, 4.4))
        for k, (i, c) in enumerate(econ):
            ref, mine = c["outputs"], _student(res, i)
            gain = ref["net_annual_usd"] + ref["annual_cost_usd"]
            ax.bar(k - 0.18, ref["annual_cost_usd"] / 1e6, 0.36, color="0.55",
                   label="annual cost (capital + O&M)" if k == 0 else None)
            ax.bar(k + 0.18, gain / 1e6, 0.36, color="C2", label="revenue gain" if k == 0 else None)
            if mine is not None:
                ax.plot(k - 0.18, mine["annual_cost_usd"] / 1e6, "o", color="C3", mfc="none", ms=8,
                        label=leg("yours") if k == 0 else None)
            be = ref["breakeven_capex_usd"] / ref["capex_usd"]
            ax.text(k, max(ref["annual_cost_usd"], gain) / 1e6 * 1.04,
                    "would pay at %.0f %%\nof its CapEx" % (100 * be) if be > 0 else "does not cover\nits fixed O&M",
                    ha="center", va="bottom", fontsize=8)
        ax.set_xticks(range(len(econ)), [c["name"].split(": ")[1] for _, c in econ])
        ax.axhline(0, color="k", lw=0.8)
        top = max(max(c["outputs"]["annual_cost_usd"], c["outputs"]["net_annual_usd"] + c["outputs"]["annual_cost_usd"])
                  for _, c in econ) / 1e6
        ax.set(ylabel="money per year [million USD]", ylim=(min(0, ax.get_ylim()[0]), 1.3 * top),
               title="%s: what each store earns against what it costs" % curves["farm_name"])
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(alpha=0.3, axis="y")
        fig.tight_layout()
        out.append(("economics", econ[0][1]["name"], fig))
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "revenue":
            P, p = _a(inp["P_MW"]), _a(inp["price_usd_MWh"])
            fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={"width_ratios": [2, 1]})
            axs[0].plot(P, p, ".", ms=1.5, color="0.4", alpha=0.5)
            axs[0].axhline(ref["baseload_price"], color="k", ls="--", lw=1,
                           label="baseload %.1f USD/MWh" % ref["baseload_price"])
            axs[0].axhline(ref["capture_price"], color="C1", lw=1.4, label="capture %.1f USD/MWh" % ref["capture_price"])
            axs[0].axhline(0, color="k", lw=0.6)
            axs[0].set(xlabel="farm output $P$ [MW]", ylabel="price $p$ [USD/MWh]", xlim=(0, None),
                       title="Each hour of 2019: prices fall when the wind blows")
            axs[0].legend(fontsize=8)
            axs[0].grid(alpha=0.3)
            v = [ref["baseload_price"], ref["capture_price"]]
            axs[1].bar([0, 1], v, 0.55, color=["0.75", "C1"])
            if mine is not None:
                axs[1].plot([0, 1], [mine["baseload_price"], mine["capture_price"]], "o", color="C3", mfc="none", ms=9,
                            label=leg("yours"))
                axs[1].legend(fontsize=8, loc="lower center")
            axs[1].set_xticks([0, 1], ["baseload", "capture"])
            axs[1].set(ylabel="mean price [USD/MWh]", ylim=(0, 1.2 * max(v)),
                       title="Value factor %.3f" % ref["value_factor"])
            axs[1].grid(alpha=0.3, axis="y")
            fig.tight_layout()
            out.append(("revenue", c["name"], fig))
        elif f == "curtail":
            P, D = _a(inp["P_MW"]), _a(ref["delivered_MW"])
            o = np.argsort(P)[::-1]
            h = np.arange(P.size) * inp["dt_h"]
            fig, ax = plt.subplots(figsize=(8.5, 4.4))
            ax.fill_between(h, D[o], P[o], color="C3", alpha=0.35,
                            label="curtailed %.1f %%" % (100 * ref["curtailed_fraction"]))
            ax.plot(h, P[o], "k-", lw=1.2, label="output, sorted")
            ax.plot(h, D[o], "-", color="C0", lw=1, label="delivered (reference)")
            if mine is not None:
                ax.plot(h, _a(mine["delivered_MW"])[o], "--", color="C3", lw=1, label=leg("yours"))
            ax.axhline(inp["limit_MW"], color="C1", ls=":", lw=1.2, label="export limit %.1f MW" % inp["limit_MW"])
            ax.set(xlabel="hours of the year at or above this output [h]", ylabel="farm output $P$ [MW]",
                   xlim=(0, h[-1]), ylim=(0, 1.1 * P.max()),
                   title="Revenue change %.0fk USD%s" % (ref["revenue_change_usd"] / 1e3,
                                                        " (also stops at negative prices)" if inp["curtail_negative"] else ""))
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("curtail", c["name"], fig))
        elif f == "storage_dispatch":
            yearly = inp["E_store_MWh"] > 100 * inp["P_store_MW"]
            n = len(inp["P_MW"])
            s0 = 0 if yearly else _busy_week(inp, ref)
            sl = slice(s0, n if yearly else s0 + 168)
            t = (np.arange(n)[sl] - s0) * inp["dt_h"] / (24.0 if yearly else 1.0)
            fig, axs = plt.subplots(3, 1, figsize=(10, 7.5), sharex=True)
            axs[0].plot(t, _a(inp["price_usd_MWh"])[sl], "k-", lw=0.8)
            axs[0].axhline(inp["p_low"], color="C0", ls="--", lw=1, label="charge at or below %.1f" % inp["p_low"])
            axs[0].axhline(inp["p_high"], color="C1", ls="--", lw=1, label="discharge at or above %.1f" % inp["p_high"])
            axs[0].set(ylabel="price $p$ [USD/MWh]")
            axs[0].legend(fontsize=7, loc="upper right")
            axs[1].plot(t, _a(inp["P_MW"])[sl], color="0.5", lw=0.9, label="farm output")
            axs[1].plot(t, _a(ref["export_MW"])[sl], color="C2", lw=1, label="export (reference)")
            axs[1].axhline(inp["limit_MW"], color="C3", ls=":", lw=1, label="export limit")
            axs[1].set(ylabel="power [MW]", ylim=(0, None))
            axs[1].legend(fontsize=7, loc="upper right")
            axs[2].plot(t, _a(ref["soc_MWh"])[sl], "k-", lw=1.2, label=leg("reference_answer"))
            if mine is not None:
                axs[2].plot(t, _a(mine["soc_MWh"])[sl], "--", color="C3", lw=1, label=leg("yours"))
            axs[2].axhline(inp["E_store_MWh"], color="0.5", ls=":", lw=1, label="capacity")
            axs[2].set(ylabel="state of charge [MWh]", ylim=(0, 1.1 * inp["E_store_MWh"]),
                       xlabel="days from 1 Jan 2019" if yearly else "hours into the busiest week [h]")
            axs[2].legend(fontsize=7, loc="upper right")
            for ax in axs:
                ax.grid(alpha=0.3)
            cap = ref["captured_MWh"]
            axs[0].set_title("%s: gain %.0fk USD per year, %.0f cycles, %s of curtailment captured"
                             % (c["name"].split(": ")[1], ref["revenue_gain_usd"] / 1e3, ref["cycles"],
                                "%.0f GWh" % (cap / 1e3) if cap > 1e4 else "%.0f MWh" % cap), fontsize=10)
            fig.tight_layout()
            out.append(("dispatch", c["name"], fig))
        elif f == "firming":
            P = _a(inp["P_MW"])
            ec = np.sqrt(inp["eta_rt"])
            x = P - inp["target_MW"]
            S = np.concatenate([[0.0], np.cumsum(np.where(x > 0, ec * x, x / ec) * inp["dt_h"])])
            deficit = np.maximum.accumulate(S) - S
            d_ = np.arange(S.size) * inp["dt_h"] / 24.0
            fig, ax = plt.subplots(figsize=(10, 4.2))
            ax.fill_between(d_, 0, deficit, color="C0", alpha=0.4, label="energy below full")
            ax.axhline(ref["energy_MWh"], color="k", ls="--", lw=1, label="capacity needed %.0f MWh" % ref["energy_MWh"])
            if mine is not None:
                ax.axhline(mine["energy_MWh"], color="C3", ls=":", lw=1.4, label=leg("yours"))
            ax.set(xlabel="days from 1 Jan 2019", ylabel="store below full [MWh]", xlim=(0, d_[-1]),
                   ylim=(0, 1.15 * max(ref["energy_MWh"], 1e-9)),
                   title="A flat %.1f MW: the longest calm sets the store (%.0f hours of the target)"
                         % (inp["target_MW"], ref["energy_MWh"] / inp["target_MW"]))
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("firming", c["name"], fig))
        elif f == "capacity_value":
            P, p = _a(inp["P_MW"]), _a(inp["price_usd_MWh"])
            top = np.argsort(p, kind="stable")[-int(inp["top_hours"]):]
            fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={"width_ratios": [2, 1]})
            axs[0].plot(p, P, ".", ms=1.5, color="0.6", alpha=0.5, label="all hours")
            axs[0].plot(p[top], P[top], "o", ms=3, color="C3", label="the %d highest-price hours" % inp["top_hours"])
            axs[0].set(xlabel="price $p$ [USD/MWh]", ylabel="farm output $P$ [MW]", ylim=(0, 1.05 * inp["rated_MW"]),
                       title="Is the wind there when power is scarce?")
            axs[0].legend(fontsize=8)
            axs[0].grid(alpha=0.3)
            v = [ref["CF"], ref["credit"]]
            axs[1].bar([0, 1], v, 0.55, color=["0.7", "C3"])
            if mine is not None:
                axs[1].plot([0, 1], [mine["CF"], mine["credit"]], "o", color="C0", mfc="none", ms=9, label=leg("yours"))
                axs[1].legend(fontsize=8)
            axs[1].set_xticks([0, 1], ["capacity\nfactor", "capacity\ncredit"])
            axs[1].set(ylabel="fraction of the rating", ylim=(0, 1), title="Exceeded 95 %% of the time: %.2f MW"
                       % ref["exceeded_95_MW"])
            axs[1].grid(alpha=0.3, axis="y")
            fig.tight_layout()
            out.append(("capacity", c["name"], fig))
        elif f == "reactive":
            P = _a(inp["P_MW"])
            Pc = np.linspace(0, inp["S_MVA"], 300)
            Qc = np.sqrt(np.maximum(inp["S_MVA"] ** 2 - Pc ** 2, 0))
            fig, ax = plt.subplots(figsize=(6.5, 7))
            ax.fill_between(Pc, -Qc, Qc, color="C0", alpha=0.15, label="capability, S = %.1f MVA" % inp["S_MVA"])
            ax.plot(P, _a(ref["Q_avail_Mvar"]), "k.", ms=6, label="$Q$ available (reference)")
            if mine is not None:
                ax.plot(P, _a(mine["Q_avail_Mvar"]), "o", color="C3", mfc="none", ms=8, label=leg("yours"))
            for sgn in (1, -1):
                ax.axhline(sgn * ref["Q_req_Mvar"], color="C1", ls="--", lw=1.2,
                           label="grid code $\\pm$%.0f %% of rating" % (100 * inp["q_frac"]) if sgn > 0 else None)
            ax.axvline(inp["rated_MW"], color="0.5", ls=":", lw=1)
            ax.axhline(0, color="k", lw=0.6)
            ax.set(xlabel="active power $P$ [MW]", ylabel="reactive power $Q$ [Mvar]", xlim=(0, 1.1 * inp["S_MVA"]),
                   title="Met at %.0f %% of the powers; full power needs %.1f MVA (pf %.3f)"
                         % (100 * ref["ok_fraction"], ref["S_needed_MVA"], ref["power_factor"]))
            ax.set_aspect("equal")
            ax.legend(fontsize=7, loc="lower left")
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("reactive", c["name"], fig))
    return out
