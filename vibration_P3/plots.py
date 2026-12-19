"""
plots_vibration_P.py -- figures of the Vibration P practice pages (all three versions): the
student's rotating-blade functions against the reference, for the visible cases.  Each figure
carries the id of its entry in 1_edit/17_P_vibration_page.md (tension, campbell, shear,
southwell, coleman, crossings); the build checks the ids.

  1. tension    T(r) along the blade, reference line and your stations; the K_g matrix as a
                map and your largest difference
  2. campbell   flap and edge frequencies against rotor speed, reference lines and your points;
                for the version's blade the 1P, 3P, 6P, 9P lines and the operating range
  3. shear      Timoshenko against Euler-Bernoulli for the version's layup blade (tdyn, given)
  4. southwell  f^2 against (n/60)^2 with the fitted lines; f0 and S as values
  5. coleman    the five frequencies against the reference; for the version's rotor the
                fixed-frame frequencies over the speed range with the blade's f and f +/- 1P
  6. crossings  the Campbell table with the harmonic lines, the operating range and the
                crossings (reference crosses, your circles)
Real values (Hz, N, rpm), not ratios.  Inputs: the visible cases, the grading results,
curves.json.  Packages: numpy, matplotlib.
"""

import textwrap

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, unit_only, legend as leg   # labels from 1_edit/00_axis_labels.yaml

_PREFIXED = ("N", "N m", "J", "Pa", "rev", "W")     # units that take k, M, G
_PREFIX = ((1e9, "G"), (1e6, "M"), (1e3, "k"))
CURVE = ["1st flap", "2nd flap", "1st edge", "2nd edge"]


def _scaled(vals, unit):
    """Factor and label so the largest |value| reads below 1000 (SI prefix where usual)."""
    big = max([abs(v) for v in vals if v is not None and np.isfinite(v)] + [0.0])
    if unit in _PREFIXED:
        for f, p in _PREFIX:
            if big >= f:
                return f, p + unit
        return 1.0, unit
    if unit and big >= 1e4:
        n = 3 * int(np.floor(np.log10(big) / 3))
        return 10.0**n, "10^%d %s" % (n, unit)
    return 1.0, unit


def _panel(ax, ptitle, unit, items):
    """One panel of real values.  Item: (label, reference, yours or None) or (label, value,
    None, "given") for a given value (white hatched bar, no red circle)."""
    f, ul = _scaled([it[1] for it in items] + [it[2] for it in items if it[2] is not None], unit)
    x = np.arange(len(items))
    rv = np.array([it[1] for it in items], float) / f
    given = np.array([len(it) == 4 for it in items])
    if (~given).any():
        ax.bar(x[~given], rv[~given], 0.6, color="0.75", label=leg("reference_answer"))
    if given.any():
        ax.bar(x[given], rv[given], 0.6, color="white", edgecolor="0.55", hatch="///",
               label=leg("given"))
    for k, v in enumerate(rv):
        ax.annotate("%.4g" % v, (k, v), xytext=(0, -3 if v >= 0 else 3), textcoords="offset points",
                    ha="center", va="top" if v >= 0 else "bottom", fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.7)
                    if given[k] else None)
    mk = [(k, it[2] / f) for k, it in enumerate(items) if it[2] is not None]
    if mk:
        ax.plot([k for k, _ in mk], [v for _, v in mk], "o", color="C3", mfc="none", ms=9,
                label=leg("yours"))
    ax.set_xlim(-0.75, len(items) - 0.25)
    ax.set_xticks(x)
    ax.set_xticklabels([textwrap.fill(it[0], 11) for it in items], fontsize=8)
    ax.set_ylabel(unit_only(ul))
    ax.set_title(ptitle, fontsize=9)
    ax.axhline(0, color="k", lw=0.6)
    ax.grid(alpha=0.3, axis="y")
    ax.margins(y=0.3)
    ax.legend(fontsize=7, loc="upper right")


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _own_blade(inp, curves):
    """True when the case uses the version's own blade (not a uniform or hidden one)."""
    return (len(inp["r_m"]) == len(curves["r"]) and abs(inp["m_kg_m"][0] / curves["m"][0] - 1) < 1e-6
            and abs(inp["r_hub_m"] - curves["r_hub"]) < 1e-9)


