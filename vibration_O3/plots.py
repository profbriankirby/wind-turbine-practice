"""
plots_vibration_O.py -- figures of the Vibration O practice pages (all three versions): the
student's support-structure functions against the reference, for the visible cases.  Each
figure carries the id of its entry in 1_edit/16_O_vibration_page.md (frame, rna, springs,
modes, window, sensitivity); the build checks the ids.

  1. frame        the 12x12 element matrices as maps (reference and the difference of yours)
  2. rna          the RNA's 6x6 mass matrix about the tower top as a map, and its entries
  3. springs      the footing's springs against the reference, with the surface footing
  4. modes        the lowest frequencies by kind; the version's fore-aft mode shapes; the
                  first frequency against the soil's stiffness (curves.json)
  5. window       the 1P and blade-passing bands, the margin, and f1
  6. sensitivity  the elasticities against the reference, and every parameter's (curves.json)
Real values (Hz, N/m, kg ...), not ratios.  Inputs: the visible cases, the grading results,
curves.json.  Packages: numpy, matplotlib.
"""

import textwrap

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, unit_only, legend as leg   # labels from 1_edit/00_axis_labels.yaml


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



def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _mine(d, key, j=None):
    if d is None:
        return None
    v = d[key]
    return v if j is None else v[j]




def _m6(d, i, j):
    """Entry (i, j) of your M6, or None when your function did not run."""
    return None if d is None else d["M6"][i][j]


NICE = {"wall_thickness": "wall thickness", "tower_diameter": "tower diameter",
        "rna_mass": "RNA mass", "soil_shear_modulus": "soil modulus", "steel_modulus": "steel modulus"}

DOF = ["$u_1$", "$u_2$", "$u_3$", "$\\theta_1$", "$\\theta_2$", "$\\theta_3$"]


def _matmap(ax, A, title, labels):
    """A matrix as a map of sign(a) log10(|a|), so entries of very different size show."""
    A = np.asarray(A, float)
    big = np.max(np.abs(A)) if A.size else 1.0
    L = np.where(np.abs(A) > 1e-12 * big, np.sign(A) * (np.log10(np.abs(A) / big + 1e-300) + 13), 0.0)
    im = ax.imshow(L, cmap="RdBu_r", vmin=-13, vmax=13)
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=6)
    ax.set_yticklabels(labels, fontsize=6)
    ax.set_title(title, fontsize=9)
    return im


