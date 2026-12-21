"""
plots_control_S.py -- figures of the Control S practice pages (both versions): the student's IPC
functions against the reference, for the visible cases.  Each figure carries the id of its entry
in 1_edit/20_S_control_page.md (coleman, inverse, sens, gains, ctrl, onep, effect); the build
checks the ids.

  1. coleman  the three blades' moments and the collective, tilt and yaw moments
  2. inverse  the tilt and yaw demands and the three blades' offsets
  3. sens     the flap-moment sensitivity as a value (bar; yours as a circle)
  4. gains    the gains as values
  5. ctrl     the low-passed tilt and yaw moments and the blade-1 offset
  6. onep     the moment history with its fitted 1P harmonic, amplitude and DEL
  7. effect   the per-blade model with and without IPC, and the full turbine's (step 10i) fatigue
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


def _value(ax, ref, mine, ylabel, title, fmt="%.4g"):
    ax.bar([0], [ref], 0.5, color="0.75", label=leg("reference_answer"))
    if mine is not None:
        ax.plot([0], [mine], "o", color="C3", mfc="none", ms=10, label=leg("yours"))
    ax.annotate(fmt % ref, (0, ref), xytext=(0, 3 if ref >= 0 else -12), textcoords="offset points", ha="center")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks([])
    ax.set(ylabel=ylabel, title=title, xlim=(-1, 1))
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)


def _effect(curves):
    t = _a(curves["t_s"])
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.2))
    axs[0].plot(t, _a(curves["flap_off"]) / 1e6, "k-", lw=0.8, label="no IPC")
    axs[0].plot(t, _a(curves["flap_on"]) / 1e6, "-", color="C3", lw=0.8, label="IPC (reference controller)")
    axs[0].set(xlim=(0, 60), xlabel="time $t$ [s]", ylabel="blade-1 flap moment [MN$\\cdot$m]",
               title="Per-blade model: the 1P swing shrinks")
    axs[0].legend(fontsize=8)
    axs[1].plot(t, _a(curves["tilt_off"]) / 1e6, "k-", lw=0.8, label="no IPC")
    axs[1].plot(t, _a(curves["tilt_on"]) / 1e6, "-", color="C3", lw=0.8, label="IPC")
    axs[1].axhline(0, color="0.5", lw=0.6)
    axs[1].set(xlim=(0, 120), xlabel="time $t$ [s]", ylabel="tilt moment $M_{tilt}$ [MN$\\cdot$m]",
               title="The tilt moment is driven to zero on average")
    axs[1].legend(fontsize=8)
    full = curves.get("full")
    if full:
        Us = sorted(full)
        keys = [k for k in full[Us[0]]["runs"]]
        x = np.arange(len(keys))
        for U, ls in zip(Us, ("-o", "--s")):
            rr = full[U]["runs"]
            axs[2].plot(x, [100 * rr[k]["DEL_flap_MNm"] / rr["off"]["DEL_flap_MNm"] for k in keys], ls, color="C0",
                        label="flap DEL, %s m/s" % U)
            axs[2].plot(x, [100 * rr[k]["DEL_tilt_MNm"] / rr["off"]["DEL_tilt_MNm"] for k in keys], ls, color="C2",
                        label="tilt DEL, %s m/s" % U)
        axs[2].set_xticks(x, ["no IPC" if k == "off" else "%s x 1P" % k for k in keys])
        axs[2].set(ylim=(0, 110), ylabel="DEL relative to no IPC [%]", xlabel="IPC bandwidth",
                   title="Full flexible turbine (turbine_dynamics step 10i)")
        axs[2].legend(fontsize=7)
    for ax in axs:
        ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plots(cases, res, curves):
    """List of (figure id from 20_S_control_page.md, case name, matplotlib figure)."""
    out = []
    for i, c in enumerate(cases):
        mine = _student(res, i)
        inp, ref, f = c["inputs"], c["outputs"], c["function"]
        if f == "coleman":
            n = len(inp["psi1_rad"])
            t = np.arange(n)
            fig, axs = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
            m = _a(inp["flap_Nm"]) / 1e6
            for b in range(3):
                axs[0].plot(t, m[:, b], lw=0.9, label="blade %d" % (b + 1))
            axs[0].set(ylabel="flap moment [MN$\\cdot$m]", title="Three blades: the same loads, a third of a turn apart")
            axs[0].legend(fontsize=8)
            for k, col in (("M_0", "k"), ("M_tilt", "C2"), ("M_yaw", "C1")):
                axs[1].plot(t, _a(ref[k]) / 1e6, "-", color=col, lw=1.2, label=k.replace("M_", "") + ", " + leg("reference_answer"))
                if mine is not None:
                    axs[1].plot(t[::8], _a(mine[k])[::8] / 1e6, "o", color=col, mfc="none", ms=4)
            axs[1].set(xlabel="sample", ylabel="moment [MN$\\cdot$m]", title="After the transform: slowly varying (circles: yours)")
            axs[1].legend(fontsize=8)
            for ax in axs:
                ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("coleman", c["name"], fig))
        elif f == "inverse_coleman":
            t = np.arange(len(inp["psi1_rad"]))
            fig, axs = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
            axs[0].plot(t, inp["b_tilt_deg"], "C2-", label="tilt demand")
            axs[0].plot(t, inp["b_yaw_deg"], "C1-", label="yaw demand")
            axs[0].set(ylabel="demand [deg]", title="Demands in the non-rotating frame")
            axs[0].legend(fontsize=8)
            r = _a(ref["dbeta_deg"])
            for b in range(3):
                axs[1].plot(t, r[:, b], lw=1, label="blade %d, %s" % (b + 1, leg("reference_answer")))
            if mine is not None:
                axs[1].plot(t[::6], _a(mine["dbeta_deg"])[::6, 0], "o", color="C3", mfc="none", ms=4, label="blade 1, " + leg("yours"))
            axs[1].set(xlabel="sample", ylabel="pitch offset [deg]", title="Each blade pitches once per revolution")
            axs[1].legend(fontsize=8)
            for ax in axs:
                ax.grid(alpha=0.3)
            fig.tight_layout()
            out.append(("inverse", c["name"], fig))
        elif f == "flap_sensitivity":
            fig, ax = plt.subplots(figsize=(5.5, 3.8))
            _value(ax, ref["dM_dbeta_Nm_rad"] / 1e6, None if mine is None else mine["dM_dbeta_Nm_rad"] / 1e6,
                   "$\\partial M_{flap}/\\partial\\beta$ [MN$\\cdot$m/rad]", "Feathering unloads the blade", "%.1f")
            out.append(("sens", c["name"], fig))
        elif f == "ipc_gains":
            fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
            _value(axs[0], ref["omega_ipc_rad_s"], None if mine is None else mine["omega_ipc_rad_s"],
                   "bandwidth $\\omega_{ipc}$ [rad/s]", "Loop bandwidth (1P = %.2f rad/s)" % inp["Omega_rad_s"], "%.3f")
            _value(axs[1], ref["Ki_rad_per_Nms"] * 1e9, None if mine is None else mine["Ki_rad_per_Nms"] * 1e9,
                   "$K_i$ [rad/(GN$\\cdot$m$\\cdot$s)]", "Integral gain", "%.3g")
            fig.tight_layout()
            out.append(("gains", c["name"], fig))
        elif f == "ipc_controller":
            n = len(inp["psi1_rad"])
            t = np.arange(n) * inp["dt_s"]
            fig, axs = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
            axs[0].plot(t, _a(ref["M_tilt_f_Nm"]) / 1e6, "C2-", label="tilt (low-passed), " + leg("reference_answer"))
            axs[0].plot(t, _a(ref["M_yaw_f_Nm"]) / 1e6, "C1-", label="yaw (low-passed), " + leg("reference_answer"))
            axs[1].plot(t, _a(ref["dbeta_deg"])[:, 0], "k-", lw=1.2, label="blade 1, " + leg("reference_answer"))
            if mine is not None:
                axs[0].plot(t[::8], _a(mine["M_tilt_f_Nm"])[::8] / 1e6, "o", color="C2", mfc="none", ms=4)
                axs[1].plot(t[::8], _a(mine["dbeta_deg"])[::8, 0], "o", color="C3", mfc="none", ms=4, label="blade 1, " + leg("yours"))
            lim = inp["params"]["dbeta_max_deg"]
            axs[1].axhline(lim, color="C1", ls="--", lw=0.8, label="amplitude limit")
            axs[1].axhline(-lim, color="C1", ls="--", lw=0.8)
            axs[0].set(ylabel="moment [MN$\\cdot$m]", title="Controller: filtered moments in, pitch offsets out (no feedback here)")
            axs[1].set(xlabel="time $t$ [s]", ylabel="pitch offset [deg]")
            for ax in axs:
                ax.grid(alpha=0.3)
                ax.legend(fontsize=8)
            fig.tight_layout()
            out.append(("ctrl", c["name"], fig))
        elif f == "load_1p":
            t, x = _a(inp["t_s"]), _a(inp["M_Nm"])
            W = inp["Omega_rad_s"]
            A = np.column_stack([np.ones_like(t), np.cos(W * t), np.sin(W * t)])
            cfit = np.linalg.lstsq(A, x, rcond=None)[0]
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(t, x / 1e6, color="0.6", lw=0.8, label="moment history")
            ax.plot(t, A @ cfit / 1e6, "k-", lw=1.4, label="fitted mean + 1P")
            ttl = "1P amplitude %.2f MN$\\cdot$m, DEL %.2f MN$\\cdot$m (m = %g)" % (ref["amp_1P_Nm"] / 1e6, ref["DEL_Nm"] / 1e6, inp["m_slope"])
            if mine is not None:
                ttl += "; yours %.2f, %.2f" % (mine["amp_1P_Nm"] / 1e6, mine["DEL_Nm"] / 1e6)
            ax.set(xlim=(t[0], t[0] + 40), ylim=(0, None), xlabel="time $t$ [s]", ylabel="flap moment [MN$\\cdot$m]", title=ttl)
            ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
            out.append(("onep", c["name"], fig))
            if "with IPC" in c["name"]:
                out.append(("effect", c["name"], _effect(curves)))
    return out
