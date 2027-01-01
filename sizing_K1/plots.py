"""
plots_sizing_K.py -- figures of the Sizing K practice pages (all three versions): the student's shaft,
bearing and drivetrain functions against the reference, for the visible cases.  Each figure
carries the id of its entry in page_sizing_K.md (stresses, check, diameter, hub, bearings, gear,
generator, brake); the build checks the ids.

  1. stresses   bending, torsion, axial and von Mises stress (bars, MPa)
  2. check      von Mises stress against S_y / gamma_m, the endurance limit, n_f (MPa, -)
  3. diameter   von Mises stress and n_f against the diameter, the sized diameters
  4. hub        the bending moment at the front bearing per wind bin, and the weight's alone
  5. bearings   equivalent loads and required ratings (N), the revolutions
  6. gear       ratio, stages and generator torque (real values)
  7. generator  air-gap radius and length against the published machine, D^2 L, sigma
  8. brake      stopping time (s), heat (J), the brake and rated torques (N m)
  9. cost       UNGRADED: main shaft (your diameter), gearbox, generator and brake costs
                from the course cost model (courseware.cost)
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


def _check(inp, d):
    """Static use and n_f of the case's shaft at diameter d (the reference equations)."""
    c4, c2 = 1 - inp["k"]**4, 1 - inp["k"]**2
    sb = lambda M: 32 * M / (np.pi * d**3 * c4)               # noqa: E731
    tq = lambda Q: 16 * Q / (np.pi * d**3 * c4)               # noqa: E731
    sa = 4 * inp["F_design_N"] / (np.pi * d**2 * c2)
    vm = np.sqrt((sb(inp["M_design_Nm"]) + sa)**2 + 3 * tq(inp["Q_design_Nm"])**2)
    S_e = 4.51 * (inp["S_ut_Pa"] / 1e6)**-0.265 * inp["k_b"] * 0.5 * inp["S_ut_Pa"]
    s_a = np.sqrt((inp["K_f"] * sb(inp["M_alt_Nm"]))**2 + 3 * (inp["K_fs"] * tq(inp["Q_alt_Nm"]))**2)
    s_m = np.sqrt((4 * inp["F_mean_N"] / (np.pi * d**2 * c2))**2 + 3 * tq(inp["Q_mean_Nm"])**2)
    return vm / (inp["S_y_Pa"] / inp["gamma_m"]), 1 / (s_a / S_e + s_m / inp["S_ut_Pa"])


