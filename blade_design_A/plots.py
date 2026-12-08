"""
plots.py -- figures of the Blade design A practice page: the student's results against the
reference, for the visible cases.  Each figure carries the id of its entry in
practice_spec.md (glauert_curves, blade_geometry); the page prints the spec's title, and
"look for" text under it, and the build checks that the ids match the spec.

  1. Optimum induction a and inflow angle phi vs local speed ratio: reference curves of the
     Glauert optimum (curves.json) and the student's values at the case's lambda_r.
  2. Chord and twist along the blade for each visible design_geometry case: reference
     (expected outputs) and the student's.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def plots(cases, res, curves):
    """List of (figure id from practice_spec.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        if c["function"] == "glauert_optimum":
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
            lam = np.asarray(c["inputs"]["lam_r"])
            if curves:
                L = np.asarray(curves["lam_r"])
                ax[0].plot(L, curves["a"], "k-", lw=1.2, label="reference (Glauert optimum)")
                ax[1].plot(L, np.degrees(curves["phi_rad"]), "k-", lw=1.2, label="reference")
            if mine:
                ax[0].plot(lam, mine["a"], "o", color="C3", label="yours")
                ax[1].plot(lam, np.degrees(np.asarray(mine["phi_rad"], float)), "o",
                           color="C3", label="yours (converted to deg)")
            ax[0].axhline(1 / 3, color="0.6", ls=":", lw=0.8)
            ax[0].axhline(1 / 4, color="0.6", ls=":", lw=0.8)
            ax[0].set(xlabel="local speed ratio lambda_r (-)", ylabel="axial induction a (-)",
                      title="a -> 1/3 as lambda_r grows (dotted: 1/4 and 1/3)")
            ax[1].set(xlabel="local speed ratio lambda_r (-)",
                      ylabel="inflow angle phi (deg)",
                      title="phi falls with lambda_r (plotted in degrees)")
            for a in ax:
                a.grid(alpha=0.3)
                a.legend(fontsize=8)
            out.append(("glauert_curves", c["name"], fig))
        elif c["function"] == "design_geometry":
            r = np.asarray(c["inputs"]["r"])
            fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
            ax[0].plot(r, c["outputs"]["chord_m"], "k-", lw=1.2, label="reference")
            ax[1].plot(r, c["outputs"]["twist_deg"], "k-", lw=1.2, label="reference")
            if mine:
                ax[0].plot(r, mine["chord_m"], "o", color="C3", label="yours")
                ax[1].plot(r, mine["twist_deg"], "o", color="C3", label="yours")
            if c["inputs"].get("cap"):
                ax[0].axhline(c["inputs"]["cap"], color="0.6", ls=":", lw=0.8,
                              label="chord cap")
            ax[0].set(xlabel="radius r (m)", ylabel="chord (m)",
                      title="chord: largest inboard, tip loss shrinks it at the tip")
            ax[1].set(xlabel="radius r (m)", ylabel="twist (deg)",
                      title="twist = phi - alpha_d")
            for a in ax:
                a.grid(alpha=0.3)
                a.legend(fontsize=8)
            fig.suptitle(c["description"], fontsize=9)
            out.append(("blade_geometry", c["name"], fig))
    return out
