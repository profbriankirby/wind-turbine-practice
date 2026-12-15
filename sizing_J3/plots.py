"""
plots.py -- figures of the Sizing J practice pages (all three versions): the student's blade
structure and pitch-bearing functions against the reference, for the visible cases.  Each
figure carries the id of its entry in page.md (moment, caps, deflection, stiffness,
clearance, inertia, ring, actuator); the build checks the ids.

  1. moment      the flapwise moment along the span
  2. caps        the cap thickness for strength, fatigue and the larger, along the span
  3. deflection  the tip deflection (bar)
  4. stiffness   the stiffness factor and the deflection it gives against the allowance
  5. clearance   a side view: tower, downward blade tip, clearance
  6. inertia     the integrand m (r_hub + s)^2 along the blade and the total J
  7. ring        C_a, P_a, L10 and the life ratio (bars relative to the reference)
  8. actuator    friction and inertia parts of the actuator torque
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


def plots(cases, res, curves):
    """List of (figure id from page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "flap_moment":
            x = [inp["r_hub_m"]] + list(inp["r_m"])
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(x, ref["M_Nm"], "k-", lw=1.5, label="reference")
            if mine:
                ax.plot(x, mine["M_Nm"], "--", color="C3", lw=1.3, label="yours")
            ax.set(xlabel="radius (m)", ylabel="flapwise moment (N m)",
                   title="Flapwise bending moment along the blade")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("moment", c["name"], fig))
        elif f == "cap_thickness":
            n = np.arange(len(inp["h_m"]))
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(n, 1e3 * np.asarray(ref["t_ult_m"], float), "k--", label="ultimate, reference")
            ax.plot(n, 1e3 * np.asarray(ref["t_fat_m"], float), "k:", label="fatigue, reference")
            ax.plot(n, 1e3 * np.asarray(ref["t_m"], float), "k-", lw=1.8, label="cap, reference")
            if mine:
                ax.plot(n, 1e3 * np.asarray(mine["t_m"], float), "o", color="C3", mfc="none",
                        label="cap, yours")
            ax.set(xlabel="station (root to tip)", ylabel="cap thickness (mm)",
                   title="Spar caps for strength and fatigue")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("caps", c["name"], fig))
        elif f == "tip_deflection":
            fig, ax = plt.subplots(figsize=(5, 3.4))
            _bars(ax, ["tip deflection"], ref["delta_m"], mine["delta_m"] if mine else None, "m")
            ax.set_title("Tip deflection under the design moment", fontsize=10)
            out.append(("deflection", c["name"], fig))
        elif f == "stiffness_factor":
            fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
            _bars(ax[0], ["k"], ref["k"], mine["k"] if mine else None, "factor on the caps")
            _bars(ax[1], ["deflection"], ref["delta_m"], mine["delta_m"] if mine else None, "m")
            ax[1].axhline(inp["delta_allow_m"], color="k", ls="--", lw=0.8)
            fig.suptitle("Caps thickened until the tip deflection fits the allowance (dashed)",
                         fontsize=10)
            out.append(("stiffness", c["name"], fig))
        elif f == "tip_clearance":
            fig, ax = plt.subplots(figsize=(6, 4.2))
            z, D = np.asarray(inp["tower_z"], float), np.asarray(inp["tower_D"], float)
            ax.fill_betweenx(z, -D / 2, D / 2, color="0.85", label="tower")
            ax.plot([-inp["overhang_m"], ref["x_tip_m"][0]], [inp["z_hub_m"], ref["z_tip_m"][0]],
                    "k-", lw=2, label="blade (reference)")
            if mine:
                ax.plot([-inp["overhang_m"], mine["x_tip_m"][0]],
                        [inp["z_hub_m"], mine["z_tip_m"][0]], "--", color="C3", lw=1.5,
                        label="blade (yours)")
            ax.set(xlabel="x, downwind (m)", ylabel="height (m)",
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
            ax[0].set(xlabel="distance from the blade root (m)",
                      ylabel="m rho^2 (kg m)", title="Where the inertia comes from")
            ax[0].grid(alpha=0.3)
            r1, m1 = _rel(ref, mine, ["J_blades_kg_m2", "J_kg_m2"])
            _bars(ax[1], ["blades", "rotor + hub + gen."], r1, m1, "J / reference")
            ax[1].set_ylim(0, 1.4)
            out.append(("inertia", c["name"], fig))
        elif f == "ring_life":
            fig, ax = plt.subplots(figsize=(8, 3.4))
            r1, m1 = _rel(ref, mine, ["C_a_N", "P_a_N", "L10_Mrev", "life_ratio"])
            _bars(ax, ["C_a", "P_a", "L10", "life ratio"], r1, m1, "yours / reference")
            ax.set_ylim(0, 1.6)
            ax.set_title("%s pitch ring: life ratio %.2f (reference)"
                         % (inp["kind"], ref["life_ratio"][0]), fontsize=10)
            out.append(("ring", c["name"], fig))
        elif f == "actuator_torque":
            fig, ax = plt.subplots(figsize=(6, 3.4))
            r1, m1 = _rel(ref, mine, ["T_f_Nm", "T_act_Nm"])
            _bars(ax, ["friction T_f", "actuator T_act"], r1, m1, "yours / reference")
            ax.set_ylim(0, 1.6)
            ax.set_title("Pitch actuator torque %.3g N m (reference)" % ref["T_act_Nm"][0],
                         fontsize=10)
            out.append(("actuator", c["name"], fig))
    return out
