"""
plots_sizing_L.py -- figures of the Sizing L practice pages (all three versions): the student's tower-top
and tower functions against the reference, for the visible cases.  Each figure carries the id
of its entry in page_sizing_L.md (rna, moments, yawring, yawdrive, shell, walls, frequency, column); the
build checks the ids.

  1. rna        rotor, nacelle and RNA masses (kg) and the centers of mass (m)
  2. moments    the fore-aft and side-side tower-top moments per wind bin
  3. yawring    rating and equivalent load (N), L10 and the required revolutions
  4. yawdrive   yaw inertia (kg m^2), aero yaw moment, friction and drive torque (N m)
  5. shell      the buckling reduction chi and the imperfection factor alpha along the height
  6. walls      the wall thickness for each criterion and the governing one along the height
  7. frequency  the first frequency against the 1P and 3P bands and the soft-stiff window
  8. column     the column load against the Euler load
  cost        UNGRADED: tower mass and cost from your walls against the published walls
              (course cost model, courseware.cost)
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
    """List of (figure id from page_sizing_L.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "rna_mass":
            fig = _values("Rotor-nacelle assembly: what the tower top carries",
                          [("Masses", "kg",
                            [("rotor", _v(ref, "m_rotor_kg"), _v(mine, "m_rotor_kg")),
                             ("nacelle", inp["m_nac_kg"], None, "given"),
                             ("RNA", _v(ref, "m_RNA_kg"), _v(mine, "m_RNA_kg"))]),
                           ("Center of mass, downwind of the tower axis", "m",
                            [("rotor", inp["x_rot_m"], None, "given"),
                             ("nacelle", inp["x_nac_m"], None, "given"),
                             ("RNA", _v(ref, "x_cm_m"), _v(mine, "x_cm_m"))])],
                          figsize=(9.5, 3.5))
            out.append(("rna", c["name"], fig))
        elif f == "tower_top_moments":
            U = inp["U_m_s"]
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(U, ref["M_fa_Nm"], "k-o", ms=4, label=("fore-aft (" + leg("reference") + ")"))
            ax.plot(U, ref["M_ss_Nm"], "k--", label=("side-side (" + leg("reference") + ")"))
            ax.axhline(ref["M_grav_Nm"][0], color="0.5", ls=":", label="RNA weight alone")
            if mine:
                ax.plot(U, mine["M_fa_Nm"], "o", color="C3", mfc="none", label=("fore-aft (" + leg("yours") + ")"))
            ax.set(xlabel=axl("wind_speed"), ylabel=axl("moment"),
                   title="Tower-top moments (design fore-aft %.3g N$\\cdot$m)" % ref["M_fa_design_Nm"][0])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("moments", c["name"], fig))
        elif f == "yaw_ring_life":
            fig = _values("%s yaw ring: equivalent load, and life against the requirement"
                          % inp["kind"],
                          [("Rating $C_a$ and equivalent load $P_a$", "N",
                            [("rating C_a", inp["C_a_N"], None, "given"),
                             ("P_a", _v(ref, "P_a_N"), _v(mine, "P_a_N"))]),
                           ("Life L10 and the revolutions required", "rev",
                            [("L10", 1e6 * _v(ref, "L10_Mrev"),
                              None if mine is None else 1e6 * _v(mine, "L10_Mrev")),
                             ("required", _v(ref, "revs_req"), _v(mine, "revs_req"))])],
                          figsize=(8.5, 3.5))
            out.append(("yawring", c["name"], fig))
        elif f == "yaw_drive_torque":
            fig = _values("Yaw drive: inertia to accelerate, friction to overcome",
                          [("Inertia about the tower axis", "kg m^2",
                            [("J_yaw", _v(ref, "J_yaw_kg_m2"), _v(mine, "J_yaw_kg_m2"))]),
                           ("Torque about the tower axis", "N m",
                            [("aero yaw moment", inp["M_yaw_design_Nm"], None, "given"),
                             ("friction T_f", _v(ref, "T_f_Nm"), _v(mine, "T_f_Nm")),
                             ("drive T_yaw", _v(ref, "T_yaw_Nm"), _v(mine, "T_yaw_Nm"))])],
                          figsize=(9.5, 3.5))
            out.append(("yawdrive", c["name"], fig))
        elif f == "shell_buckling":
            n = np.arange(len(inp["D_m"]))
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(n, ref["chi"], "k-", label=("$\\chi$ (" + leg("reference") + ")"))
            ax.plot(n, ref["alpha"], "k--", label=("$\\alpha$ (" + leg("reference") + ")"))
            if mine:
                ax.plot(n, mine["chi"], "o", color="C3", mfc="none", label=("$\\chi$ (" + leg("yours") + ")"))
            ax.set(xlabel=axl("station_tower"), ylabel=axl("factor"), ylim=(0, 1.1),
                   title="Shell buckling: reduction $\\chi$ and imperfection factor $\\alpha$")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("shell", c["name"], fig))
        elif f == "wall_thickness":
            n = np.arange(len(inp["D_m"]))
            fig, ax = plt.subplots(figsize=(8, 3.6))
            for key, ls, lab in (("t_stress_m", ":", "stress"), ("t_buckling_m", "--", "buckling"),
                                 ("t_fatigue_m", "-.", "weld fatigue")):
                ax.plot(n, 1e3 * np.asarray(ref[key]), "k" + ls, label=lab)
            ax.plot(n, 1e3 * np.asarray(ref["t_m"]), "k-", lw=2, label=("wall (" + leg("reference") + ")"))
            if mine:
                ax.plot(n, 1e3 * np.asarray(mine["t_m"]), "o", color="C3", mfc="none", label=leg("yours"))
            ax.set(xlabel=axl("station_tower"), ylabel=axl("wall"),
                   title="The wall each criterion needs; the largest is built")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("walls", c["name"], fig))
        elif f == "tower_frequency":
            fig, ax = plt.subplots(figsize=(8, 2.8))
            n1, n2 = inp["n_min_rpm"] / 60, inp["n_max_rpm"] / 60
            ax.axvspan(n1, n2, color="0.8", label=leg("band_1p"))
            ax.axvspan(3 * n1, 3 * n2, color="0.55", label=leg("band_3p"))
            ax.axvline(ref["f1_Hz"][0], color="k", lw=2, label=("$f_1$ (" + leg("reference") + ")"))
            if mine:
                ax.axvline(mine["f1_Hz"][0], color="C3", ls="--", lw=1.5, label=("$f_1$ (" + leg("yours") + ")"))
            lo, hi = ref["window_lo_Hz"][0], ref["window_hi_Hz"][0]
            ax.set(xlabel=axl("frequency"), yticks=[],
                   title="First tower frequency %.3g Hz; soft-stiff window %s"
                   % (ref["f1_Hz"][0], "%.3g-%.3g Hz" % (lo, hi) if lo < hi else "none (1P reaches 3P)"))
            ax.set_xlim(0, 1.2 * max(3 * n2, ref["f1_Hz"][0]))
            ax.legend(fontsize=8, loc="upper right")
            out.append(("frequency", c["name"], fig))
        elif f == "euler_buckling":
            P = lambda d: None if d is None else d["utilization"][0] * d["P_cr_N"][0]  # noqa: E731
            fig = _values("Tower as a column: axial load against the Euler load (utilization "
                          "%.3f)" % ref["utilization"][0],
                          [("Axial force", "N",
                            [("axial load", P(ref), P(mine)),
                             ("Euler load P_cr", _v(ref, "P_cr_N"), _v(mine, "P_cr_N"))])],
                          figsize=(5.5, 3.5))
            out.append(("column", c["name"], fig))
    fig = _cost_figure(cases, res)
    if fig is not None:
        out.append(fig)
    return out


