"""
plots_sizing_J.py -- figures of the Sizing J practice pages (all three versions): the student's blade
structure and pitch-bearing functions against the reference, for the visible cases.  Each
figure carries the id of its entry in page_sizing_J.md (moment, caps, deflection, stiffness,
clearance, inertia, ring, actuator); the build checks the ids.

  1. moment      the flapwise moment along the span
  2. caps        the cap thickness for strength, fatigue and the larger, along the span
  3. deflection  the tip deflection (bar)
  4. stiffness   the stiffness factor and the deflection it gives against the allowance
  5. clearance   a side view: tower, downward blade tip, clearance
  6. inertia     the integrand m (r_hub + s)^2 along the blade and the total J
  7. ring        C_a against P_a, and L10 against the required revolutions (real values)
  8. actuator    friction and inertia parts of the actuator torque
  9. cost        UNGRADED: mass and material cost of the spar caps (strength and stiffened)
                 and the whole blade's cost from the course cost model (courseware.cost)
Inputs: the visible cases, the grading results, curves.json.  Packages: numpy, matplotlib.
"""

import textwrap

import numpy as np
import matplotlib.pyplot as plt
from courseware import cost as cw_cost                                       # given, ungraded
from courseware.axis_labels import label as axl, unit_only, legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _bars(ax, labels, ref, mine, ylabel):
    x = np.arange(len(labels))
    ax.bar(x, ref, 0.6, color="0.75", label=leg("reference"))
    if mine is not None:
        ax.plot(x, mine, "o", color="C3", mfc="none", ms=9, label=leg("yours"))
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set(ylabel=ylabel)
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)