def plots(cases, res, curves):
    """List of (figure id from 17_P_vibration_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "geometric_stiffness":
            fig, axs = plt.subplots(1, 3, figsize=(14, 4.2), gridspec_kw={"width_ratios": [1.5, 1, 0.7]})
            r = np.asarray(inp["r_m"])
            T = np.asarray(ref["T_N"])
            fs, ul = _scaled(list(T), "N")
            axs[0].plot(r, T / fs, "k-", lw=1.5, label=leg("reference_answer"))
            if mine is not None:
                axs[0].plot(r, np.asarray(mine["T_N"]) / fs, "o", color="C3", mfc="none", ms=6, label=leg("yours"))
            axs[0].set(xlabel=axl("root_distance"), ylabel=axl("tension", unit=ul))
            axs[0].set_title("Centrifugal tension: largest at the root, zero at the tip", fontsize=9)
            axs[0].set_ylim(bottom=0)
            axs[0].legend(fontsize=7)
            axs[0].grid(alpha=0.3)
            Kg = np.asarray(ref["Kg"])
            big = np.max(np.abs(Kg))
            im = axs[1].imshow(np.where(np.abs(Kg) > 1e-12 * big, np.sign(Kg) * (np.log10(np.abs(Kg) / big + 1e-300) + 13), 0.0),
                               cmap="RdBu_r", vmin=-13, vmax=13)
            axs[1].set_title("Reference $K_g$ (%d x %d): a banded matrix" % Kg.shape, fontsize=9)
            axs[1].set_xlabel("DOF (w, dw/dr per node, root first)", fontsize=8)
            cb = fig.colorbar(im, ax=axs[1], shrink=0.8)
            cb.set_label("sign x (13 + log$_{10}$ |entry| / largest)", fontsize=7)
            if mine is not None:
                d = np.max(np.abs(np.asarray(mine["Kg"]) - Kg)) / big
                axs[2].bar([0], [max(d, 1e-17)], color="C3")
                axs[2].set_yscale("log")
                axs[2].axhline(1e-8, color="k", ls="--", lw=0.9, label="tolerance")
                axs[2].set_xticks([0])
                axs[2].set_xticklabels(["$K_g$"])
                axs[2].set_title("Your largest difference\n(relative to the largest entry)", fontsize=9)
                axs[2].legend(fontsize=7)
            else:
                axs[2].axis("off")
                axs[2].text(0.5, 0.5, "your function did not run", ha="center", transform=axs[2].transAxes)
            fig.suptitle("Blade %.4g m on hub radius $r_h$ = %.3g m at %.3g rad/s (%.4g rpm): root tension %.4g %s"
                         % (r[-1], inp["r_hub_m"], inp["Omega_rad_s"], inp["Omega_rad_s"] * 60 / (2 * np.pi),
                            T[0] / fs, ul), fontsize=10)
            fig.tight_layout()
            out.append(("tension", c["name"], fig))
        elif f == "blade_campbell":
            rpm = np.asarray(inp["rpm"])
            ff, fe = np.asarray(ref["f_flap_Hz"]), np.asarray(ref["f_edge_Hz"])
            own = _own_blade(inp, curves)
            fig, ax = plt.subplots(figsize=(11, 5))
            for j in range(ff.shape[1]):
                ax.plot(rpm, ff[:, j], "k-", lw=1.4, label="flap (reference)" if j == 0 else None)
                ax.plot(rpm, fe[:, j], "k--", lw=1.4, label="edge (reference)" if j == 0 else None)
            if mine is not None:
                ax.plot(rpm, np.asarray(mine["f_flap_Hz"]), "o", color="C3", mfc="none", ms=6)
                ax.plot(rpm, np.asarray(mine["f_edge_Hz"]), "s", color="C3", mfc="none", ms=6)
                ax.plot([], [], "o", color="C3", mfc="none", label="your flap")
                ax.plot([], [], "s", color="C3", mfc="none", label="your edge")
            top = 1.05 * max(ff.max(), fe.max())
            if own:
                lo, hi = curves["rpm_range"]
                ax.axvspan(lo, hi, color="C2", alpha=0.12, label="operating range")
                for h in curves["harmonics"]:
                    ax.plot(rpm, h * rpm / 60.0, ":", color="0.4", lw=1)
                    if h * rpm[-1] / 60.0 < top:
                        ax.text(rpm[-1], h * rpm[-1] / 60.0, " %dP" % h, fontsize=8, va="center")
                    else:
                        ax.text(top * 60.0 / h, top, "%dP" % h, fontsize=8, ha="center", va="bottom")
            ax.set_ylim(0, top)
            ax.set_xlim(0, rpm[-1] * (1.08 if own else 1.0))
            ax.set(xlabel=axl("rotor_speed"), ylabel=axl("frequency"))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=7, loc="upper left")
            ax.set_title("Campbell diagram of the %s ($r_h$ = %.3g m): flap stiffens with speed, edge barely moves"
                         % ("version's blade" if own else "case's beam", inp["r_hub_m"]), fontsize=9)
            fig.tight_layout()
            out.append(("campbell", c["name"], fig))
            tm = curves.get("timoshenko")
            if own and tm:
                groups = [("First flap", "Hz", [("Euler-Bernoulli", tm["rigid_shear"]["flap"][0], None, "given"),
                                                ("Timoshenko", tm["timoshenko"]["flap"][0], None, "given")]),
                          ("Second flap", "Hz", [("Euler-Bernoulli", tm["rigid_shear"]["flap"][1], None, "given"),
                                                 ("Timoshenko", tm["timoshenko"]["flap"][1], None, "given")]),
                          ("First edge", "Hz", [("Euler-Bernoulli", tm["rigid_shear"]["edge"][0], None, "given"),
                                                ("Timoshenko", tm["timoshenko"]["edge"][0], None, "given")])]
                fig, axs = plt.subplots(1, 3, figsize=(12, 3.8))
                for a, (pt, u, items) in zip(axs, groups):
                    _panel(a, pt, u, items)
                fig.suptitle("Shear deformation, non-rotating %s layup blade (turbine_dynamics' 6x6 sections, "
                             "with and without its shear flexibility)" % curves["turbine_name"], fontsize=10)
                fig.tight_layout()
                out.append(("shear", c["name"] + " (Timoshenko)", fig))
        elif f == "southwell":
            n = np.asarray(inp["rpm"])
            x = (n / 60.0)**2
            y = np.asarray(inp["f_Hz"])**2
            fig, axs = plt.subplots(1, 3, figsize=(13, 4), gridspec_kw={"width_ratios": [1.6, 0.8, 0.8]})
            axs[0].plot(x, y, "ko", ms=5, label="Campbell frequencies (given)")
            xx = np.linspace(0, x.max(), 50)
            axs[0].plot(xx, ref["f0_Hz"]**2 + ref["S"] * xx, "k-", lw=1, label=leg("reference_answer") + " fit")
            if mine is not None:
                axs[0].plot(xx, mine["f0_Hz"]**2 + mine["S"] * xx, "--", color="C3", lw=1.2, label=leg("yours") + " fit")
            axs[0].set(xlabel=axl("speed_sq"), ylabel=axl("freq_sq"))
            axs[0].grid(alpha=0.3)
            axs[0].legend(fontsize=7)
            axs[0].set_title("Southwell form: $f^2$ is a straight line in $(n/60)^2$", fontsize=9)
            _panel(axs[1], "Non-rotating frequency", "Hz", [("$f_0$", ref["f0_Hz"], None if mine is None else mine["f0_Hz"])])
            _panel(axs[2], "Southwell coefficient", "", [("$S$", ref["S"], None if mine is None else mine["S"]),
                                                          ("uniform beam", 1.193, None, "given")])
            fig.suptitle("Southwell fit of one mode over %d rotor speeds" % n.size, fontsize=10)
            fig.tight_layout()
            out.append(("southwell", c["name"], fig))
        elif f == "coleman":
            fr = ref["f_Hz"]
            items = [("mode %d" % (k + 1), fr[k], None if mine is None else mine["f_Hz"][k]) for k in range(len(fr))]
            fig, axs = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1, 1.2]})
            _panel(axs[0], "Fixed-frame frequencies at %.4g rpm" % (inp["Omega_rad_s"] * 60 / (2 * np.pi)), "Hz", items)
            MB = np.asarray(ref["M_B"])
            big = np.max(np.abs(MB))
            labs = ["$q_0$", "$q_c$", "$q_s$", "$\\alpha$", "$\\gamma$"]
            im = axs[1].imshow(np.where(np.abs(MB) > 1e-12 * big, np.sign(MB) * (np.log10(np.abs(MB) / big + 1e-300) + 13), 0.0),
                               cmap="RdBu_r", vmin=-13, vmax=13)
            axs[1].set_xticks(range(5))
            axs[1].set_yticks(range(5))
            axs[1].set_xticklabels(labs)
            axs[1].set_yticklabels(labs)
            axs[1].set_title("Reference $M_B$: $q_0$ uncoupled; $q_c$, $q_s$ couple with tilt and yaw", fontsize=9)
            fig.colorbar(im, ax=axs[1], shrink=0.8).set_label("sign x (13 + log$_{10}$ |entry| / largest)", fontsize=7)
            fig.suptitle("Coleman transform: three blades on a tilting, yawing mount ($s_q$ = %.4g kg$\\cdot$m)" % inp["s_q_kgm"],
                         fontsize=10)
            fig.tight_layout()
            out.append(("coleman", c["name"], fig))
            ci = curves.get("coleman_inputs") or {}
            if inp["s_q_kgm"] != 0.0 and abs(inp["m_q_kg"] - ci.get("m_q_kg", -1)) < 1e-9 * abs(inp["m_q_kg"]):
                rpm = np.asarray(curves["rpm_page"])
                fx = np.asarray(curves["coleman_fixed"])
                fq = np.asarray(curves["f_q"])
                fig, ax = plt.subplots(figsize=(11, 5))
                for k in range(fx.shape[1]):
                    ax.plot(rpm, fx[:, k], "k-", lw=1.4, label="coupled rotor and mount" if k == 0 else None)
                ax.plot(rpm, fq, "C0--", lw=1.2, label="blade's rotating flap frequency $f$ (collective)")
                ax.plot(rpm, fq - rpm / 60, "C1:", lw=1.2, label="$f$ - 1P (backward whirl, no coupling)")
                ax.plot(rpm, fq + rpm / 60, "C2:", lw=1.2, label="$f$ + 1P (forward whirl, no coupling)")
                lo, hi = curves["rpm_range"]
                ax.axvspan(lo, hi, color="C2", alpha=0.1, label="operating range")
                ax.set(xlabel=axl("rotor_speed"), ylabel=axl("frequency"))
                ax.set_ylim(bottom=0)
                ax.grid(alpha=0.3)
                ax.legend(fontsize=7, loc="upper left")
                ax.set_title("Seen from the nacelle, the blades' cyclic flapping splits into backward and forward "
                             "whirl, f -/+ 1P, bent by the mount", fontsize=9)
                fig.tight_layout()
                out.append(("coleman", c["name"] + " (over the speed range)", fig))
        elif f == "nP_crossings":
            rpm = np.asarray(inp["rpm"])
            F = np.asarray(inp["f_Hz"])
            fig, ax = plt.subplots(figsize=(11, 5))
            for j in range(F.shape[1]):
                ax.plot(rpm, F[:, j], ["-", "-", "--", "--"][j % 4], color=["k", "0.45", "k", "0.45"][j % 4],
                        lw=1.3, label=CURVE[j] if j < 4 else "curve %d" % j)
            # up to just above the highest harmonic line (curves higher up cannot cross it)
            hmax = max(inp["harmonics"]) * rpm[-1] / 60.0
            top = min(1.05 * F.max(), 1.25 * max([hmax] + [h * n / 60.0 for n, h in zip(ref["rpm"], ref["harmonic"])]))
            for h in inp["harmonics"]:
                ax.plot(rpm, h * rpm / 60.0, ":", color="C0", lw=1)
                x_end = min(rpm[-1], top * 60.0 / h)
                ax.text(x_end, h * x_end / 60.0, " %dP" % h, fontsize=8, color="C0", va="bottom")
            ax.axvspan(inp["rpm_min"], inp["rpm_max"], color="C2", alpha=0.12, label="operating range")
            rn = np.asarray(ref["rpm"])
            fy = [h * n / 60.0 for n, h in zip(ref["rpm"], ref["harmonic"])]
            ax.plot(rn, fy, "kx", ms=10, mew=2, label="crossings (reference)")
            if mine is not None and len(mine["rpm"]):
                my = [h * n / 60.0 for n, h in zip(mine["rpm"], mine["harmonic"])]
                ax.plot(mine["rpm"], my, "o", color="C3", mfc="none", ms=12, label="your crossings")
            ax.set_ylim(0, top)
            ax.set_xlim(0, rpm[-1])
            ax.set(xlabel=axl("rotor_speed"), ylabel=axl("frequency"))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=7, loc="upper left")
            ax.set_title("%d crossings in %.4g-%.4g rpm (reference): resonance risks to check in the loads%s"
                         % (len(rn), inp["rpm_min"], inp["rpm_max"],
                            "; curves above the plot cannot cross" if top < 1.05 * F.max() else ""), fontsize=9)
            fig.tight_layout()
            out.append(("crossings", c["name"], fig))
    return out