def plots(cases, res, curves):
    """List of (figure id from 16_O_vibration_page.md, case name, matplotlib figure)."""
    out = []
    lab12 = [s + ("a" if k < 6 else "b") for k, s in enumerate(DOF + DOF)]   # node a, node b
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "frame_element":
            fig, axs = plt.subplots(1, 3, figsize=(13, 4.4))
            im = _matmap(axs[0], ref["K"], "Reference stiffness $K$ (12x12)", lab12)
            _matmap(axs[1], ref["M"], "Reference mass $M$ (12x12)", lab12)
            if mine is not None:
                dK = np.abs(np.asarray(mine["K"]) - np.asarray(ref["K"])) / np.max(np.abs(ref["K"]))
                dM = np.abs(np.asarray(mine["M"]) - np.asarray(ref["M"])) / np.max(np.abs(ref["M"]))
                axs[2].bar([0, 1], [max(dK.max(), 1e-17), max(dM.max(), 1e-17)], color="C3")
                axs[2].set_yscale("log")
                axs[2].set_xticks([0, 1])
                axs[2].set_xticklabels(["$K$", "$M$"])
                axs[2].set_title("Your largest difference from the reference\n(relative to the largest entry)", fontsize=9)
                axs[2].axhline(1e-9, color="k", ls="--", lw=0.9, label="tolerance")
                axs[2].legend(fontsize=7)
            else:
                axs[2].axis("off")
                axs[2].text(0.5, 0.5, "your function did not run", ha="center", transform=axs[2].transAxes)
            cb = fig.colorbar(im, ax=axs[:2], shrink=0.8)
            cb.set_label("sign(entry) x (13 + log$_{10}$ |entry| / largest)", fontsize=8)
            fig.suptitle("Frame element, L = %.3g m: four uncoupled blocks (fore-aft, side-side, axial, torsion)"
                         % inp["L_m"], fontsize=10)
            out.append(("frame", c["name"], fig))
        elif f == "rna_rigid_body":
            M6 = np.asarray(ref["M6"])
            fig = plt.figure(figsize=(13, 4.2))
            ax = fig.add_axes([0.03, 0.12, 0.28, 0.75])
            _matmap(ax, M6, "Reference $M_6$ about the tower top", DOF)
            groups = [("Translations: mass", "kg", [("$M_{11}$", M6[0, 0], _m6(mine, 0, 0))]),
                      ("Coupling", "kg m", [("$M_{15}$ (fore-aft, nod)", M6[0, 4], _m6(mine, 0, 4)),
                                             ("$M_{24}$ (side, roll)", M6[1, 3], _m6(mine, 1, 3))]),
                      ("Rotary inertia about the top", "kg m^2",
                       [("$M_{44}$", M6[3, 3], _m6(mine, 3, 3)),
                        ("$M_{55}$", M6[4, 4], _m6(mine, 4, 4)),
                        ("$J_{22}$", inp["J_c_kgm2"][1][1], None, "given")])]
            for k, (pt, u, items) in enumerate(groups):
                a = fig.add_axes([0.38 + k * 0.215, 0.2, 0.17, 0.66])
                _panel(a, pt, u, items)
            fig.suptitle("RNA, %.4g kg, center of mass at c = (%.3g, %.3g, %.3g) m from the tower top"
                         % (inp["m_kg"], *inp["c_m"]), fontsize=10)
            out.append(("rna", c["name"], fig))
        elif f == "footing_springs":
            G, nu, r0 = inp["G_Pa"], inp["nu"], inp["r0_m"]
            kx0 = 32 * (1 - nu) * G * r0 / (7 - 8 * nu)
            kz0 = 4 * G * r0 / (1 - nu)
            kp0 = 8 * G * r0**3 / (3 * (1 - nu))
            groups = [("Translation springs", "N/m",
                       [("$k_x$", ref["k_x_N_m"], _mine(mine, "k_x_N_m")), ("$k_x$ surface", kx0, None, "given"),
                        ("$k_z$", ref["k_z_N_m"], _mine(mine, "k_z_N_m")), ("$k_z$ surface", kz0, None, "given")]),
                      ("Rotation springs", "N m",
                       [("$k_\\psi$", ref["k_psi_Nm_rad"], _mine(mine, "k_psi_Nm_rad")),
                        ("$k_\\psi$ surface", kp0, None, "given"),
                        ("$k_\\phi$", ref["k_phi_Nm_rad"], _mine(mine, "k_phi_Nm_rad"))])]
            fig = _values("Footing r0 = %.3g m, h = %.3g m, soil G = %.3g MPa, nu = %.2f: the embedded springs "
                          "against the same footing on the surface" % (r0, inp["h_m"], G / 1e6, nu),
                          groups, figsize=(12, 4))
            out.append(("springs", c["name"], fig))
        elif f == "support_modes":
            fr, kinds = ref["f_Hz"], ref["kind"]
            items = [("%s %d" % (kd, k + 1), fr[k], _mine(mine, "f_Hz", k)) for k, kd in enumerate(kinds)]
            low = [it for it in items if it[1] < 3 * fr[0]]
            high = [it for it in items if it[1] >= 3 * fr[0]]
            groups = [("Lowest modes", "Hz", low)] + ([("Higher modes", "Hz", high)] if high else [])
            groups.append(("Tube mass", "kg", [("tube", ref["mass_kg"], _mine(mine, "mass_kg"))]))
            base = "base clamped" if inp["K6_base"] is None else "base on springs"
            fig = _values("Support structure, %s: the lowest %d modes" % (base, len(fr)), groups,
                          figsize=(14, 4))
            out.append(("modes", c["name"], fig))
            own = curves.get("z_nodes") and len(inp["z_m"]) == len(curves["z"]) and \
                abs(inp["t_m"][0] / curves["t"][0] - 1) < 1e-6
            if own and inp["K6_base"] is None:
                fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
                z = np.asarray(curves["z_nodes"])
                for j in range(3):
                    axs[0].plot(np.asarray(curves["u1_shapes"])[:, j], z,
                                label="fore-aft mode %d, %.3g Hz" % (j + 1, curves["f_shapes"][j]))
                axs[0].axvline(0, color="k", lw=0.6)
                axs[0].set(xlabel=axl("fa_shape"), ylabel=axl("height"))
                axs[0].legend(fontsize=7)
                axs[0].set_title("Fore-aft mode shapes, base clamped", fontsize=9)
                G = np.asarray(curves["G_sweep"])
                fs = np.asarray(curves["f_soil"])
                axs[1].semilogx(G, fs[:, 0], "k-", label="first fore-aft")
                axs[1].semilogx(G, fs[:, 1], "C0--", label="first side-side")
                axs[1].axhline(ref["f_fore_aft_Hz"], color="k", ls=":", lw=1, label="fore-aft, base clamped")
                axs[1].axvline(curves["G_soil"], color="0.5", ls="-.", lw=1,
                               label="this case's soil (%s)" % ("the turbine's" if curves["own_soil"] else "illustrative pad"))
                axs[1].set(xlabel=axl("soil_modulus"), ylabel=axl("first_frequency"))
                axs[1].legend(fontsize=7)
                axs[1].set_title("The first frequencies against the soil's stiffness", fontsize=9)
                for a in axs:
                    a.grid(alpha=0.3, which="both")
                fig.suptitle("The %s's support structure (published: %s)" % (curves["turbine_name"], curves["f_published"]),
                             fontsize=10)
                fig.tight_layout()
                out.append(("modes", c["name"] + " (shapes and soil)", fig))
        elif f == "soft_stiff_window":
            b1, bN = ref["f_1P_Hz"], ref["f_NP_Hz"]
            m = inp["margin"]
            fig, ax = plt.subplots(figsize=(11, 3.6))
            for (lo, hi), name, col in ((b1, "1P band", "C0"), (bN, "%dP band" % inp["n_blades"], "C1")):
                ax.axvspan(lo, hi, color=col, alpha=0.35, label=name)
                ax.axvspan(lo * (1 - m), lo, color=col, alpha=0.12)
                ax.axvspan(hi, hi * (1 + m), color=col, alpha=0.12)
            ax.axvline(inp["f1_Hz"], color="k", lw=2, label="first tower frequency $f_1$ = %.3g Hz" % inp["f1_Hz"])
            if mine is not None:
                for (lo, hi), mk in ((mine["f_1P_Hz"], "v"), (mine["f_NP_Hz"], "^")):
                    ax.plot([lo, hi], [0.5, 0.5], mk, color="C3", mfc="none", ms=9)
                ax.plot([], [], "o", color="C3", mfc="none", label="your band edges")
            xs = [b1[0] * (1 - m), bN[1] * (1 + m), inp["f1_Hz"]]
            ax.set_xlim(0, 1.1 * max(xs))
            ax.set_yticks([])
            ax.set(xlabel=axl("frequency"))
            ax.legend(fontsize=7, loc="upper right")
            txt = "reference: %s, clearance %+.1f %%" % (ref["regime"], 100 * ref["clearance"])
            if mine is not None:
                txt += "; yours: %s, %+.1f %%" % (mine["regime"], 100 * mine["clearance"])
            ax.set_title("Rotor %.4g-%.4g rpm, %d blades, margin %.0f %% (light shading): %s"
                         % (inp["n_min_rpm"], inp["n_max_rpm"], inp["n_blades"], 100 * m, txt), fontsize=9)
            fig.tight_layout()
            out.append(("window", c["name"], fig))
        elif f == "frequency_sensitivity":
            groups = [("Elasticity to the %s" % NICE[inp["parameter"]], "",
                       [("fore-aft", ref["S_fore_aft"], _mine(mine, "S_fore_aft")),
                        ("side-side", ref["S_side_side"], _mine(mine, "S_side_side"))])]
            sens = curves.get("sens") or {}
            if sens and inp["case"]["rna"] == {"m_kg": curves["rna_mass"], "c_m": curves["rna_c"],
                                               "J_c_kgm2": inp["case"]["rna"]["J_c_kgm2"]}:
                groups.append(("Every parameter (first fore-aft)", "",
                               [(NICE[p], v[0], None, "given") for p, v in sens.items()]))
            fig = _values("Frequency elasticity S = (df/f)/(dp/p), central differences +/- %.0f %%"
                          % (100 * inp["rel_step"]), groups,
                          figsize=(5 + 2.2 * (len(groups) - 1) * 2, 4))
            out.append(("sensitivity", c["name"], fig))
    return out
