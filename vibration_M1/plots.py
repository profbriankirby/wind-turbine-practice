"""
plots_vibration_M.py -- figures of the Vibration M practice pages (all three versions): the
student's beam finite elements against the reference, for the visible cases.  Each figure
carries the id of its entry in 1_edit/14_M_vibration_page.md (eb, timo, assembly,
cantilever, tower); the build checks the ids.

  1. eb          the Euler-Bernoulli element's stiffness and mass on each degree of freedom
  2. timo        the Timoshenko element's stiffness and mass on each degree of freedom
  3. assembly    the assembled stiffness matrix as an image: the overlapping blocks
  4. cantilever  the uniform cantilever's frequencies against the exact solution
  5. tower       the tower's frequencies, against sizing L's Rayleigh estimate and the
                 tower without its rotor and nacelle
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


def _diag(d, key):
    """The diagonal of a 4x4 output (None when you have no result)."""
    return None if d is None else np.diag(np.asarray(d[key], float)).tolist()


def _element_groups(ref, mine):
    """Panels of an element's diagonal: stiffness and mass on deflections and rotations."""
    kr, mr = _diag(ref, "K"), _diag(ref, "M")
    km, mm = _diag(mine, "K"), _diag(mine, "M")

    def items(vals, mv, idx):
        return [(lab, vals[j], None if mv is None else mv[j]) for j, lab in idx]
    T, R = ((0, "w1"), (2, "w2")), ((1, "theta1"), (3, "theta2"))
    return [("Stiffness on the deflections", "N/m", items(kr, km, T)),
            ("Stiffness on the rotations", "N m/rad", items(kr, km, R)),
            ("Mass on the deflections", "kg", items(mr, mm, T)),
            ("Rotary inertia on the rotations", "kg m^2", items(mr, mm, R))]


def plots(cases, res, curves):
    """List of (figure id from 14_M_vibration_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "eb_element":
            fig = _values("Euler-Bernoulli element, $L$ = %.3g m ($EI$ = %.3g N$\\cdot$m$^2$, $m$ = %.4g kg/m): "
                          "the diagonal of $\\mathbf{K}$ and $\\mathbf{M}$" % (inp["L_m"], inp["EI_Nm2"], inp["m_kg_m"]),
                          _element_groups(ref, mine), figsize=(12.5, 3.6))
            out.append(("eb", c["name"], fig))
        elif f == "timoshenko_element":
            fig = _values("Timoshenko element, $L$ = %.3g m ($\\kappa G A$ = %.3g N): the diagonal of $\\mathbf{K}$ and $\\mathbf{M}$"
                          % (inp["L_m"], inp["kGA_N"]), _element_groups(ref, mine),
                          figsize=(12.5, 3.6))
            out.append(("timo", c["name"], fig))
        elif f == "assemble":
            K = np.asarray(ref["K"], float)
            top = np.log10(np.abs(K).max())
            fig, axs = plt.subplots(1, 2, figsize=(10, 4.2))
            for ax, mat, ttl in ((axs[0], K, "reference K"),
                                 (axs[1], None if mine is None else np.asarray(mine["K"], float),
                                  "your K")):
                if mat is None:
                    ax.text(0.5, 0.5, "no result", ha="center", va="center")
                    ax.set_axis_off()
                    continue
                with np.errstate(divide="ignore"):
                    img = np.log10(np.abs(mat))
                im = ax.imshow(np.where(np.isfinite(img), img, np.nan), cmap="Greys",
                               vmin=top - 4, vmax=top)
                for e in range(len(inp["K_elements"])):          # the element blocks
                    ax.add_patch(plt.Rectangle((2 * e - 0.5, 2 * e - 0.5), 4, 4, fill=False,
                                               ec="C0", lw=1.3))
                n = mat.shape[0]
                ax.set(title="%s (%d$\\times$%d)" % (ttl, n, n), xticks=range(n), yticks=range(n))
                fig.colorbar(im, ax=ax, fraction=0.046, label=axl("stiffness_log"))
            fig.suptitle("Assembly: each element's $4 \\times 4$ block (blue) overlaps its neighbor's on "
                         "their shared node", fontsize=10)
            fig.tight_layout()
            out.append(("assembly", c["name"], fig))
        elif f == "natural_modes":
            fe = ref["f_Hz"]
            fm = None if mine is None else mine["f_Hz"]
            if c["inputs"]["fixed_dofs"] == [0, 1] and len(curves.get("f_exact", [])) >= len(fe):
                items = []
                for k in range(len(fe)):
                    items.append(("mode %d exact" % (k + 1), curves["f_exact"][k], None, "given"))
                    items.append(("mode %d FE" % (k + 1), fe[k], None if fm is None else fm[k]))
                title = ("Uniform cantilever, %d elements: the finite elements' frequencies against "
                         "the exact ones ($\\beta_n L$ = 1.875, 4.694, 7.855, 10.996)"
                         % (len(inp["K"]) // 2 - 1))
            else:
                items = [("mode %d" % (k + 1), fe[k], None if fm is None else fm[k])
                         for k in range(len(fe))]
                title = "Natural frequencies"
            out.append(("cantilever", c["name"],
                        _values(title, [("Natural frequencies", "Hz", items)], figsize=(11, 3.8))))
        elif f == "tower_modes":
            fr = ref["f_Hz"]
            fm = None if mine is None else mine["f_Hz"]
            g1 = [("f1, finite elements", fr[0], None if fm is None else fm[0]),
                  ("f1, Rayleigh (sizing L)", curves["f_rayleigh"], None, "given"),
                  ("f1 without the RNA", curves["f_bare"][0], None, "given")]
            g2 = [("f%d" % (k + 1), fr[k], None if fm is None else fm[k])
                  for k in range(1, len(fr))]
            fig = _values("The %s's tower (%.1f m) with its rotor and nacelle (%.4g kg): natural "
                          "frequencies" % (curves["turbine_name"], curves["H"], curves["M_top"]),
                          [("First mode", "Hz", g1), ("Higher modes", "Hz", g2)],
                          figsize=(10.5, 3.8))
            out.append(("tower", c["name"], fig))
    return out
