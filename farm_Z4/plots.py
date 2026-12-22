"""
plots_farm_Z.py -- figures of the Farm Z practice pages (all four versions): the student's
steering functions against the reference, for the visible cases.  Each figure carries the id of
its entry in 1_edit/26_Z_farm_page.md (deflect, profile, factors, derate, flow, refine, loads);
the build checks the ids.

  1. deflect   wake-center position against distance (Jimenez cases and the BP 2016 axis case)
  2. profile   the deficit across the Gaussian wake at 7 D, with the wake center marked
  3. factors   cos^p and cos^q against the yaw offset
  4. derate    power and thrust ratios against the pitch offset
  5. flow      the row with each turbine's yaw drawn and its power, reference beside yours
  6. refine    the optimizer's offsets and the farm power before and after
  7. loads     1P amplitude and half-ranges of the flap moment against the yaw offset
Real values.  Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _a(x):
    return np.asarray(x, dtype=float)


def _rotor(ax, x, y, theta, gamma, D, color="k"):
    """A rotor drawn as a line across the wind, turned by its yaw offset (top view)."""
    t = np.radians(theta)
    e = np.array([-np.sin(t), -np.cos(t)])                    # downwind
    n = np.array([e[1], -e[0]])                               # to the right looking downwind
    g = np.radians(gamma)
    a = np.cos(g) * n - np.sin(g) * e                         # the rotor plane's direction, turned by gamma
    ax.plot([x - a[0] * D / 2, x + a[0] * D / 2], [y - a[1] * D / 2, y + a[1] * D / 2], "-", color=color, lw=2.5)


def _flow_map(ax, inp, P, title, vmin, vmax):
    x, y, D = _a(inp["x_m"]), _a(inp["y_m"]), float(inp["D_m"])
    sc = ax.scatter(x, y, c=P, cmap="viridis", vmin=vmin, vmax=vmax, s=90, edgecolor="k", lw=0.4, zorder=3)
    for xi, yi, gi in zip(x, y, inp["gamma_deg"]):
        _rotor(ax, xi, yi, inp["theta_deg"], gi, D)
    for xi, yi, gi, pi in zip(x, y, inp["gamma_deg"], P):
        ax.annotate("%+.0f$^\\circ$, %.0f kW" % (gi, pi), (xi, yi), xytext=(8, 6), textcoords="offset points",
                    fontsize=8)
    pad = 1.2 * D
    ax.set(xlabel="east $x$ [m]", ylabel="north $y$ [m]", aspect="equal", title=title,
           xlim=(x.min() - pad, x.max() + 2.5 * pad), ylim=(y.min() - pad, y.max() + pad))
    ax.grid(alpha=0.3)
    t = np.radians(inp["theta_deg"])
    c = np.array([0.1, 0.12])
    e = 0.07 * np.array([-np.sin(t), -np.cos(t)])
    ax.annotate("", xy=c + e, xytext=c - e, xycoords="axes fraction", textcoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", lw=2, color="C3"))
    return sc


def plots(cases, res, curves):
    """List of (figure id from 26_Z_farm_page.md, case name, matplotlib figure)."""
    out = []
    D = float(curves["D_m"])
    defl = [(i, c) for i, c in enumerate(cases) if c["function"] in ("jimenez_deflection", "bp2016_wake")
            and "across" not in c["name"]]
    if defl:
        fig, ax = plt.subplots(figsize=(8, 4.6))
        for k, (i, c) in enumerate(defl):
            inp, ref, mine = c["inputs"], c["outputs"], _student(res, i)
            x = _a(inp["x_m"]) / D
            lab = ("Jimenez, %+.0f deg" % inp["gamma_deg"]) if c["function"] == "jimenez_deflection" \
                else "Bastankhah and Porte-Agel 2016, %+.0f deg" % inp["gamma_deg"]
            ax.plot(x, _a(ref["delta_m"]) / D, "-", color="C%d" % k, lw=1.6, label=lab + " (reference)")
            if mine is not None:
                ax.plot(x, _a(mine["delta_m"]) / D, "o", color="C%d" % k, mfc="none", ms=5, label=lab + " (yours)")
        ax.axhline(0, color="0.5", lw=0.8)
        ax.set(xlabel="distance downstream $x/D$", ylabel="wake-center position $\\delta/D$",
               title="A yawed rotor pushes its wake aside (positive offset: to the right)")
        ax.legend(fontsize=8, ncol=2)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        out.append(("deflect", defl[0][1]["name"], fig))
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "bp2016_wake" and "across" in c["name"]:
            s = _a(inp["s_m"]) / D
            fig, ax = plt.subplots(figsize=(8, 4.2))
            ax.plot(s, _a(ref["deficit"]), "k-", lw=1.6, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(s, _a(mine["deficit"]), "o", color="C3", mfc="none", ms=5, label=leg("yours"))
            dl = float(ref["delta_m"][0]) / D
            ax.axvline(dl, color="C0", ls="--", lw=1, label="wake center, %.2f D" % dl)
            ax.axvline(0, color="0.5", lw=0.8)
            ax.set(xlabel="distance to the right of the turbine's axis $s/D$", ylabel="velocity deficit $\\delta_u$",
                   ylim=(0, None), title="Across the Gaussian wake at %.0f D (offset %+.0f deg, near wake ends at %.1f D)"
                   % (inp["x_m"][0] / D, inp["gamma_deg"], ref["x0_m"] / D))
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("profile", c["name"], fig))
        elif f == "yawed_factors":
            gm = _a(inp["gamma_deg"])
            fig, ax = plt.subplots(figsize=(7.5, 4.2))
            for key, col, lab in (("f_P", "k", "power $\\cos^{%g}\\gamma$" % inp["p"]),
                                  ("f_T", "C0", "thrust coefficient $\\cos^{%g}\\gamma$" % inp["q"])):
                ax.plot(gm, ref[key], "-", color=col, lw=1.6, label=lab)
                if mine is not None:
                    ax.plot(gm, mine[key], "o", color=col, mfc="none", ms=6)
            ax.set(xlabel="yaw offset $\\gamma$ [deg]", ylabel="factor", ylim=(0, 1.05),
                   title="What a yawed turbine gives up (circles: yours)")
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("factors", c["name"], fig))
        elif f == "derate_ratios":
            db = _a(inp["dbeta_deg"])
            fig, ax = plt.subplots(figsize=(7.5, 4.2))
            ax.plot(db, ref["r_P"], "k-", lw=1.6, label="power ratio $r_P$")
            ax.plot(db, ref["r_T"], "-", color="C0", lw=1.6, label="thrust ratio $r_T$")
            if mine is not None:
                ax.plot(db, mine["r_P"], "o", color="k", mfc="none", ms=6)
                ax.plot(db, mine["r_T"], "o", color="C0", mfc="none", ms=6)
            ax.set(xlabel="pitch offset toward feather $\\Delta\\beta$ [deg]", ylabel="ratio", ylim=(0, 1.05),
                   title="Derating at $\\lambda^*$ = %.2g, $\\beta_0$ = %.1f deg: thrust falls before power"
                   % (ref["lambda_star"], ref["beta0_deg"]))
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("derate", c["name"], fig))
        elif f == "steered_flow":
            P = _a(ref["P_kW"])
            vals = [P] + ([_a(mine["P_kW"])] if mine is not None else [])
            vmin, vmax = 0.0, max(float(v.max()) for v in vals)
            fig, axs = plt.subplots(1, 2, figsize=(13, 5))
            sc = _flow_map(axs[0], inp, P, "Reference: %.0f kW in all" % ref["P_farm_kW"], vmin, vmax)
            if mine is not None:
                _flow_map(axs[1], inp, _a(mine["P_kW"]), "Yours: %.0f kW" % mine["P_farm_kW"], vmin, vmax)
            else:
                axs[1].axis("off")
                axs[1].text(0.5, 0.5, "your function did not pass this case", ha="center", va="center",
                            transform=axs[1].transAxes)
            fig.colorbar(sc, ax=list(axs), label="power $P$ [kW]", shrink=0.85)
            fig.suptitle("%s wakes, %s, wind %.0f m/s from %.0f deg (bars: rotors turned by their yaw)"
                         % (inp["model"], inp["superposition"], inp["U_m_s"], inp["theta_deg"]), fontsize=10)
            out.append(("flow", c["name"], fig))
        elif f == "serial_refine":
            n = len(ref["offsets_deg"])
            k = np.arange(1, n + 1)
            fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
            axs[0].bar(k, ref["offsets_deg"], 0.55, color="0.7", label=leg("reference_answer"))
            if mine is not None:
                axs[0].plot(k, mine["offsets_deg"], "o", color="C3", mfc="none", ms=9, label=leg("yours"))
            axs[0].axhline(0, color="k", lw=0.8)
            axs[0].set_xticks(k)
            axs[0].set(xlabel="turbine in the row (1 = upwind)",
                       ylabel="%s offset [deg]" % ("yaw" if inp["kind"] == "yaw" else "pitch"),
                       title="Best %s offsets" % inp["kind"])
            axs[0].legend(fontsize=8)
            axs[0].grid(alpha=0.3, axis="y")
            v = [ref["P0_kW"], ref["P_kW"]]
            axs[1].bar([0, 1], v, 0.55, color=["0.85", "0.55"])
            for q_, vv in enumerate(v):
                axs[1].text(q_, vv / 2, "%.0f kW" % vv, ha="center", va="center", fontsize=9)
            if mine is not None:
                axs[1].plot([0, 1], [mine["P0_kW"], mine["P_kW"]], "o", color="C3", mfc="none", ms=9)
            axs[1].set_xticks([0, 1], ["no offsets", "best offsets"])
            axs[1].set(ylabel="power of the row $P$ [kW]", ylim=(0, 1.15 * max(v)),
                       title="Gain %+.2f %% (circles: yours)" % (100 * ref["gain"]))
            axs[1].grid(alpha=0.3, axis="y")
            fig.tight_layout()
            out.append(("refine", c["name"], fig))
        elif f == "flap_load_analysis":
            gm = _a(curves["qs_yaw"])
            fig, ax = plt.subplots(figsize=(8, 4.6))
            for key, sty, lab in (("amp_1P_MNm", "k-o", "1P amplitude"),
                                  ("half_range_MNm", "C0--", "half the range per revolution"),
                                  ("half_range_no1P_MNm", "C3:", "half the range with the 1P part removed")):
                ax.plot(gm, ref[key], sty, ms=4, lw=1.5, label=lab)
                if mine is not None:
                    ax.plot(gm, mine[key], "o", color="C2", mfc="none", ms=7)
            ax.set(xlabel="yaw offset $\\gamma$ [deg]", ylabel="flap moment swing [MN$\\cdot$m]", ylim=(0, None),
                   title="%s at 8 m/s, shear 0.2: the offset's sign decides the load (green circles: yours)"
                   % curves["load_turbine"])
            ax.legend(fontsize=8)
            ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("loads", c["name"], fig))
    return out
