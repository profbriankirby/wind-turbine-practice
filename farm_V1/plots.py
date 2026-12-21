"""
plots_farm_V.py -- figures of the Farm V practice pages (both versions): the student's SCADA
functions against the reference, for the visible cases.  Each figure carries the id of its entry
in 1_edit/22_V_farm_page.md (operating, wrap, mean, offsets, free, density, normalized, curve,
cp, thrust); the build checks the ids.

  1. operating   fraction of records in normal operation, per turbine (bars; yours as circles)
  2. wrap        your wrapped angles against the reference (diagonal)
  3. mean        the farm's wind direction over the month
  4. offsets     each turbine's yaw-sensor offset, week by week
  5. free        fraction of free-stream records per turbine and the month's wind directions
  6. density     air density against ambient temperature
  7. normalized  normalized against measured wind speed
  8. curve       records, binned power curve and the all-years curve (curves.json)
  9. cp          the electrical power coefficient and the Betz limit
 10. thrust      the estimated thrust coefficient with C_P
Real values.  Inputs: the visible cases, the grading results, curves.json.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from courseware.axis_labels import label as axl, legend as leg   # labels from 1_edit/00_axis_labels.yaml


def _student(res, i):
    d = res["tests"][i]["details"]
    return d["outputs"] if d["ok"] else None


def _a(x):
    return np.asarray(x, dtype=float)


def _sample(n, k=4000, seed=0):
    """Indices of at most k of n points (scatter plots of whole months are slow)."""
    return np.arange(n) if n <= k else np.sort(np.random.default_rng(seed).choice(n, k, replace=False))


def plots(cases, res, curves):
    """List of (figure id from 22_V_farm_page.md, case name, matplotlib figure)."""
    out = []
    names = curves.get("names", [])
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "operating":
            r = 100 * _a(ref["op"]).mean(0)
            fig, ax = plt.subplots(figsize=(8, 3.6))
            x = np.arange(r.size)
            ax.bar(x, r, 0.6, color="0.75", label=leg("reference_answer"))
            if mine is not None:
                ax.plot(x, 100 * _a(mine["op"]).mean(0), "o", color="C3", mfc="none", ms=9, label=leg("yours"))
            ax.set_xticks(x)
            ax.set_xticklabels(names or [str(k + 1) for k in x])
            ax.set(ylabel=axl("op_fraction"), ylim=(0, 105),
                   title="Normal operation in %s: available, producing, yaw logged" % curves.get("month_name", ""))
            ax.grid(alpha=0.3, axis="y")
            ax.legend(fontsize=8, loc="lower right")
            out.append(("operating", c["name"], fig))
        elif f == "wrap":
            a = _a(inp["a_deg"])
            fig, ax = plt.subplots(figsize=(6, 4.2))
            k = _sample(a.size)
            ax.plot(a[k], _a(ref["a_deg"])[k], "k.", ms=3, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(a[k], _a(mine["a_deg"])[k], "o", color="C3", mfc="none", ms=5, label=leg("yours"))
            ax.axhline(180, color="0.5", ls=":")
            ax.axhline(-180, color="0.5", ls=":")
            ax.set(xlabel=axl("angle_diff") + " (input)", ylabel=axl("angle_diff") + " (wrapped)",
                   title="Wrapped into (-180, 180]")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("wrap", c["name"], fig))
        elif f == "circ_mean":
            m = _a(ref["mean_deg"])
            t = np.arange(m.size) / 144.0                       # days (144 records a day)
            fig, ax = plt.subplots(figsize=(10, 3.6))
            ax.plot(t, m, "k.", ms=2, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(t, _a(mine["mean_deg"]), ".", color="C3", ms=1.5, label=leg("yours"))
            ax.set(xlabel="day of the month", ylabel=axl("wind_dir"), ylim=(0, 360),
                   title="The farm's wind direction: circular mean of the operating turbines' nacelle positions")
            ax.set_yticks([0, 90, 180, 270, 360])
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8, markerscale=4)
            out.append(("mean", c["name"], fig))
        elif f == "relative_offsets":
            o = _a(ref["offsets_deg"])
            fig, ax = plt.subplots(figsize=(9, 3.8))
            wk = np.arange(o.shape[0]) + 1
            for j in range(o.shape[1]):
                ax.plot(wk, o[:, j], "-", color="C%d" % (j % 10), lw=1.2,
                        label=names[j] if j < len(names) else None)
                if mine is not None:
                    ax.plot(wk, _a(mine["offsets_deg"])[:, j], "o", color="C%d" % (j % 10), mfc="none", ms=6)
            ax.set(xlabel="week of the month", ylabel=axl("yaw_offset"),
                   title="Yaw-sensor offsets from the farm (lines: reference; circles: yours)")
            ax.set_xticks(wk)
            ax.grid(alpha=0.3)
            ax.legend(fontsize=7, ncol=2 if o.shape[1] > 7 else 1, loc="center left", bbox_to_anchor=(1.0, 0.5))
            fig.tight_layout()
            out.append(("offsets", c["name"], fig))
        elif f == "free_stream":
            r = 100 * _a(ref["free"]).mean(0)
            fig, axs = plt.subplots(1, 2, figsize=(12, 4))
            x = np.arange(r.size)
            axs[0].bar(x, r, 0.6, color="0.75", label=leg("reference_answer"))
            if mine is not None:
                axs[0].plot(x, 100 * _a(mine["free"]).mean(0), "o", color="C3", mfc="none", ms=9, label=leg("yours"))
            axs[0].set_xticks(x)
            axs[0].set_xticklabels(names or [str(k + 1) for k in x], fontsize=8)
            axs[0].set(ylabel=axl("free_fraction"), title="Each turbine's free-stream records")
            axs[0].grid(alpha=0.3, axis="y")
            axs[0].legend(fontsize=8)
            h = curves.get("wd_hist")
            if h:
                axs[1].bar(np.arange(5, 360, 10), h, 9, color="C0")
                axs[1].set(xlabel=axl("wind_dir"), ylabel=axl("record_count"), xlim=(0, 360),
                           title="The month's wind directions")
                axs[1].set_xticks([0, 90, 180, 270, 360])
            fig.tight_layout()
            out.append(("free", c["name"], fig))
        elif f == "air_density":
            T, rho = _a(inp["Tamb_C"]).ravel(), _a(ref["rho"]).ravel()
            k = _sample(T.size)
            fig, ax = plt.subplots(figsize=(6.5, 4))
            ax.plot(T[k], rho[k], "k.", ms=3, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(T[k], _a(mine["rho"]).ravel()[k], "o", color="C3", mfc="none", ms=4, label=leg("yours"))
            ax.axhline(1.225, color="0.5", ls=":", label="1.225 kg/m$^3$")
            ax.set(xlabel=axl("ambient_temp"), ylabel=axl("air_density"),
                   title="Colder air is denser (missing temperatures: 10 C)")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("density", c["name"], fig))
        elif f == "normalized_wind":
            U, Un = _a(inp["U_m_s"]).ravel(), _a(ref["Un_m_s"]).ravel()
            k = _sample(U.size)
            fig, ax = plt.subplots(figsize=(6.5, 4))
            ax.plot(U[k], Un[k] - U[k], "k.", ms=3, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(U[k], _a(mine["Un_m_s"]).ravel()[k] - U[k], "o", color="C3", mfc="none", ms=4,
                        label=leg("yours"))
            ax.axhline(0, color="0.5", lw=0.8)
            ax.set(xlabel=axl("wind_speed"), ylabel="$U_n - U$ [m/s]",
                   title="Normalized minus measured wind: a few percent")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("normalized", c["name"], fig))
        elif f == "bin_curve":
            U, P = _a(inp["U_m_s"]), _a(inp["P_kW"])
            k = _sample(U.size, 8000)
            fig, ax = plt.subplots(figsize=(9, 4.6))
            ax.scatter(U[k], P[k], s=2, c="0.7", label="free-stream records")
            ay = curves.get("all_years")
            if ay:
                ax.plot(ay["U_m_s"], ay["P_kW"], "-", color="C0", lw=1.2, label="all years 2016-2024")
            ax.plot(ref["U_bin_m_s"], ref["P_bin_kW"], "k-", lw=2, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(mine["U_bin_m_s"], mine["P_bin_kW"], "o", color="C3", mfc="none", ms=6, label=leg("yours"))
            ax.set(xlabel=axl("wind_norm"), ylabel=axl("power", unit="kW"), xlim=(0, 25),
                   title="%s's power curve from %s (method of bins)" % (curves.get("farm_name", ""),
                                                                       curves.get("month_name", "")))
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8, loc="lower right")
            out.append(("curve", c["name"], fig))
        elif f == "power_coefficient":
            U = _a(inp["U_m_s"])
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(U, ref["Cp"], "k-", lw=1.8, label=leg("reference_answer"))
            if mine is not None:
                ax.plot(U, mine["Cp"], "o", color="C3", mfc="none", ms=6, label=leg("yours"))
            ax.axhline(16 / 27, color="C0", ls=":", label="Betz limit 16/27")
            ax.set(xlabel=axl("wind_norm"), ylabel=axl("cp"), ylim=(0, 0.65), xlim=(0, 25),
                   title="Electrical power coefficient: highest at winds below rated, falling as $1/U^3$ above")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("cp", c["name"], fig))
        elif f == "thrust_from_power":
            U = _a(inp["U_m_s"])
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(U, ref["CT"], "k-", lw=1.8, label="$C_T$, " + leg("reference_answer"))
            if mine is not None:
                k = np.arange(0, U.size, 5)
                ax.plot(U[k], _a(mine["CT"])[k], "o", color="C3", mfc="none", ms=5, label="$C_T$, " + leg("yours"))
            ax.plot(U, inp["Cp"], "-", color="C0", lw=1.2, label="$C_P$ (input)")
            ax.set(xlabel=axl("wind_norm"), ylabel=axl("ct"), ylim=(0, 1), xlim=(0, 25),
                   title="Thrust estimated from power by momentum theory")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("thrust", c["name"], fig))
    return out