# --- real values, not ratios: one panel per group of quantities in one unit ---
_PREFIXED = ("N", "N m", "J", "Pa", "rev", "W", "USD")     # units that take k, M, G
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
    value, your value or None) for a quantity your function computes; (label, value, None,
    "given") for a given or published value shown for comparison (your code does not compute
    it, so it has no red circle); (label, value, None, "limit") for an allowable or a
    requirement drawn as a dashed line.  Reference: gray bars with the number written on
    them; given: white hatched bars; yours: red circles."""
    bars = [it for it in items if len(it) < 4 or it[3] == "given"]
    lims = [it for it in items if len(it) == 4 and it[3] == "limit"]
    f, ul = _scaled([it[1] for it in items] + [it[2] for it in bars if it[2] is not None], unit)
    x = np.arange(len(bars))
    rv = np.array([it[1] for it in bars], float) / f
    given = np.array([len(it) == 4 for it in bars])
    if (~given).any():
        ax.bar(x[~given], rv[~given], 0.6, color="0.75", label=leg("reference_answer"))
    if given.any():
        ax.bar(x[given], rv[given], 0.6, color="white", edgecolor="0.55", hatch="///",
               label=leg("given"))
    for k, v in enumerate(rv):                      # the number inside the bar's end
        ax.annotate("%.3g" % v, (k, v), xytext=(0, -3 if v >= 0 else 3),
                    textcoords="offset points", ha="center",
                    va="top" if v >= 0 else "bottom", fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.7)
                    if given[k] else None)
    mk = [(k, it[2] / f) for k, it in enumerate(bars) if it[2] is not None]
    if mk:
        ax.plot([k for k, _ in mk], [v for _, v in mk], "o", color="C3", mfc="none", ms=9,
                label=leg("yours"))
    for j, (lab, v, _, _) in enumerate(lims):       # named in the legend
        ax.axhline(v / f, color="k", ls=("--", ":", "-.")[j % 3], lw=0.9,
                   label="%s = %.3g" % (lab, v / f))
    ax.set_xlim(-0.75, len(bars) - 0.25)
    ax.set_xticks(x)
    ax.set_xticklabels([textwrap.fill(it[0], 9) for it in bars], fontsize=8)
    ax.set_ylabel(unit_only(ul))                    # bars of one unit; none if dimensionless
    ax.set_title(ptitle, fontsize=9)
    ax.axhline(0, color="k", lw=0.6)
    ax.grid(alpha=0.3, axis="y")
    ax.margins(y=0.45 if len(lims) + given.any() + bool(mk) >= 2 else 0.25)
    ax.legend(fontsize=7, loc="upper right")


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
    """List of (figure id from page_sizing_J.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "flap_moment":
            x = [inp["r_hub_m"]] + list(inp["r_m"])
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(x, ref["M_Nm"], "k-", lw=1.5, label=leg("reference"))
            if mine:
                ax.plot(x, mine["M_Nm"], "--", color="C3", lw=1.3, label=leg("yours"))
            ax.set(xlabel=axl("radius"), ylabel=axl("flap_moment"),
                   title="Flapwise bending moment along the blade")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("moment", c["name"], fig))
        elif f == "cap_thickness":
            n = np.arange(len(inp["h_m"]))
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(n, 1e3 * np.asarray(ref["t_ult_m"], float), "k--", label=("ultimate, " + leg("reference")))
            ax.plot(n, 1e3 * np.asarray(ref["t_fat_m"], float), "k:", label=("fatigue, " + leg("reference")))
            ax.plot(n, 1e3 * np.asarray(ref["t_m"], float), "k-", lw=1.8, label=("cap, " + leg("reference")))
            if mine:
                ax.plot(n, 1e3 * np.asarray(mine["t_m"], float), "o", color="C3", mfc="none",
                        label=("cap, " + leg("yours")))
            ax.set(xlabel=axl("station_blade"), ylabel=axl("cap_thickness"),
                   title="Spar caps for strength and fatigue")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("caps", c["name"], fig))
        elif f == "tip_deflection":
            fig, ax = plt.subplots(figsize=(5, 3.4))
            _bars(ax, ["tip deflection"], ref["delta_m"], mine["delta_m"] if mine else None, axl("tip_deflection"))
            ax.set_title("Tip deflection under the design moment", fontsize=10)
            out.append(("deflection", c["name"], fig))
        elif f == "stiffness_factor":
            fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
            _bars(ax[0], ["k"], ref["k"], mine["k"] if mine else None, axl("stiff_factor"))
            _bars(ax[1], ["deflection"], ref["delta_m"], mine["delta_m"] if mine else None, axl("tip_deflection"))
            ax[1].axhline(inp["delta_allow_m"], color="k", ls="--", lw=0.8)
            fig.suptitle("Caps thickened until the tip deflection fits the allowance (dashed)",
                         fontsize=10)
            out.append(("stiffness", c["name"], fig))
        elif f == "tip_clearance":
            fig, ax = plt.subplots(figsize=(6, 4.2))
            z, D = np.asarray(inp["tower_z"], float), np.asarray(inp["tower_D"], float)
            ax.fill_betweenx(z, -D / 2, D / 2, color="0.85", label="tower")
            ax.plot([-inp["overhang_m"], ref["x_tip_m"][0]], [inp["z_hub_m"], ref["z_tip_m"][0]],
                    "k-", lw=2, label=("blade (" + leg("reference") + ")"))
            if mine:
                ax.plot([-inp["overhang_m"], mine["x_tip_m"][0]],
                        [inp["z_hub_m"], mine["z_tip_m"][0]], "--", color="C3", lw=1.5,
                        label=("blade (" + leg("yours") + ")"))
            ax.set(xlabel=axl("downwind"), ylabel=axl("height"),
                   title="Clearance %.2f m (reference)" % ref["clearance_m"][0])
            ax.set_aspect("equal", adjustable="datalim")
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            out.append(("clearance", c["name"], fig))
        elif f == "rotor_inertia":
            s, m = np.asarray(inp["s_m"], float), np.asarray(inp["m_kg_m"], float)
            rho = (inp["r_hub_m"] + s) * np.cos(np.radians(inp["cone_deg"]))
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
            ax[0].plot(s, m * rho**2, "k-")
            ax[0].set(xlabel=axl("root_distance"),
                      ylabel=axl("inertia_density"), title="Where the inertia comes from")
            ax[0].grid(alpha=0.3)
            _panel(ax[1], "Rotor inertia about the shaft", "kg m^2",
                   [("blades", _v(ref, "J_blades_kg_m2"), _v(mine, "J_blades_kg_m2")),
                    ("rotor + hub + gen.", _v(ref, "J_kg_m2"), _v(mine, "J_kg_m2"))])
            fig.tight_layout()
            out.append(("inertia", c["name"], fig))
        elif f == "ring_life":
            fig = _values("%s pitch ring: rating against load, life against the requirement"
                          % inp["kind"],
                          [("Basic rating $C_a$ and equivalent load $P_a$", "N",
                            [("C_a", _v(ref, "C_a_N"), _v(mine, "C_a_N")),
                             ("P_a", _v(ref, "P_a_N"), _v(mine, "P_a_N"))]),
                           ("Life L10 against the required revolutions", "rev",
                            [("L10", 1e6 * _v(ref, "L10_Mrev"),
                              None if mine is None else 1e6 * _v(mine, "L10_Mrev")),
                             ("required", inp["revs_req"], None, "limit")])])
            out.append(("ring", c["name"], fig))
        elif f == "actuator_torque":
            fig = _values("Pitch actuator: bearing friction and the total it must supply",
                          [("Torque about the pitch axis", "N m",
                            [("friction T_f", _v(ref, "T_f_Nm"), _v(mine, "T_f_Nm")),
                             ("actuator T_act", _v(ref, "T_act_Nm"), _v(mine, "T_act_Nm"))])],
                          figsize=(5.5, 3.5))
            out.append(("actuator", c["name"], fig))
    fig = _cost_figure(cases, res)
    if fig is not None:
        out.append(fig)
    return out


