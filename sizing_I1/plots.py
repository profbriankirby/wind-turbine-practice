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


# --- real values, not ratios: one panel per group of quantities in one unit ---
_PREFIXED = ("N", "N m", "J", "Pa", "rev", "W")     # units that take k, M, G
_PREFIX = ((1e9, "G"), (1e6, "M"), (1e3, "k"))


def _scaled(vals, unit):
    """Factor and label so the largest |value| reads below 1000 (SI prefix where usual)."""
    big = max([abs(v) for v in vals if v is not None and np.isfinite(v)] + [0.0])
    if unit in _PREFIXED:
        for f, p in _PREFIX:
            if big >= f:
                return f, p + unit
        return 1.0, unit
    if unit == "kg" and big >= 1e3:
        return 1e3, "t"                              # tonnes
    if unit and big >= 1e4:                          # a power of ten, e.g. 10^6 kg m^2
        n = 3 * int(np.floor(np.log10(big) / 3))
        return 10.0**n, "10^%d %s" % (n, unit)
    return 1.0, unit


def _panel(ax, ptitle, unit, items):
    """One panel of real values (not ratios to the reference).  Item: (label, reference
    value, your value or None), or (label, value, None, "limit") for an allowable or a
    requirement drawn as a dashed line.  Reference: gray bars with the number written on
    them; yours: red circles."""
    bars = [it for it in items if len(it) < 4]
    lims = [it for it in items if len(it) == 4]
    f, ul = _scaled([it[1] for it in items] + [it[2] for it in bars if it[2] is not None], unit)
    x = np.arange(len(bars))
    rv = np.array([it[1] for it in bars], float) / f
    ax.bar(x, rv, 0.6, color="0.75", label="reference")
    for k, v in enumerate(rv):                      # the number inside the bar's end
        ax.annotate("%.3g" % v, (k, v), xytext=(0, -3 if v >= 0 else 3),
                    textcoords="offset points", ha="center",
                    va="top" if v >= 0 else "bottom", fontsize=8)
    mk = [(k, it[2] / f) for k, it in enumerate(bars) if it[2] is not None]
    if mk:
        ax.plot([k for k, _ in mk], [v for _, v in mk], "o", color="C3", mfc="none", ms=9,
                label="yours")
    for lab, v, _, _ in lims:                       # label inside the axes, right end
        ax.axhline(v / f, color="k", ls="--", lw=0.9)
        ax.text(0.98, v / f, "%s %.3g" % (lab, v / f), ha="right", va="bottom", fontsize=8,
                transform=ax.get_yaxis_transform())
    ax.set_xlim(-0.75, len(bars) - 0.25)
    ax.set_xticks(x)
    ax.set_xticklabels([it[0] for it in bars], fontsize=8)
    ax.set_ylabel(ul if ul else "(-)")
    ax.set_title(ptitle, fontsize=9)
    ax.axhline(0, color="k", lw=0.6)
    ax.grid(alpha=0.3, axis="y")
    ax.margins(y=0.18)
    ax.legend(fontsize=7, loc="best")


def _values(title, groups, figsize=None):
    """Figure of real values: one _panel per group (panel title, unit, items)."""
    fig, axs = plt.subplots(1, len(groups), figsize=figsize or (3.3 * len(groups) + 0.8, 3.5),
                            squeeze=False)
    for ax, (ptitle, unit, items) in zip(axs[0], groups):
        _panel(ax, ptitle, unit, items)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    return fig


def _v(d, key):
    """First value of an output (None when you have no result)."""
    return None if d is None else float(d[key][0])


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
            unit = ("flapwise root moment (N m)" if "flapwise" in c["name"]
                    else "load (-): the standard's example")
            ax[0].set(xlabel="sample", ylabel=unit,
                      title="Fatigue: %s" % c["name"].split(": ", 1)[-1])
            ax[0].legend(fontsize=7)
            ax[0].grid(alpha=0.3)
            _bars(ax[1], ["DEL (m %g, N_eq %.3g)" % (inp["m"], inp["n_eq"])], ref["DEL"],
                  mine["DEL"] if mine else None, "DEL, " + unit.split(" (")[0]
                  + (" (N m)" if "N m" in unit else " (-)"))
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
            gov = [names[int(g)].split(" ")[0] for g in ref["governing"]]
            yd = None if not mine else np.asarray(mine["design"], float)
            item = lambda k, ch: ("%s\n(%s)" % (ch.rsplit("_", 1)[0], gov[k]),  # noqa: E731
                                  ref["design"][k], None if yd is None else yd[k])
            forces = [item(k, ch) for k, ch in enumerate(inp["channels"]) if ch.endswith("_N")]
            moments = [item(k, ch) for k, ch in enumerate(inp["channels"]) if ch.endswith("_Nm")]
            fig = _values("Design table: each channel's design load, governing case in brackets",
                          [("Forces", "N", forces), ("Moments", "N m", moments)],
                          figsize=(10.5, 3.8))
            out.append(("table", c["name"], fig))
        elif f == "slm_loads":
            fl = ref["flap_BCHI_Nm"]
            fm = mine["flap_BCHI_Nm"] if mine else [None] * 4
            dr = ref["design"]
            dm = mine["design"] if mine else [None] * 4
            fig = _values("Simplified load model: characteristic loads by case, design loads "
                          "(x 3.0)",
                          [("Flapwise root moment by load case", "N m",
                            [(lab, fl[k], fm[k]) for k, lab in
                             enumerate(["B yaw", "C yaw err", "H parked", "I exposure"])]),
                           ("Design moments", "N m",
                            [("flapwise", dr[0], dm[0]), ("shaft torque", dr[2], dm[2]),
                             ("shaft bending", dr[3], dm[3])]),
                           ("Design thrust", "N", [("thrust", dr[1], dm[1])])],
                          figsize=(11, 3.6))
            out.append(("slm", c["name"], fig))
    return out