def _cost_figure(cases, res):
    """UNGRADED cost readout (courseware.cost): tower mass sum(rho pi D t l) and cost f 2.9 m
    from the sized walls (reference and yours) and from the published walls of the
    shell_buckling case.  Nominal steel 7850 kg/m^3 (the 5-MW's data use 8500 to include
    paint, bolts and flanges)."""
    idx = {c["function"]: i for i, c in enumerate(cases)}
    if "wall_thickness" not in idx:
        return None
    i = idx["wall_thickness"]
    inp, ref, mine = cases[i]["inputs"], cases[i]["outputs"], _student(res, i)
    D, lseg = inp["D_m"], inp["l_seg_m"]
    r_ = cw_cost.tower_cost(D, ref["t_m"], lseg, 7850.0)
    y_ = None if mine is None else cw_cost.tower_cost(D, mine["t_m"], lseg, 7850.0)
    mass = [("sized walls", r_["mass_kg"], None if y_ is None else y_["mass_kg"])]
    cost = [("sized walls", r_["cost"], None if y_ is None else y_["cost"])]
    if "shell_buckling" in idx:
        pb = cases[idx["shell_buckling"]]["inputs"]
        if len(pb["t_m"]) == len(D):
            p_ = cw_cost.tower_cost(pb["D_m"], pb["t_m"], pb["l_seg_m"], 7850.0)
            mass.append(("published walls", p_["mass_kg"], None, "given"))
            cost.append(("published walls", p_["cost"], None, "given"))
    fig = _values("Not graded: what your tower costs (course cost model, 2023 USD)",
                  [("Tower steel mass", "kg", mass), ("Tower cost, f x 2.9 USD/kg", "USD", cost)],
                  figsize=(8.5, 3.6))
    return ("cost", cases[i]["name"], fig)
