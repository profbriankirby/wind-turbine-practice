"""
plots_farm_Y.py -- figures of the Farm Y practice pages (all four versions): the student's farm
functions against the reference, for the visible cases.  Each figure carries the id of its entry
in 1_edit/25_Y_farm_page.md (superpose, flow, ti, energy, cable, spacing, search); the build
checks the ids.

  1. superpose  combined deficit per turbine, linear or root-sum-square
  2. flow       the farm map (turbines colored by power, wind arrow) and the power of each turbine
  3. ti         effective turbulence per turbine
  4. energy     net and gross annual energy, with the wake loss against direction (reference sweep)
  5. cable      the layout with its minimum spanning tree and its length
  6. spacing    the spacing study: annual energy and cable per turbine against spacing
  7. search     annual energy and cable of the candidate layouts, the best marked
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


def _mst_edges(x, y):
    """Edges of the minimum spanning tree (Prim), for drawing only."""
    n = x.size
    dist = np.hypot(x[:, None] - x[None, :], y[:, None] - y[None, :])
    inside = np.zeros(n, bool)
    inside[0] = True
    best, parent, edges = dist[0].copy(), np.zeros(n, int), []
    for _ in range(n - 1):
        j = int(np.argmin(np.where(inside, np.inf, best)))
        edges.append((int(parent[j]), j))
        inside[j] = True
        closer = dist[j] < best
        parent = np.where(closer & ~inside, j, parent)
        best = np.minimum(best, dist[j])
    return edges


def _bars(ax, ref, mine, ylabel, title):
    k = np.arange(len(ref))
    ax.bar(k, ref, 0.7, color="0.75", label=leg("reference_answer"))
    if mine is not None:
        ax.plot(k, mine, "o", color="C3", mfc="none", ms=6, label=leg("yours"))
    ax.set(xlabel="turbine (in the order of the inputs)", ylabel=ylabel, title=title)
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)


def _arrow(ax, theta):
    """An arrow in the upper-left corner of the map, pointing where the wind blows."""
    t = np.radians(theta)
    c = np.array([0.1, 0.88])                                  # axes fraction
    e = 0.07 * np.array([-np.sin(t), -np.cos(t)])
    ax.annotate("", xy=c + e, xytext=c - e, xycoords="axes fraction", textcoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", lw=2, color="C3"))
    ax.text(0.18, 0.88, "wind from %.0f$^\\circ$" % theta, transform=ax.transAxes, fontsize=8, color="C3",
            ha="left", va="center")


def plots(cases, res, curves):
    """List of (figure id from 25_Y_farm_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "superpose":
            fig, ax = plt.subplots(figsize=(8, 3.8))
            _bars(ax, ref["delta"], None if mine is None else mine["delta"], "combined deficit $\\delta_i$",
                  "Wakes combined by %s superposition" % ("linear" if inp["method"] == "linear" else "root-sum-square"))
            out.append(("superpose", c["name"], fig))
        elif f == "farm_flow":
            x, y = _a(inp["x_m"]), _a(inp["y_m"])
            fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
            sc = axs[0].scatter(x, y, c=ref["P_kW"], cmap="viridis", s=40, edgecolor="k", lw=0.4)
            fig.colorbar(sc, ax=axs[0], label="power $P$ [kW]")
            _arrow(axs[0], inp["theta_deg"])
            pad = 0.25 * max(np.ptp(x), np.ptp(y), 1.0)
            axs[0].set(xlabel="east $x$ [m]", ylabel="north $y$ [m]", aspect="equal",
                       xlim=(x.min() - pad, x.max() + 0.1 * pad), ylim=(y.min() - 0.1 * pad, y.max() + pad),
                       title="Power of each turbine (reference), %.0f m/s" % inp["U_m_s"])
            _bars(axs[1], ref["P_kW"], None if mine is None else mine["P_kW"], "power $P$ [kW]",
                  "%s wakes, %s: wake loss %.1f %%" % (inp["model"], inp["superposition"], 100 * ref["wake_loss"]))
            fig.tight_layout()
            out.append(("flow", c["name"], fig))
        elif f == "effective_ti":
            fig, ax = plt.subplots(figsize=(8, 3.8))
            _bars(ax, ref["TI"], None if mine is None else mine["TI"], "turbulence intensity $TI$",
                  "Turbulence each turbine sees (ambient %.2f)" % inp["TI_amb"])
            ax.axhline(inp["TI_amb"], color="0.4", ls=":")
            out.append(("ti", c["name"], fig))
        elif f == "annual_energy":
            fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
            vals = [ref["gross_MWh"] / 1e3, ref["net_MWh"] / 1e3]
            axs[0].bar([0, 1], vals, 0.55, color=["0.85", "0.6"], label=leg("reference_answer"))
            if mine is not None:
                axs[0].plot([0, 1], [mine["gross_MWh"] / 1e3, mine["net_MWh"] / 1e3], "o", color="C3", mfc="none", ms=9,
                            label=leg("yours"))
            for k, v in enumerate(vals):
                axs[0].text(k, v / 2, "%.1f GWh" % v, ha="center", va="center", fontsize=9)
            axs[0].set_xticks([0, 1], ["without wakes", "with wakes"])
            axs[0].set(ylabel="annual energy $E$ [GWh]", title="Annual energy: wake loss %.1f %%" % (100 * ref["wake_loss"]))
            axs[0].legend(fontsize=8, loc="lower right")
            axs[0].grid(alpha=0.3, axis="y")
            axs[1].plot(curves["sweep_deg"], 100 * _a(curves["sweep_loss"]), "k-", lw=1.4)
            axs[1].set(xlabel="wind direction $\\theta$ [deg]", ylabel="wake loss at 8 m/s [%]", xlim=(0, 360),
                       title="Why the loss depends on direction (reference)")
            axs[1].set_xticks(np.arange(0, 361, 45))
            axs[1].grid(alpha=0.3)
            fig.tight_layout()
            out.append(("energy", c["name"], fig))
        elif f == "mst_length":
            x, y = _a(inp["x_m"]), _a(inp["y_m"])
            fig, ax = plt.subplots(figsize=(7, 5))
            for a_, b_ in _mst_edges(x, y):
                ax.plot([x[a_], x[b_]], [y[a_], y[b_]], "-", color="C1", lw=1.2)
            ax.plot(x, y, "k^", ms=6)
            ttl = "Cable (minimum spanning tree): %.2f km" % (ref["length_m"] / 1e3)
            if mine is not None:
                ttl += "; yours %.2f km" % (mine["length_m"] / 1e3)
            ax.set(xlabel="east $x$ [m]", ylabel="north $y$ [m]", aspect="equal", title=ttl)
            ax.grid(alpha=0.3)
            out.append(("cable", c["name"], fig))
        elif f == "layout_search":
            lx, ly = inp["layouts_x_m"], inp["layouts_y_m"]
            n = len(lx[0])
            net = _a(ref["net_MWh"]) / 1e3
            if "grid" in c["name"]:
                sp = _a(curves["spacings_D"])
                fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
                axs[0].plot(sp, net / n, "k-o", ms=4, label=leg("reference_answer"))
                if mine is not None:
                    axs[0].plot(sp, _a(mine["net_MWh"]) / 1e3 / n, "o", color="C3", mfc="none", ms=8, label=leg("yours"))
                axs[0].set(xlabel="spacing $s/D$", ylabel="annual energy per turbine [GWh]",
                           title="More space, less wake loss")
                axs[0].legend(fontsize=8)
                axs[0].grid(alpha=0.3)
                axs[1].plot(sp, _a(ref["cable_m"]) / 1e3 / n, "k-o", ms=4, label=leg("reference_answer"))
                if mine is not None:
                    axs[1].plot(sp, _a(mine["cable_m"]) / 1e3 / n, "o", color="C3", mfc="none", ms=8, label=leg("yours"))
                axs[1].set(xlabel="spacing $s/D$", ylabel="cable per turbine [km]", title="...but more cable and land")
                axs[1].legend(fontsize=8)
                axs[1].grid(alpha=0.3)
                fig.tight_layout()
                out.append(("spacing", c["name"], fig))
            else:
                b = int(ref["best"])
                fig, axs = plt.subplots(1, 3, figsize=(15, 4.4))
                for k_, (ax, ttl) in enumerate(zip(axs[:2], ("the real layout", "the best candidate"))):
                    j = 0 if k_ == 0 else b
                    x, y = _a(lx[j]), _a(ly[j])
                    for a_, b_ in _mst_edges(x, y):
                        ax.plot([x[a_], x[b_]], [y[a_], y[b_]], "-", color="C1", lw=1)
                    ax.plot(x, y, "k^", ms=6)
                    ax.set(xlabel="east $x$ [m]", ylabel="north $y$ [m]", aspect="equal",
                           title="%s (no. %d): %.2f GWh" % (ttl, j, net[j]))
                    ax.grid(alpha=0.3)
                k = np.arange(net.size)
                axs[2].bar(k, net, 0.7, color=["C0" if q == 0 else ("C2" if q == b else "0.75") for q in k],
                           label=leg("reference_answer"))
                if mine is not None:
                    axs[2].plot(k, _a(mine["net_MWh"]) / 1e3, "o", color="C3", mfc="none", ms=7, label=leg("yours"))
                axs[2].set_ylim(net.min() * 0.97, net.max() * 1.02)
                axs[2].set(xlabel="candidate layout (0 = real)", ylabel="annual energy $E$ [GWh]",
                           title="Random search: the best is no. %d" % b)
                axs[2].legend(fontsize=8)
                axs[2].grid(alpha=0.3, axis="y")
                fig.tight_layout()
                out.append(("search", c["name"], fig))
    return out
