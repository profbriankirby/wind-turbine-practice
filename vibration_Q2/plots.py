"""
plots_vibration_Q.py -- figures of the Vibration Q practice pages (all three versions): the
student's forced-response functions against the reference, for the visible cases.  Each figure
carries the id of its entry in 1_edit/18_Q_vibration_page.md (imbalance, pitch, damping,
newmark, amplification, recheck); the build checks the ids.

  1. imbalance      tower-top amplitude and DAF over rotor speed, the operating range shaded
  2. pitch          the mis-pitched blade's thrust change and its 1P moment as values
  3. damping        the operating point on the C_T curve; zeta_aero (with the structural
                    damping) and, for the version, zeta_aero over the wind speeds of region 2
  4. newmark        modal displacement against time, reference line and your points; for the
                    thrust case also the one-mode moment against the rigid and the flexible
                    moment of the same wind (curves.json)
  5. amplification  the two moment histories and their DELs and ratio as values
  6. recheck        per-bin DELs (rigid and flexible) and the weld's life against the design life
Real values, not ratios.  Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
"""

import textwrap

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, unit_only, legend as leg   # labels from 1_edit/00_axis_labels.yaml

_PREFIXED = ("N", "N m", "N s/m", "J", "Pa", "W")
_PREFIX = ((1e9, "G"), (1e6, "M"), (1e3, "k"))


def _scaled(vals, unit):
    big = max([abs(v) for v in vals if v is not None and np.isfinite(v)] + [0.0])
    if unit in _PREFIXED:
        for f, p in _PREFIX:
            if big >= f:
                return f, p + unit
        return 1.0, unit
    return 1.0, unit