def plots(cases, res, curves):
    """List of (figure id from page_sizing_K.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "shaft_stresses":
            keys = ["sigma_b_Pa", "tau_Pa", "sigma_a_Pa", "von_mises_Pa"]
            fig, ax = plt.subplots(figsize=(7, 3.4))
            _bars(ax, ["bending", "torsion", "axial", "von Mises"], [ref[k][0] / 1e6 for k in keys],
                  [mine[k][0] / 1e6 for k in keys] if mine else None, axl("stress"))
            ax.set_title("Stresses in the shaft under the design loads (d = %.3g m)" % inp["d_m"], fontsize=10)
            out.append(("stresses", c["name"], fig))
        elif f == "shaft_check":
            allow = inp["S_y_Pa"] / inp["gamma_m"]
            vm = lambda d: None if d is None else d["static_use"][0] * allow      # noqa: E731
            fig = _values("Shaft of %.3g m under the design loads" % inp["d_m"],
                          [("Static: von Mises stress", "Pa",
                            [("von Mises", vm(ref), vm(mine)),
                             ("$S_y/\\gamma_m$", allow, None, "limit")]),
                           ("Fatigue: endurance limit", "Pa",
                            [("S_e (Marin)", _v(ref, "S_e_Pa"), _v(mine, "S_e_Pa")),
                             ("$0.5\\,S_{ut}$", 0.5 * inp["S_ut_Pa"], None, "limit")]),
                           ("Fatigue safety factor (DE-Goodman)", "",
                            [("n_f", _v(ref, "n_f"), _v(mine, "n_f")),
                             ("fails below", 1.0, None, "limit")])])
            out.append(("check", c["name"], fig))
        elif f == "shaft_diameter":
            d0 = ref["d_m"][0]
            dd = np.linspace(0.6 * d0, 1.5 * d0, 120)
            use, nf = np.array([_check(inp, d) for d in dd]).T
            allow = inp["S_y_Pa"] / inp["gamma_m"]
            fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
            ax[0].plot(dd, use * allow / 1e6, "k-", label="von Mises, design loads")
            ax[0].axhline(allow / 1e6, color="k", ls="--", lw=0.9,
                          label="allowable $S_y/\\gamma_m$ = %.0f MPa" % (allow / 1e6))
            ax[0].set(xlabel=axl("diameter"), ylabel=axl("stress"),
                      ylim=(0, 3 * allow / 1e6), title="Static: stress falls as $1/d^3$")
            ax[1].plot(dd, nf, "k-", label="$n_f$ (DE-Goodman)")
            ax[1].axhline(inp["n_f_req"], color="k", ls="--", lw=0.9,
                          label="required $n_f$ = %.3g" % inp["n_f_req"])
            ax[1].set(xlabel=axl("diameter"), ylabel=axl("safety_factor"),
                      ylim=(0, 3 * inp["n_f_req"]), title="Fatigue: $n_f$ grows as $d^3$")
            for a in ax:
                for key, ls in (("d_static_m", ":"), ("d_fatigue_m", "-.")):
                    a.axvline(ref[key][0], color="0.4", ls=ls, lw=0.8)
                if mine:
                    a.axvline(mine["d_m"][0], color="C3", lw=1.5, label="your $d$")
                a.grid(alpha=0.3)
                a.legend(fontsize=7)
            fig.suptitle("The smallest diameter that passes both checks: %.3f m (%s governs; "
                         "dotted: static, dash-dot: fatigue)"
                         % (d0, "fatigue" if ref["d_fatigue_m"][0] >= ref["d_static_m"][0]
                            else "static"), fontsize=10)
            fig.tight_layout()
            out.append(("diameter", c["name"], fig))
        elif f == "hub_moment":
            n = np.arange(len(inp["M_tilt_Nm"]))
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(n, ref["M_bend_Nm"], "k-o", ms=4, label=("weight + hub moments (" + leg("reference") + ")"))
            ax.axhline(inp["W_N"] * inp["L1_m"], color="0.5", ls="--", label="weight alone, $m_{rotor} g L_1$")
            if mine:
                ax.plot(n, mine["M_bend_Nm"], "o", color="C3", mfc="none", label=leg("yours"))
            ax.set(xlabel=axl("wind_bin"), ylabel=axl("moment"),
                   title="Bending moment at the front bearing (design %.3g N$\\cdot$m)" % ref["M_design_Nm"][0])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("hub", c["name"], fig))
        elif f == "bearing_ratings":
            fig = _values("Main bearings: equivalent loads and the ratings they require",
                          [("Equivalent load P and required rating C", "N",
                            [("P front", _v(ref, "P_front_N"), _v(mine, "P_front_N")),
                             ("P rear", _v(ref, "P_rear_N"), _v(mine, "P_rear_N")),
                             ("C front", _v(ref, "C_front_N"), _v(mine, "C_front_N")),
                             ("C rear", _v(ref, "C_rear_N"), _v(mine, "C_rear_N"))]),
                           ("Shaft revolutions in the life", "rev",
                            [("revolutions", _v(ref, "revolutions"), _v(mine, "revolutions"))])],
                          figsize=(9.5, 3.5))
            out.append(("bearings", c["name"], fig))
        elif f == "gear_stages":
            fig = _values("Gearbox from %.4g rpm (rotor) to %.4g rpm (generator); rotor torque "
                          "%.3g N m" % (inp["n_rotor_rpm"], inp["n_gen_rpm"], inp["Q_rotor_Nm"]),
                          [("Gear ratio G", "", [("G", _v(ref, "G"), _v(mine, "G"))]),
                           ("Stages of at most %.0f" % inp["g_max"], "",
                            [("stages", _v(ref, "stages"), _v(mine, "stages"))]),
                           ("Generator torque Q / G", "N m",
                            [("generator", _v(ref, "T_gen_Nm"), _v(mine, "T_gen_Nm"))])])
            out.append(("gear", c["name"], fig))
        elif f == "generator_size":
            fig = _values("Generator for %.3g N m at %.3g kPa air-gap shear stress"
                          % (inp["T_Nm"], inp["sigma_Pa"] / 1e3),
                          [("Air-gap radius and length", "m",
                            [("r", _v(ref, "r_m"), _v(mine, "r_m")),
                             ("L", _v(ref, "L_m"), _v(mine, "L_m")),
                             ("r published", inp["r_pub_m"], None, "given"),
                             ("L published", inp["L_pub_m"], None, "given")]),
                           ("Rotor volume D^2 L", "m^3",
                            [("D^2 L", _v(ref, "D2L_m3"), _v(mine, "D2L_m3"))]),
                           ("Air-gap shear stress", "Pa",
                            [("published machine", _v(ref, "sigma_pub_Pa"), _v(mine, "sigma_pub_Pa")),
                             ("assumed", inp["sigma_Pa"], None, "limit")])],
                          figsize=(10.5, 3.5))
            out.append(("generator", c["name"], fig))
        elif f == "brake_stop":
            fig = _values("The brake alone, from %.3g rad/s (rotor inertia %.3g kg m^2)"
                          % (inp["Omega0_rad_s"], inp["J_kg_m2"]),
                          [("Stopping time", "s", [("t_stop", _v(ref, "t_stop_s"), _v(mine, "t_stop_s"))]),
                           ("Heat in the brake", "J", [("1/2 J Omega^2", _v(ref, "E_J"), _v(mine, "E_J"))]),
                           ("Brake and rated torque", "N m",
                            [("brake T_b", inp["T_brake_Nm"], None, "given"),
                             ("rated Q", inp["Q_rated_Nm"], None, "given")]),
                           ("$T_b/Q_\\mathrm{rated}$", "", [("ratio", _v(ref, "brake_over_rated"),
                                                   _v(mine, "brake_over_rated"))])])
            out.append(("brake", c["name"], fig))
    fig = _cost_figure(cases, res)
    if fig is not None:
        out.append(fig)
    return out


def _cost_figure(cases, res):
    """UNGRADED cost readout (courseware.cost): the main shaft from the sized diameter
    (reference and yours) over the bearing span L1 + L2, and the gearbox (by rated torque),
    generator (by rating) and brake (by torque) from the course cost model."""
    idx = {c["function"]: i for i, c in enumerate(cases)}
    if "shaft_diameter" not in idx or "gear_stages" not in idx:
        return None
    i = idx["shaft_diameter"]
    ref, mine = cases[i]["outputs"], _student(res, i)
    L = sum(cases[idx[f]]["inputs"][k] for f, k in (("hub_moment", "L1_m"),
                                                    ("bearing_ratings", "L2_m")) if f in idx)
    gi = idx["gear_stages"]
    g_in, g_ref, g_mine = cases[gi]["inputs"], cases[gi]["outputs"], _student(res, gi)
    Q = float(g_in["Q_rotor_Nm"])
    P_kW = Q * float(g_in["n_rotor_rpm"]) * np.pi / 30.0 / 1e3      # rated power ~ Q Omega
    sh_r = cw_cost.shaft_cost(ref["d_m"][0], L)
    sh_y = None if mine is None else cw_cost.shaft_cost(mine["d_m"][0], L)
    gb_r = cw_cost.gearbox_cost(Q, g_ref["G"][0])
    gb_y = None if g_mine is None else cw_cost.gearbox_cost(Q, g_mine["G"][0])
    items = [("main shaft", sh_r["cost"], None if sh_y is None else sh_y["cost"]),
             ("gearbox", gb_r, gb_y)]
    if P_kW >= cw_cost.MW_RANGE_KW:              # the regressions are for megawatt machines
        items += [("generator (by rating)", cw_cost.generator_cost(P_kW)["cost"], None, "given"),
                  ("brake", cw_cost.brake_cost(Q)["cost"], None, "given")]
        note = ""
    else:
        note = "\n(%.2g kW: the MW-scale generator and brake regressions are omitted)" % P_kW
    fig = _values("Not graded: what your drivetrain costs, course cost model, 2023 USD" + note,
                  [("Shaft (L1 + L2 = %.3g m), gearbox from your gear stages%s"
                    % (L, ", generator, brake" if len(items) > 2 else ""), "USD", items)],
                  figsize=(8.5, 3.8))
    return ("cost", cases[i]["name"], fig)