def _cost_figure(cases, res):
    """UNGRADED cost readout (courseware.cost): the spar caps of one blade, for strength and
    stiffened by k (reference and yours), and the whole blade from the cost model."""
    idx = {c["function"]: i for i, c in enumerate(cases)}
    if "stiffness_factor" not in idx:
        return None
    i = idx["stiffness_factor"]
    c = cases[i]
    inp, ref, mine = c["inputs"], c["outputs"], _student(res, i)
    mat = cw_cost.cap_material(inp["E_Pa"])
    t0 = np.asarray(inp["t_m"], float)

    def caps(k):
        return cw_cost.cap_cost(inp["s_m"], inp["w_m"], None if k is None else k * t0, mat)
    strength = caps(1.0)
    r_st = caps(float(ref["k"][0]))
    y_st = None if mine is None else caps(float(mine["k"][0]))
    groups = [("Spar caps of one blade: mass", "kg",
               [("for strength", strength["mass_kg"], None, "given"),
                ("stiffened (x k)", r_st["mass_kg"], None if y_st is None else y_st["mass_kg"])]),
              ("Spar caps: %s fiber + resin (2019 USD)" % mat, "USD",
               [("for strength", strength["cost"], None, "given"),
                ("stiffened (x k)", r_st["cost"], None if y_st is None else y_st["cost"])])]
    if "rotor_inertia" in idx:
        ri = cases[idx["rotor_inertia"]]["inputs"]
        s, m = np.asarray(ri["s_m"], float), np.asarray(ri["m_kg_m"], float)
        mb = float(np.sum(0.5 * (m[1:] + m[:-1]) * np.diff(s)))
        small = mb < 1000.0                           # the model is for megawatt blades
        mlab = ("%.3g kg" % mb) if small else ("%.3g t" % (mb / 1e3))
        groups.append(("Whole blade, cost model (2023 USD)" +
                       ("\n(MW-blade model: outside its range here)" if small else ""), "USD",
                       [("one blade, " + mlab, cw_cost.blade_cost(mb), None, "given")]))
    fig = _values("Not graded: what your caps cost (course cost model)", groups,
                  figsize=(11.5, 3.6))
    return ("cost", c["name"], fig)