def _panel(ax, ptitle, unit, items):
    """Item: (label, reference, yours or None), (label, value, None, "given") or
    (label, value, None, "limit") for a requirement drawn as a dashed line."""
    bars = [it for it in items if len(it) < 4 or it[3] == "given"]
    lims = [it for it in items if len(it) == 4 and it[3] == "limit"]
    f, ul = _scaled([it[1] for it in items] + [it[2] for it in bars if it[2] is not None], unit)
    x = np.arange(len(bars))
    rv = np.array([it[1] for it in bars], float) / f
    given = np.array([len(it) == 4 for it in bars])
    if (~given).any():
        ax.bar(x[~given], rv[~given], 0.6, color="0.75", label=leg("reference_answer"))
    if given.any():
        ax.bar(x[given], rv[given], 0.6, color="white", edgecolor="0.55", hatch="///", label=leg("given"))
    for k, v in enumerate(rv):
        ax.annotate("%.4g" % v, (k, v), xytext=(0, -3 if v >= 0 else 3), textcoords="offset points",
                    ha="center", va="top" if v >= 0 else "bottom", fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.7) if given[k] else None)
    mk = [(k, it[2] / f) for k, it in enumerate(bars) if it[2] is not None]
    if mk:
        ax.plot([k for k, _ in mk], [v for _, v in mk], "o", color="C3", mfc="none", ms=9, label=leg("yours"))
    for j, (lab, v, _, _) in enumerate(lims):
        ax.axhline(v / f, color="k", ls=("--", ":")[j % 2], lw=0.9, label="%s = %.3g" % (lab, v / f))
    ax.set_xlim(-0.75, len(bars) - 0.25)
    ax.set_xticks(x)
    ax.set_xticklabels([textwrap.fill(it[0], 12) for it in bars], fontsize=8)
    ax.set_ylabel(unit_only(ul))
    ax.set_title(ptitle, fontsize=9)
    ax.axhline(0, color="k", lw=0.6)
    ax.grid(alpha=0.3, axis="y")
    ax.margins(y=0.3)
    ax.legend(fontsize=7, loc="best")


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def plots(cases, res, curves):
    """List of (figure id from 18_Q_vibration_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "imbalance_response":
            n = np.asarray(inp["rpm"])
            fig, axs = plt.subplots(1, 2, figsize=(13, 4.2))
            x = 1e3 * np.asarray(ref["x_m"])
            axs[0].plot(n, x, "k-", lw=1.5, label=leg("reference_answer"))
            axs[1].plot(n, ref["DAF"], "k-", lw=1.5, label=leg("reference_answer"))
            if mine is not None:
                axs[0].plot(n, 1e3 * np.asarray(mine["x_m"]), "o", color="C3", mfc="none", ms=6, label=leg("yours"))
                axs[1].plot(n, mine["DAF"], "o", color="C3", mfc="none", ms=6, label=leg("yours"))
            n_res = 60 * inp["f_Hz"]
            for a in axs:
                lo, hi = curves.get("rpm_range", [n[0], n[-1]])
                a.axvspan(lo, hi, color="C2", alpha=0.12, label="operating range")
                if n_res <= n[-1]:
                    a.axvline(n_res, color="C0", ls=":", lw=1.2, label="1P = tower frequency (%.4g rpm)" % n_res)
                a.set(xlabel=axl("rotor_speed"))
                a.grid(alpha=0.3)
                a.legend(fontsize=7, loc="upper left")
            axs[0].set(ylabel=axl("side_amp", unit="mm"))
            axs[0].set_title("Side-side tower-top amplitude: grows as $\\Omega^2$, peaks where 1P meets the tower", fontsize=9)
            axs[1].set(ylabel=axl("daf"))
            axs[1].set_title("DAF = 1 / sqrt((1 - $r^2$)$^2$ + (2 $\\zeta$ r)$^2$)", fontsize=9)
            fig.suptitle("Mass imbalance %.4g kg$\\cdot$m on the side-side mode (%.4g Hz, %.4g kg, $\\zeta$ = %.3g)"
                         % (inp["dS_kgm"], inp["f_Hz"], inp["m_modal_kg"], inp["zeta"]), fontsize=10)
            fig.tight_layout()
            out.append(("imbalance", c["name"], fig))
        elif f == "pitch_imbalance":
            fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
            _panel(axs[0], "Thrust change of the mis-pitched blade", "N",
                   [("$\\Delta T_b$", ref["dT_blade_N"], None if mine is None else mine["dT_blade_N"])])
            _panel(axs[1], "Its 1P moment on the rotor", "N m",
                   [("$M_{1P}$", ref["M_1P_Nm"], None if mine is None else mine["M_1P_Nm"])])
            fig.suptitle("One blade %.2g deg off at U = %.3g m/s ($dC_T/d\\beta$ = %.3g per rad, $r_T$ = %.3g m): "
                         "negative = less thrust" % (inp["dtheta_deg"], inp["U_m_s"], inp["dCT_dbeta_per_rad"], inp["r_T_m"]),
                         fontsize=10)
            fig.tight_layout()
            out.append(("pitch", c["name"], fig))
        elif f == "aero_damping":
            own = abs(inp["m_modal_kg"] - curves["modes"]["fa"]["m_kg"]) < 1e-6 * inp["m_modal_kg"]
            fig, axs = plt.subplots(1, 3 if own else 2, figsize=(15 if own else 11, 4.2))
            lam, ct = np.asarray(inp["lambda_"]), np.asarray(inp["CT"])
            axs[0].plot(lam, ct, "k-", lw=1.4, label="table row")
            L0, C0, s = ref["lambda"], ref["CT"], ref["dCT_dlambda"]
            axs[0].plot([L0 - 1, L0 + 1], [C0 - s, C0 + s], "C0--", lw=1.4, label="slope $dC_T/d\\lambda$ = %.3g" % s)
            axs[0].plot(L0, C0, "ko", ms=6, label="operating point $\\lambda$ = %.3g" % L0)
            axs[0].set(xlabel=axl("tsr"), ylabel=axl("ct"), ylim=(0, None))
            axs[0].grid(alpha=0.3)
            axs[0].legend(fontsize=7)
            axs[0].set_title("A gust lowers $\\lambda$: $C_T$ moves along the curve", fontsize=9)
            _panel(axs[1], "Damping of the fore-aft mode", "",
                   [("aerodynamic $\\zeta$", ref["zeta_aero"], None if mine is None else mine["zeta_aero"]),
                    ("structural (1 %)", curves["zeta_s"], None, "given")])
            if own:
                U, z = np.asarray(curves["U_curve"]), 100 * np.asarray(curves["zeta_aero_curve"])
                axs[2].plot(U, z, "k-", lw=1.4, label="aerodynamic (region 2)")
                axs[2].axhline(100 * curves["zeta_s"], color="0.5", ls="--", label="structural")
                axs[2].set(xlabel=axl("wind_speed"), ylabel=axl("damping_pct"), ylim=(0, None))
                axs[2].grid(alpha=0.3)
                axs[2].legend(fontsize=7)
                axs[2].set_title("Aerodynamic damping grows with the wind speed", fontsize=9)
            fig.suptitle("Aerodynamic damping: $dT/dU$ = %.4g N$\\cdot$s/m at U = %.3g m/s"
                         % (ref["dTdU_N_s_m"], inp["U_m_s"]), fontsize=10)
            fig.tight_layout()
            out.append(("damping", c["name"], fig))
        elif f == "newmark_modal":
            t = np.asarray(inp["t_s"])
            X = np.asarray(ref["x_m"])
            free = not np.any(inp["F_N"])
            fig, ax = plt.subplots(figsize=(12, 4.2))
            for j in range(X.shape[1]):
                ax.plot(t, 1e3 * X[:, j], "k-", lw=1.2, label=leg("reference_answer") if j == 0 else None)
            if mine is not None:
                Y = np.asarray(mine["x_m"])
                step = max(1, t.size // 120)
                for j in range(Y.shape[1]):
                    ax.plot(t[::step], 1e3 * Y[::step, j], "o", color="C3", mfc="none", ms=5,
                            label=leg("yours") if j == 0 else None)
            if free:
                w, z, x0 = 2 * np.pi * inp["f_Hz"], inp["zeta"], inp["x0"]
                ax.plot(t, 1e3 * x0 * np.exp(-z * w * t), "C0--", lw=1, label="envelope $x_0 e^{-\\zeta \\omega t}$")
            ax.set(xlabel=axl("time"), ylabel=axl("modal_defl", unit="mm"))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=7)
            ax.set_title(("Free decay of the fore-aft mode" if free else
                          "The fore-aft mode under the thrust of the case") +
                         ", Newmark average acceleration, dt = %.3g s" % (t[1] - t[0]), fontsize=9)
            fig.tight_layout()
            out.append(("newmark", c["name"], fig))
            if not free and len(curves.get("M_onemode", [])) == t.size:
                fig, ax = plt.subplots(figsize=(12, 4.2))
                tr = np.asarray(curves["t_run"])[:t.size]
                mq, md_, m1 = (np.asarray(curves[k])[:t.size] for k in ("M_qs_run", "M_dyn_run", "M_onemode"))
                fs, ul = _scaled(list(mq) + list(md_), "N m")
                ax.plot(tr, mq / fs, "0.6", lw=1.2, label="rigid tower (quasi-static)")
                ax.plot(tr, md_ / fs, "C0", lw=1.0, label="flexible: %s" % textwrap.shorten(curves["source"], 60))
                ax.plot(tr, m1 / fs, "k--", lw=1.0, label="one-mode model: $k^* x H$")
                ax.set(xlabel=axl("time"), ylabel=axl("base_moment", unit=ul))
                ax.grid(alpha=0.3)
                ax.legend(fontsize=7)
                ax.set_title("Tower-base fore-aft moment of the same wind: the one-mode model against the full models",
                             fontsize=9)
                fig.tight_layout()
                out.append(("newmark", c["name"] + " (moments)", fig))
        elif f == "dynamic_amplification":
            qs, dy = np.asarray(inp["M_qs_Nm"]), np.asarray(inp["M_dyn_Nm"])
            fig, axs = plt.subplots(1, 2, figsize=(14, 4.2), gridspec_kw={"width_ratios": [1.8, 1]})
            fs, ul = _scaled(list(qs) + list(dy), "N m")
            tt = np.arange(qs.size) * 0.1
            axs[0].plot(tt, qs / fs, "0.6", lw=1, label="rigid (quasi-static)")
            axs[0].plot(tt, dy / fs, "C0", lw=0.8, label="flexible (dynamic)")
            axs[0].set(xlabel=axl("time"), ylabel=axl("base_moment", unit=ul))
            axs[0].grid(alpha=0.3)
            axs[0].legend(fontsize=7)
            axs[0].set_title("The same wind, rigid and flexible tower", fontsize=9)
            _panel(axs[1], "Damage-equivalent loads (m = %g)" % inp["m"], "N m",
                   [("rigid", ref["DEL_qs_Nm"], None if mine is None else mine["DEL_qs_Nm"]),
                    ("flexible", ref["DEL_dyn_Nm"], None if mine is None else mine["DEL_dyn_Nm"])])
            fig.suptitle("Dynamic amplification of fatigue: DEL ratio %.3f (yours: %s)"
                         % (ref["ratio"], "-" if mine is None else "%.3f" % mine["ratio"]), fontsize=10)
            fig.tight_layout()
            out.append(("amplification", c["name"], fig))
        elif f == "lifetime_recheck":
            fig, axs = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1.6, 1]})
            bins = curves.get("bins")
            d = np.asarray(inp["DEL_bins_Nm"])
            if bins and len(bins) == d.size:
                b = np.asarray(bins)
                dq, dd = np.asarray(curves["DEL3"]["qs"]), np.asarray(curves["DEL3"]["dyn"])
                fs, ul = _scaled(list(dq) + list(dd), "N m")
                axs[0].plot(b, dq / fs, "s-", color="0.55", label="rigid (quasi-static)")
                axs[0].plot(b, dd / fs, "o-", color="C0", label="flexible (dynamic)")
                axs[0].set(xlabel=axl("wind_speed"), ylabel=axl("del_moment", unit=ul))
                ax2 = axs[0].twinx()
                ax2.bar(b, inp["probs"], width=1.2, color="C2", alpha=0.2)
                ax2.set_ylabel("bin probability", fontsize=8)
                axs[0].legend(fontsize=7, loc="upper left")
                axs[0].grid(alpha=0.3)
                axs[0].set_title("Per-bin DELs (slope %g, %g cycles per 10 min) and the bins' weights" % (inp["m"], inp["n_eq_10min"]), fontsize=9)
            else:
                axs[0].axis("off")
            _panel(axs[1], "Weld life", "years",
                   [("life", ref["life_years"], None if mine is None else mine["life_years"]),
                    ("design life", inp["life_years"], None, "limit")])
            fig.suptitle("Tower-base weld, W = %.4g m$^3$, detail category %.0f MPa, $\\gamma_F$ = %.2f, $\\gamma_M$ = %.2f: "
                         "damage %.3g" % (inp["W_m3"], inp["dsigma_C_Pa"] / 1e6, inp["gamma_F"], inp["gamma_M"], ref["damage"]),
                         fontsize=10)
            fig.tight_layout()
            out.append(("recheck", c["name"], fig))
    return out
