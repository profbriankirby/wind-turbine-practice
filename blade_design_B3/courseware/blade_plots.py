"""
courseware.blade_plots -- figures of the blade design B pages (B1, B2): the student's blade as
the BEM sees it.  Each figure carries the id of its entry in the assignment's page_<folder>.md
(cp_tsr, blade_shape, angle_of_attack); the page prints page.md's title and "look for"
text, and the build checks that the ids match.

  1. cp_tsr          Cp against tip-speed ratio: the student's blade, the optimum blade's
                     curve (reference.json "curve"; the shape of the optimum blade itself is
                     not published), the student's stated design TSR.
  2. blade_shape     chord and twist along the blade, colored by airfoil stretch, with the
                     rules' chord limits.
  3. angle_of_attack angle of attack along the blade at the stated design TSR, with each
                     section's best lift-to-drag angle (maximum CL/CD of its polar at its own
                     Reynolds number) -- the angle the optimum blade is designed for.
  4. wireframe       the student's blade in 3-D, to scale, from four directions
                     (taero.geometry.wireframe via bemlib; airfoil outlines from cfg
                     "airfoil_coords"; pitch axis at 25 % chord, straight blade).

Inputs: details {"evaluation": blade_eval.evaluate output or None, "violations": [...]},
        reference (public part of reference.json), cfg {"design": spec, "checks": [...]}.
Outputs: list of (figure id, label, matplotlib figure).  No figure when the file broke a rule.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl


def _stretches(names):
    """(start, stop, name) of each run of one airfoil along the blade."""
    out, s = [], 0
    for j in range(1, len(names) + 1):
        if j == len(names) or names[j] != names[s]:
            out.append((s, j, names[s]))
            s = j
    return out


def plots(details, reference, cfg, design=None):
    """List of (figure id from page_<folder>.md, label, figure) (module header).  design: the student's
    blade dict (for the airfoil names)."""
    ev = details.get("evaluation")
    if not ev:
        return []
    spec = cfg["design"]
    out = []
    names = list(design["airfoil"]) if design else [""] * len(ev["r_m"])
    airfoils = list(spec["rules"]["airfoils"])
    color = {n: "C%d" % i for i, n in enumerate(airfoils)}
    r = np.asarray(ev["r_m"])
    R = spec["R_m"]

    # 1. Cp - TSR
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    cur = reference.get("curve")
    if cur:
        ax.plot(cur["tsr"], cur["cp"], "--", color="0.45", lw=1.4,
                label="optimum blade (peak %.3f)" % reference["ref_peak_cp"])
    ax.plot(ev["tsr"], ev["cp"], "-", color="C3", lw=2, label="your blade (peak %.3f at "
            "TSR %.2f)" % (ev["peak_cp"], ev["tsr_peak"]))
    tsr_d = design["design_TSR"] if design else None
    if tsr_d is not None:
        ax.plot([tsr_d], [ev["cp_design"]], "o", color="C3", ms=8, mfc="white", mew=2,
                label="your stated design $\\lambda$ = %.2f ($C_P$ = %.3f)" % (tsr_d, ev["cp_design"]))
    ax.axhline(16 / 27, color="0.7", ls=":", lw=1)
    ax.text(ev["tsr"][0], 16 / 27, " Betz limit 16/27", va="bottom", fontsize=8,
            color="0.4")
    ax.set(xlabel=axl("tsr"),
           ylabel=axl("cp"),
           title="Power coefficient at $U$ = %.2f m/s (steady BEM, tip loss, polars at "
                 "own Re)" % spec["U_m_s"])
    ax.set_ylim(0, 0.62)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="lower center")
    out.append(("cp_tsr", "", fig))

    # 2. chord and twist along the blade, by airfoil
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    c, tw = np.asarray(ev["chord_m"]), np.asarray(ev["twist_deg"])
    for s, e, n in _stretches(names):
        lab = n or None
        ax[0].plot(r[s:e] / R, c[s:e], "o-", color=color.get(n, "C3"), ms=4, label=lab)
        ax[1].plot(r[s:e] / R, tw[s:e], "o-", color=color.get(n, "C3"), ms=4, label=lab)
    lo, hi = spec["rules"]["chord_m"]
    ax[0].axhline(hi, color="0.6", ls=":", lw=1, label="chord limit %.2f m" % hi)
    ax[0].axhline(lo, color="0.6", ls=":", lw=1)
    ax[0].set(xlabel=axl("r_over_R"), ylabel=axl("chord"),
              title="chord: falls toward the tip within each airfoil")
    ax[0].set_ylim(bottom=0)
    ax[1].axhline(0, color="0.7", lw=0.8)
    ax[1].set(xlabel=axl("r_over_R"), ylabel=axl("twist"),
              title="twist: large at the root, small at the tip")
    for a in ax:
        a.set_xlim(0, 1)
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    fig.suptitle("Your blade ($R$ = %.2f m, hub $r$ = %.2f m, %d sections); colors: airfoil"
                 % (R, spec["r_hub_m"], r.size), fontsize=9)
    out.append(("blade_shape", "", fig))

    # 3. angle of attack at the design TSR against the best L/D angle
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    al, best = np.asarray(ev["alpha_deg"]), np.asarray(ev["alpha_best_deg"])
    for s, e, n in _stretches(names):
        ax.plot(r[s:e] / R, al[s:e], "o-", color=color.get(n, "C3"), ms=4,
                label="your $\\alpha$ (%s)" % n if n else "your $\\alpha$")
        ax.plot(r[s:e] / R, best[s:e], "--", color=color.get(n, "C3"), lw=1.2,
                label="best L/D angle (%s)" % n if n else "best L/D angle")
    ax.set(xlabel=axl("r_over_R"), ylabel=axl("aoa"), xlim=(0, 1),
           title="Angle of attack at your design $\\lambda$ = %.2f vs each airfoil's best "
                 "lift-to-drag angle" % (design["design_TSR"] if design else np.nan))
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, ncol=2, loc="best")
    out.append(("angle_of_attack", "", fig))

    # 4. wireframe of the blade, to scale
    if design and cfg.get("airfoil_coords"):
        from bemlib.blade3d import blade_surface
        from bemlib.wireframe import wireframe_figure
        surf = blade_surface(design["r_m"], design["chord_m"], design["twist_deg"],
                             names, cfg["airfoil_coords"], pitch_axis=0.25)
        fig = wireframe_figure(surf, title="Your blade, to scale ($R$ = %.2f m, %d sections, "
                               "design TSR %.2f)" % (R, r.size, design["design_TSR"]),
                               palette=[color[n] for n in dict.fromkeys(names)])
        out.append(("wireframe", "", fig))
    return out
