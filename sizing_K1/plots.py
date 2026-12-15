"""
plots.py -- figures of the Sizing K practice pages (all three versions): the student's shaft,
bearing and drivetrain functions against the reference, for the visible cases.  Each figure
carries the id of its entry in page.md (stresses, check, diameter, hub, bearings, gear,
generator, brake); the build checks the ids.

  1. stresses   bending, torsion, axial and von Mises stress (bars, MPa)
  2. check      the static use and 1 / n_f against 1, and the endurance limit
  3. diameter   static use and fatigue demand against the diameter, the sized diameters
  4. hub        the bending moment at the front bearing per wind bin, and the weight's alone
  5. bearings   equivalent loads and required ratings, relative to the reference
  6. gear       ratio, stages and generator torque, relative to the reference
  7. generator  the air-gap radius and the published machine's shear stress
  8. brake      the stopping time and heat, relative to the reference
Inputs: the visible cases, the grading results, curves.json.  Packages: numpy, matplotlib.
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
    ax.legend(fontsize=8)


def _rel(ref, mine, keys):
    r = np.array([ref[k][0] for k in keys], float)
    m = None if mine is None else np.array([mine[k][0] for k in keys], float) / r
    return np.ones_like(r), m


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
    """List of (figure id from page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "shaft_stresses":
            keys = ["sigma_b_Pa", "tau_Pa", "sigma_a_Pa", "von_mises_Pa"]
            fig, ax = plt.subplots(figsize=(7, 3.4))
            _bars(ax, ["bending", "torsion", "axial", "von Mises"], [ref[k][0] / 1e6 for k in keys],
                  [mine[k][0] / 1e6 for k in keys] if mine else None, "stress (MPa)")
            ax.set_title("Stresses in the shaft under the design loads (d = %.3g m)" % inp["d_m"], fontsize=10)
            out.append(("stresses", c["name"], fig))
        elif f == "shaft_check":
            fig, ax = plt.subplots(figsize=(7, 3.4))
            _bars(ax, ["static use", "1 / n_f"], [ref["static_use"][0], 1 / ref["n_f"][0]],
                  [mine["static_use"][0], 1 / mine["n_f"][0]] if mine else None, "demand / capacity")
            ax.axhline(1.0, color="k", ls="--", lw=0.8)
            ax.set_title("Shaft of %.3g m: passes where the bars stay below 1 (S_e %.0f MPa)"
                         % (inp["d_m"], ref["S_e_Pa"][0] / 1e6), fontsize=10)
            out.append(("check", c["name"], fig))
        elif f == "shaft_diameter":
            d0 = ref["d_m"][0]
            dd = np.linspace(0.6 * d0, 1.5 * d0, 120)
            use, nf = np.array([_check(inp, d) for d in dd]).T
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(dd, use, "k-", label="static use")
            ax.plot(dd, inp["n_f_req"] / nf, "k--", label="n_f,req / n_f")
            ax.axhline(1.0, color="0.5", lw=0.8)
            for key, ls in (("d_static_m", ":"), ("d_fatigue_m", "-.")):
                ax.axvline(ref[key][0], color="k", ls=ls, lw=0.8)
            if mine:
                ax.axvline(mine["d_m"][0], color="C3", lw=1.5, label="your d")
            ax.set(xlabel="outer diameter (m)", ylabel="demand / capacity", ylim=(0, 3),
                   title="The smallest diameter that passes both checks: %.3f m (%s)"
                   % (d0, "fatigue" if ref["d_fatigue_m"][0] >= ref["d_static_m"][0] else "static"))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("diameter", c["name"], fig))
        elif f == "hub_moment":
            n = np.arange(len(inp["M_tilt_Nm"]))
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(n, ref["M_bend_Nm"], "k-o", ms=4, label="weight + hub moments (reference)")
            ax.axhline(inp["W_N"] * inp["L1_m"], color="0.5", ls="--", label="weight alone, W L1")
            if mine:
                ax.plot(n, mine["M_bend_Nm"], "o", color="C3", mfc="none", label="yours")
            ax.set(xlabel="wind bin (low to high)", ylabel="moment (N m)",
                   title="Bending moment at the front bearing (design %.3g N m)" % ref["M_design_Nm"][0])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("hub", c["name"], fig))
        elif f == "bearing_ratings":
            fig, ax = plt.subplots(figsize=(8, 3.4))
            keys = ["P_front_N", "P_rear_N", "revolutions", "C_front_N", "C_rear_N"]
            r1, m1 = _rel(ref, mine, keys)
            _bars(ax, ["P front", "P rear", "revolutions", "C front", "C rear"], r1, m1, "yours / reference")
            ax.set_ylim(0, 1.6)
            ax.set_title("Required ratings: front %.3g N, rear %.3g N (reference)"
                         % (ref["C_front_N"][0], ref["C_rear_N"][0]), fontsize=10)
            out.append(("bearings", c["name"], fig))
        elif f == "gear_stages":
            fig, ax = plt.subplots(figsize=(7, 3.4))
            r1, m1 = _rel(ref, mine, ["G", "stages", "T_gen_Nm"])
            _bars(ax, ["ratio G", "stages", "generator torque"], r1, m1, "yours / reference")
            ax.set_ylim(0, 1.6)
            ax.set_title("G = %.1f in %d stage(s); the generator sees %.3g N m"
                         % (ref["G"][0], ref["stages"][0], ref["T_gen_Nm"][0]), fontsize=10)
            out.append(("gear", c["name"], fig))
        elif f == "generator_size":
            fig, ax = plt.subplots(figsize=(7, 3.4))
            r1, m1 = _rel(ref, mine, ["r_m", "L_m", "D2L_m3", "sigma_pub_Pa"])
            _bars(ax, ["radius", "length", "D^2 L", "published sigma"], r1, m1, "yours / reference")
            ax.set_ylim(0, 1.6)
            ax.set_title("Air-gap radius %.3g m; published machine at %.1f kPa"
                         % (ref["r_m"][0], ref["sigma_pub_Pa"][0] / 1e3), fontsize=10)
            out.append(("generator", c["name"], fig))
        elif f == "brake_stop":
            fig, ax = plt.subplots(figsize=(7, 3.4))
            r1, m1 = _rel(ref, mine, ["t_stop_s", "E_J", "brake_over_rated"])
            _bars(ax, ["stop time", "heat", "T_b / Q_rated"], r1, m1, "yours / reference")
            ax.set_ylim(0, 2.2)
            ax.set_title("The brake alone: %.3g s, %.3g J; T_b = %.2f x rated"
                         % (ref["t_stop_s"][0], ref["E_J"][0], ref["brake_over_rated"][0]), fontsize=10)
            out.append(("brake", c["name"], fig))
    return out
