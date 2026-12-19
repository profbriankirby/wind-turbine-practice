"""
plots_vibration_N.py -- figures of the Vibration N practice pages (all three versions): the
student's blade sections and blade modes against the reference, for the visible cases.  Each
figure carries the id of its entry in 1_edit/15_N_vibration_page.md (section, props, modes,
shape); the build checks the ids.

  1. section  the wall of the section (shell and webs) with the tension center, and its mass,
              stiffness and torsion stiffness against the reference
  2. props    mass and stiffness along the blade: the simple formulas against the full
              multi-cell analysis of turbine_dynamics (reference curves)
  3. modes    the blade's flap and edge frequencies against the reference (and the published
              or the exact values)
  4. shape    the first flap mode at the stations and its ElastoDyn polynomial
Real values (Hz, N m^2, kg/m ...), not ratios.  Inputs: the visible cases, the grading
results, curves.json.  Packages: numpy, matplotlib.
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


def _wall(ax, inp, ref, mine):
    """The section's wall: shell thin, webs thick, the tension center marked."""
    x1, x2 = np.asarray(inp["x1_m"]), np.asarray(inp["x2_m"])
    for i, j, w in zip(inp["i"], inp["j"], inp["web"]):
        ax.plot([x2[i], x2[j]], [x1[i], x1[j]], "k-", lw=2.2 if w else 1.0)
    ax.plot(ref["center_m"][1], ref["center_m"][0], "k+", ms=12, mew=2, label="tension center, " + leg("reference"))
    if mine is not None:
        ax.plot(mine["center_m"][1], mine["center_m"][0], "o", color="C3", mfc="none", ms=10,
                label="tension center, " + leg("yours"))
    ax.set_aspect("equal")
    ax.set(xlabel=axl("chordwise_x2"), ylabel=axl("flapwise_x1"))
    ax.legend(fontsize=7, loc="lower right")
    ax.grid(alpha=0.3)


def plots(cases, res, curves):
    """List of (figure id from 15_N_vibration_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "section_properties":
            fig = plt.figure(figsize=(13, 4.2))
            ax = fig.add_axes([0.05, 0.15, 0.3, 0.75])
            _wall(ax, inp, ref, mine)
            ax.set_title("The wall: shell (thin) and shear webs (thick)", fontsize=9)
            groups = [("Mass per length $m$", "kg/m", [("mass", ref["m_kg_m"], _mine(mine, "m_kg_m"))]),
                      ("Bending stiffness $EI$", "N m^2",
                       [("flap", ref["EI_flap_Nm2"], _mine(mine, "EI_flap_Nm2")),
                        ("edge", ref["EI_edge_Nm2"], _mine(mine, "EI_edge_Nm2"))]),
                      ("Torsion stiffness $GJ$", "N m^2", [("torsion", ref["GJ_Nm2"], _mine(mine, "GJ_Nm2"))])]
            for k, (pt, u, items) in enumerate(groups):
                a = fig.add_axes([0.42 + k * 0.2, 0.2, 0.15, 0.68])
                _panel(a, pt, u, items)
                if k == 0:
                    a.legend(fontsize=7, loc="lower left")
            fig.suptitle(c["name"].split(": ", 1)[-1], fontsize=10)
            out.append(("section", c["name"], fig))
        elif f == "blade_modes":
            uniform = inp["m_kg_m"][0] == inp["m_kg_m"][-1]
            ff, fe = ref["f_flap_Hz"], ref["f_edge_Hz"]
            if uniform and curves.get("f_uniform_exact"):
                g = [("flap %d" % (k + 1), ff[k], _mine(mine, "f_flap_Hz", k)) for k in range(len(ff))]
                g += [("exact %d" % (k + 1), curves["f_uniform_exact"][k], None, "given")
                      for k in range(len(ff))]
                fig = _values("Uniform beam as long as the blade: finite-element flap frequencies "
                              "against the exact cantilever", [("Flap", "Hz", g)], figsize=(11, 3.8))
            else:
                gf = [("flap %d" % (k + 1), ff[k], _mine(mine, "f_flap_Hz", k)) for k in range(len(ff))]
                ge = [("edge %d" % (k + 1), fe[k], _mine(mine, "f_edge_Hz", k)) for k in range(len(fe))]
                gm = [("blade mass", ref["mass_kg"], _mine(mine, "mass_kg"))]
                fig = _values("The %s's blade, clamped at the root, not rotating (published: %s)"
                              % (curves["turbine_name"], curves["f_published"]),
                              [("Flap", "Hz", gf), ("Edge", "Hz", ge), ("Mass", "kg", gm)],
                              figsize=(12.5, 3.8))
            out.append(("modes", c["name"], fig))
            if not uniform and curves.get("r"):
                r = np.asarray(curves["r"])
                fig, axs = plt.subplots(1, 3, figsize=(13, 3.8))
                axs[0].plot(r, curves["m"], "k-")
                axs[0].set(xlabel=axl("root_distance"), ylabel=axl("mass_per_length"))
                axs[1].semilogy(r, curves["EI_flap"], "k-", label="flap, simple formulas")
                axs[1].semilogy(r, curves["EI_flap_full"], "k:", lw=2, label="flap, full analysis")
                axs[1].semilogy(r, curves["EI_edge"], "C0-", label="edge, simple formulas")
                axs[1].semilogy(r, curves["EI_edge_full"], "C0:", lw=2, label="edge, full analysis")
                axs[1].set(xlabel=axl("root_distance"), ylabel=axl("bending_stiffness"))
                axs[2].semilogy(r, curves["GJ"], "k-", label="Bredt-Batho, outer cell")
                axs[2].semilogy(r, curves["GJ_full"], "k:", lw=2, label="full, with the webs' cells")
                axs[2].set(xlabel=axl("root_distance"), ylabel=axl("torsion_stiffness"))
                for a in axs:
                    a.grid(alpha=0.3, which="both")
                for a in axs[1:]:
                    a.legend(fontsize=7)
                fig.suptitle("Along the %s's blade (%s): the simple thin-wall formulas against "
                             "the full multi-cell analysis" % (curves["turbine_name"], curves["layup"]),
                             fontsize=10)
                fig.tight_layout()
                out.append(("props", c["name"], fig))
        elif f == "mode_shape_poly":
            x = np.asarray(inp["x"])
            phi = np.asarray(inp["phi"]) / inp["phi"][int(np.argmax(x))]
            xx = np.linspace(0, 1, 200)
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(x, phi, "ko", ms=4, label="mode at the stations")
            ax.plot(xx, sum(cc * xx**(k + 2) for k, cc in enumerate(ref["coeffs"])), "k-",
                    label="polynomial, " + leg("reference"))
            if mine is not None:
                ax.plot(xx, sum(cc * xx**(k + 2) for k, cc in enumerate(mine["coeffs"])), "--",
                        color="C3", label="polynomial, " + leg("yours"))
            ax.set(xlabel=axl("span_ratio"), ylabel=axl("mode_shape"))
            ax.set_title("ElastoDyn's mode shape: $\\phi(x) = \\sum_{k=2}^{6} c_k x^k$, "
                         "$\\sum c_k = 1$", fontsize=10)
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("shape", c["name"], fig))
    return out
