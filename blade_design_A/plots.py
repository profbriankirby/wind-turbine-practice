"""
plots_blade_design_A.py -- figures of the Blade design A practice page: the student's results against the
reference, for the visible cases.  Each figure carries the id of its entry in
page_blade_design_A.md (glauert_curves, blade_geometry, chord_loading, manwell_chord); the page prints the
spec's title, and
"look for" text under it, and the build checks that the ids match the spec.

  1. Optimum induction a and inflow angle phi vs local speed ratio: reference curves of the
     Glauert optimum (curves.json) and the student's values at the case's lambda_r.
  2. Chord and twist along the blade for each visible design_geometry case: reference
     (expected outputs) and the student's.
  3. Chord loading for each design_geometry case: the optimum chord makes
         Q = c B C_L,d lambda lambda_r / R,     lambda_r = lambda r / R
     nearly uniform along the blade.  From the design equation
         c B C_L,d = 8 pi r F a sin^2(phi) / ((1 - a) cos(phi)),
     and for large lambda_r (a -> 1/3, phi -> 2 / (3 lambda_r), F = 1) Q -> 16 pi / 9
     (Manwell et al., Wind Energy Explained, sec. 3.10); Q falls below that near the root
     (wake rotation: a, phi of the Glauert optimum at small lambda_r) and at the tip
     (Prandtl's F).  Theory curves from the Glauert optimum (curves.json) with F and with
     F = 1; reference and student points at the case's sections (capped sections fall
     below the curve: their chord was cut).
  4. Chord against Manwell's closed form for each design_geometry case: the optimum rotor
     with wake rotation and without tip loss (Manwell et al., Wind Energy Explained,
     sec. 3.10)
         phi_M = (2/3) atan(1 / lambda_r),   c_M = 8 pi r (1 - cos phi_M) / (B C_L,d)
     equals the Glauert-optimum chord with F = 1 exactly (checked to 1e-12 for
     lambda_r = 0.1 ... 10), so the ratio c / c_M of a correct design is Prandtl's F at
     each section (cap / c_M where the chord cap acts).
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def plots(cases, res, curves):
    """List of (figure id from page_blade_design_A.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        if c["function"] == "glauert_optimum":
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
            lam = np.asarray(c["inputs"]["lam_r"])
            if curves:
                L = np.asarray(curves["lam_r"])
                ax[0].plot(L, curves["a"], "k-", lw=1.2, label=(leg("reference") + " (Glauert optimum)"))
                ax[1].plot(L, np.degrees(curves["phi_rad"]), "k-", lw=1.2, label=leg("reference"))
            if mine:
                ax[0].plot(lam, mine["a"], "o", color="C3", label=leg("yours"))
                ax[1].plot(lam, np.degrees(np.asarray(mine["phi_rad"], float)), "o",
                           color="C3", label=(leg("yours") + " (converted to deg)"))
            ax[0].axhline(1 / 3, color="0.6", ls=":", lw=0.8)
            ax[0].axhline(1 / 4, color="0.6", ls=":", lw=0.8)
            ax[0].set(xlabel=axl("local_tsr"), ylabel=axl("axial_induction"),
                      title="$a \\to 1/3$ as $\\lambda_r$ grows (dotted: 1/4 and 1/3)")
            ax[1].set(xlabel=axl("local_tsr"),
                      ylabel=axl("inflow"),
                      title="$\\phi$ falls with $\\lambda_r$ (plotted in degrees)")
            for a in ax:
                a.grid(alpha=0.3)
                a.legend(fontsize=8)
            out.append(("glauert_curves", c["name"], fig))
        elif c["function"] == "design_geometry":
            r = np.asarray(c["inputs"]["r"])
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
            ax[0].plot(r, c["outputs"]["chord_m"], "k-", lw=1.2, label=leg("reference"))
            ax[1].plot(r, c["outputs"]["twist_deg"], "k-", lw=1.2, label=leg("reference"))
            if mine:
                ax[0].plot(r, mine["chord_m"], "o", color="C3", label=leg("yours"))
                ax[1].plot(r, mine["twist_deg"], "o", color="C3", label=leg("yours"))
            if c["inputs"].get("cap"):
                ax[0].axhline(c["inputs"]["cap"], color="0.6", ls=":", lw=0.8,
                              label=leg("chord_cap"))
            ax[0].set(xlabel=axl("radius"), ylabel=axl("chord"), ylim=(0, None),
                      title="chord: largest inboard, tip loss shrinks it at the tip")
            ax[1].set(xlabel=axl("radius"), ylabel=axl("twist"),
                      title="twist $\\theta = \\phi - \\alpha_\\mathrm{d}$")
            for a in ax:
                a.grid(alpha=0.3)
                a.legend(fontsize=8)
            fig.suptitle(c["description"], fontsize=9)
            out.append(("blade_geometry", c["name"], fig))
            out.append(("chord_loading", c["name"], chord_loading(c, mine, curves)))
            out.append(("manwell_chord", c["name"], manwell_chord(c, mine)))
    return out


def chord_loading(c, mine, curves):
    """Figure 3 (module header): Q = c B C_L,d lambda lambda_r / R against r/R."""
    i = c["inputs"]
    lam, R, B = i["TSR"], i["R"], i["B"]
    r = np.asarray(i["r"], float)
    cl = np.asarray(i["cl_d"], float)

    def Q(chord):
        return np.asarray(chord, float) * B * cl * lam * (lam * r / R) / R
    fig, ax = plt.subplots(figsize=(8.5, 4.0))
    if curves:                                   # theory: Glauert optimum, with and without F
        L = np.asarray(curves["lam_r"])
        rr = np.linspace(r[0], R * 0.999, 300)
        lr = lam * rr / R
        a = np.interp(lr, L, curves["a"])
        phi = np.interp(lr, L, curves["phi_rad"])
        F = 2 / np.pi * np.arccos(np.exp(-B / 2 * (R - rr) / (rr * np.sin(phi))))
        q1 = 8 * np.pi * rr * a * np.sin(phi) ** 2 / ((1 - a) * np.cos(phi)) * lam * lr / R
        ax.plot(rr / R, q1, "--", color="0.55", lw=1.2, label="optimum without tip loss ($F = 1$)")
        ax.plot(rr / R, F * q1, "k-", lw=1.2, label="optimum with Prandtl tip loss $F$")
    ax.plot(r / R, Q(c["outputs"]["chord_m"]), "s", color="k", mfc="none", ms=6,
            label=(leg("reference") + " at the case's sections"))
    if mine:
        ax.plot(r / R, Q(mine["chord_m"]), "o", color="C3", ms=5, label=leg("yours"))
    ax.axhline(16 * np.pi / 9, color="C0", ls=":", lw=1.2, label="$16\\pi/9$ (large $\\lambda_r$, no tip loss)")
    ax.set(xlabel=axl("r_over_R"), ylabel=axl("chord_loading"), xlim=(0, 1),
           ylim=(0, 6.5))
    ax.set_title("Chord loading: nearly uniform along the blade, except at the root (wake "
                 "rotation)\nand the tip (tip loss)" + ("; capped sections fall below"
                                                         if i.get("cap") else ""), fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="lower center")
    fig.suptitle(c["description"], fontsize=9, y=0.995)
    fig.subplots_adjust(top=0.80)
    return fig


def manwell_chord(c, mine):
    """Figure 4 (module header): chord against Manwell's closed form, and the ratio c / c_M
    against Prandtl's F."""
    i = c["inputs"]
    lam, R, B = i["TSR"], i["R"], i["B"]
    r = np.asarray(i["r"], float)
    cl = np.asarray(i["cl_d"], float)
    phi_m = 2.0 / 3.0 * np.arctan(1.0 / (lam * r / R))          # rad
    c_m = 8 * np.pi * r * (1 - np.cos(phi_m)) / (B * cl)        # m
    F = 2 / np.pi * np.arccos(np.exp(-B / 2 * (R - r) / (r * np.sin(phi_m))))
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.9))
    ax[0].plot(r / R, c_m, "--", color="0.45", lw=1.4, label="Manwell closed form (no tip loss)")
    ax[0].plot(r / R, c["outputs"]["chord_m"], "k-", lw=1.2, label=(leg("reference") + " (with $F$)"))
    if mine:
        ax[0].plot(r / R, mine["chord_m"], "o", color="C3", ms=5, label=leg("yours"))
    if i.get("cap"):
        ax[0].axhline(i["cap"], color="0.6", ls=":", lw=1, label=leg("chord_cap"))
    ax[0].set(xlabel=axl("r_over_R"), ylabel=axl("chord"), xlim=(0, 1), ylim=(0, None))
    ax[0].set_title("Chord: on Manwell's curve inboard, below it at the tip", fontsize=10)
    ax[1].plot(r / R, F, "k-", lw=1.2, label="Prandtl tip-loss factor $F$")
    ax[1].plot(r / R, np.asarray(c["outputs"]["chord_m"]) / c_m, "s", color="k", mfc="none",
               ms=6, label=(leg("reference") + " / Manwell"))
    if mine:
        ax[1].plot(r / R, np.asarray(mine["chord_m"], float) / c_m, "o", color="C3", ms=5,
                   label=(leg("yours") + " / Manwell"))
    ax[1].set(xlabel=axl("r_over_R"), ylabel=axl("chord_ratio"), xlim=(0, 1), ylim=(0, 1.15))
    ax[1].set_title("Ratio to Manwell = $F$ (cap / $c_\\mathrm{Manwell}$ where capped)", fontsize=10)
    for a in ax:
        a.grid(alpha=0.3)
        a.legend(fontsize=8, loc="lower left")
    fig.suptitle(c["description"], fontsize=9, y=0.995)
    fig.subplots_adjust(top=0.84, wspace=0.25)
    return fig
