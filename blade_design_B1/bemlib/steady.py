"""
taero.bem.steady -- steady blade element momentum (BEM) analysis of a rotor in uniform,
axial wind (port of the frozen MATLAB BEM_analyze.m).

Purpose
-------
The rotor's power, torque and thrust, and the loads along the blade, from the blade
planform and the airfoil polars: the basis of the performance tables, the control schedule
and the loads passed to turbine_dynamics.

Model (per annulus of radius r and width dr; Hansen, Aerodynamics of Wind Turbines, ch. 6;
Burton et al., Wind Energy Handbook, ch. 3)
------------------------------------------------------------------------------------------
Velocities at the blade: axial U (1 - a), tangential Omega r (1 + a'); inflow angle
    tan(phi) = U (1 - a) / (Omega r (1 + a')),     relative speed W,
angle of attack  alpha = phi - (theta + beta)  (twist theta, collective pitch beta), wrapped
to [-180, 180) deg; CL, CD from the section's polar (pchip in alpha), at the section's
Reynolds number Re_s = sqrt(U^2 + (Omega r)^2) c / nu for multi-Re polars (taero.polars.lookup).
Force coefficients normal to and in the rotor plane:
    cn = CL cos(phi) + CD sin(phi),    ct = CL sin(phi) - CD cos(phi).
Momentum balance with Prandtl's tip loss F (and optionally hub loss) and local solidity
sigma = B c / (2 pi r):
    k = sigma cn / (4 F sin(phi)^2),   a = k / (1 + k)                      (a <= 0.4)
    Glauert/Buhl correction for a > 0.4 (k > 2/3; Buhl 2005, NREL/TP-500-36834):
        a = (g1 - sqrt(g2)) / g3,  g1 = 2 F k - (10/9 - F),  g2 = 2 F k - F (4/3 - F),
        g3 = 2 F k - (25/9 - 2 F)          (a = 1 - 1/(2 sqrt(g2)) when g3 ~ 0)
    propeller brake (phi < 0):  a = k / (k - 1) if k > 1, else 0
    k' = sigma ct / (4 F sin(phi) cos(phi)),   a' = k' / (1 - k')
    F_tip = 2/pi acos(exp(-B/2 (R - r) / (r |sin phi|))),  clipped >= 1e-6
    F_hub = 2/pi acos(exp(-B/2 (r - r_hub) / (r_hub |sin phi|)))  (HUB_LOSS = prandtl)
Solution (Ning 2014, Wind Energy 17:1327, as CCBlade and MATLAB): one residual in phi,
    f(phi) = sin(phi) / (1 - a) - cos(phi) (1 - k') / lambda_r,   lambda_r = Omega r / U,
whose root is bracketed in turn in (0, 90] deg (windmill, turbulent wake), (-45, 0) deg
(propeller brake), (90, 180) deg; Brent's method to |d phi| < 1e-10.  This cannot converge to
the spurious a = 1 state and always converges when a root exists.  No root: phi of no
induction, counted as unconverged.  Below lambda_r = 0.5 the tangential induction is left
out (k' = 0; its momentum equation is singular as the rotor stops; MATLAB's rule), and at
lambda_r = 0 (parked) phi = 90 deg.
Loads (per blade, per unit span; summed over sections with their widths):
    F_n = 1/2 rho W^2 c cn  (N/m, normal to the rotor plane, + downwind)
    F_t = 1/2 rho W^2 c ct  (N/m, in the plane, + in the direction of rotation)
    T = B sum F_n dr,  Q = B sum F_t r dr,  P = Omega Q,
    Cp = P / (1/2 rho pi R^2 U^3),  CT = T / (1/2 rho pi R^2 U^2),  CQ = Q / (1/2 rho pi R^3 U^2).
Assumptions: steady, uniform axial inflow; annuli independent; straight blade in the rotor
plane (no precone, tilt or yaw: step 5); no dynamic inflow or stall.

Inputs: blade dict (taero.io.blade_file), polars (dict name -> polar dict), wind speed U
(m/s), rotor speed Omega (rad/s), collective pitch (deg), rho (kg/m^3), nu (m^2/s), options.
Outputs: dict of section results (lists) and rotor totals.  Units: SI, angles in deg.
Packages: numpy, scipy.
"""

import numpy as np
from scipy.optimize import brentq

from bemlib.lookup import at_reynolds, table_interpolants

LAMBDA_NO_SWIRL = 0.5        # below this local speed ratio a' = 0 (MATLAB BEM_analyze)
EPS = 1e-6                   # bracket offset from 0 and pi (rad)
DEFAULTS = {"tip_loss": "prandtl", "hub_loss": "none", "high_induction": "buhl",
            "swirl": "on"}


def options_from_config(cfg):
    """BEM options from a validated configuration's toggles."""
    t = cfg["toggles"]
    return {"tip_loss": t["TIP_LOSS"], "hub_loss": t["HUB_LOSS"],
            "high_induction": t["HIGH_INDUCTION"], "swirl": t["SWIRL"]}


def section_interpolants(blade, polars):
    """Per section, its polar's tables with pchip interpolants in alpha (one for a
    single-table polar, several for a multi-Re polar: taero.polars.lookup), built once per
    polar and reused for every operating point."""
    cache = {n: table_interpolants(polars[n]) for n in set(blade["airfoil"])}
    return [cache[n] for n in blade["airfoil"]]


def section_state(phi, sigma, lam_r, r, R, r_hub, B, theta_deg, interp, opts, no_swirl):
    """BEM state of one section at inflow angle phi (rad): residual and section values
    (module header)."""
    sp, cp = np.sin(phi), np.cos(phi)
    alpha = (np.degrees(phi) - theta_deg + 180.0) % 360.0 - 180.0
    cl, cd = float(interp[0](alpha)), float(interp[1](alpha))
    cn, ct = cl * cp + cd * sp, cl * sp - cd * cp
    F = 1.0
    if opts["tip_loss"] == "prandtl":
        F = 2 / np.pi * np.arccos(np.exp(-(B / 2) * max(R - r, 0.0) / (r * abs(sp))))
    if opts["hub_loss"] == "prandtl" and r_hub > 0:
        F *= 2 / np.pi * np.arccos(np.exp(-(B / 2) * (r - r_hub) / (r_hub * abs(sp))))
    F = max(F, 1e-6)
    k = sigma * cn / (4 * F * sp**2)
    if phi > 0:                                  # windmill and turbulent-wake states
        if k <= 2 / 3 or opts["high_induction"] == "none":
            a = k / (1 + k)                      # momentum theory
        else:                                    # Glauert/Buhl empirical correction
            g1 = 2 * F * k - (10 / 9 - F)
            g2 = max(2 * F * k - F * (4 / 3 - F), 0.0)
            g3 = 2 * F * k - (25 / 9 - 2 * F)
            a = 1 - 1 / (2 * np.sqrt(g2)) if abs(g3) < 1e-6 else (g1 - np.sqrt(g2)) / g3
    else:                                        # propeller-brake state (a > 1, phi < 0)
        a = k / (k - 1) if k > 1 else 0.0
    kp = 0.0 if no_swirl else sigma * ct / (4 * F * sp * cp)
    ap = kp / (1 - kp)
    f = sp / (1 - a) - cp / lam_r * (1 - kp) if lam_r > 0 else np.nan
    return f, {"a": a, "ap": ap, "alpha_deg": alpha, "cl": cl, "cd": cd, "F": F,
               "clamped": not (interp[2] <= alpha <= interp[3])}


def solve_section(Un, Wt, r, sigma, theta_deg, R, r_hub, B, interp, opts):
    """Solve the BEM of one annulus (module header) whose undisturbed flow has an axial
    speed Un (m/s, through the rotor) and a tangential speed Wt (m/s, the blade's own speed
    Omega r plus any in-plane wind against the motion): lambda_r = Wt / Un.  Returns phi
    (rad), the section values of section_state, and whether a root was found."""
    lam = Wt / Un
    no_swirl = lam < LAMBDA_NO_SWIRL or opts["swirl"] == "off"

    def res(ph):
        return section_state(ph, sigma, lam, r, R, r_hub, B, theta_deg, interp, opts,
                             no_swirl)
    conv = True
    if lam == 0:                                 # rotor at rest: axial wind, phi = 90 deg
        ph = np.pi / 2
    else:
        ph = np.nan
        for lo, hi in ((EPS, np.pi / 2), (-np.pi / 4, -EPS), (np.pi / 2, np.pi - EPS)):
            f1, f2 = res(lo)[0], res(hi)[0]
            if np.isfinite(f1) and np.isfinite(f2) and np.sign(f1) != np.sign(f2):
                ph = brentq(lambda x: res(x)[0], lo, hi, xtol=1e-10, rtol=1e-15, maxiter=200)
                break
        if np.isnan(ph):                         # no root: phi of no induction, flagged
            conv = False
            ph = np.arctan2(1.0, lam)
    _, o = res(ph)
    if lam == 0:
        o["ap"] = 0.0
    return ph, o, conv


def steady_bem(blade, polars, U, Omega, pitch_deg=0.0, rho=1.225, nu=1.5e-5, options=None,
               interpolants=None, frozen_induction=None):
    """Steady BEM of the rotor (module header).  Returns dict: per section (lists) r_m, a,
    ap, phi_deg, alpha_deg, cl, cd, F, W_m_s, Re, Fn_N_m, Ft_N_m, dT_dr_N_m, dP_dr_W_m;
    totals T_N, Q_Nm, P_W, Cp, CT, CQ, TSR; n_clamped (sections outside the polar's data
    range), n_unconverged; Re_polar (the Re of the polar lookup), n_re_outside (sections
    beyond the tabulated Re range).
    frozen_induction: optional dict with lists a, ap (an earlier solution): the induction is
    held ("frozen wake") and the momentum balance is skipped; the inflow angle follows from
    tan(phi) = U (1 - a) / (Omega r (1 + a')) and only the airfoil loads respond -- the
    short-time response to a sudden change of pitch, wind or rotor speed, before the wake
    adjusts (used for frozen-wake linearization, taero.bem.performance)."""
    opts = dict(DEFAULTS, **(options or {}))
    if opts["swirl"] not in ("on", "off"):
        raise ValueError("swirl must be 'on' or 'off'")
    r, dr, c, tw = (np.asarray(blade[k], float) for k in ("r_m", "dr_m", "chord_m",
                                                          "twist_deg"))
    B, R, r_hub = int(blade["B"]), float(blade["R"]), float(blade.get("r_hub", 0.0))
    itp = interpolants if interpolants is not None else section_interpolants(blade, polars)
    n = r.size
    lam_r = Omega * r / U
    out = {k: np.zeros(n) for k in ("a", "ap", "phi", "alpha_deg", "cl", "cd", "F")}
    n_clamped, n_unconv = 0, 0
    # each section's polar at its own Reynolds number, from the speed without induction
    # (taero.polars.lookup; single-table polars are used as they are)
    re_s = np.sqrt(U**2 + (Omega * r)**2) * c / nu
    sec = [at_reynolds(itp[i], re_s[i]) for i in range(n)]
    re_out = sum(f for _, f in sec)
    for i in range(n):
        sigma = B * c[i] / (2 * np.pi * r[i])                      # local solidity
        theta = tw[i] + pitch_deg
        if frozen_induction is not None:         # frozen wake: phi from the given induction
            fa, fap = frozen_induction["a"][i], frozen_induction["ap"][i]
            ph = np.arctan2(U * (1 - fa), Omega * r[i] * (1 + fap))
            no_swirl = lam_r[i] < LAMBDA_NO_SWIRL or opts["swirl"] == "off"
            _, o = section_state(ph, sigma, lam_r[i], r[i], R, r_hub, B, theta, sec[i][0],
                                 opts, no_swirl)
            o["a"], o["ap"] = fa, fap
        else:
            ph, o, conv = solve_section(U, Omega * r[i], r[i], sigma, theta, R, r_hub, B,
                                        sec[i][0], opts)
            n_unconv += int(not conv)
        n_clamped += int(o["clamped"])
        out["phi"][i] = ph
        for k in ("a", "ap", "alpha_deg", "cl", "cd", "F"):
            out[k][i] = o[k]
    a, ap, phi = out["a"], out["ap"], out["phi"]
    W = np.sqrt((U * (1 - a))**2 + (Omega * r * (1 + ap))**2)      # relative speed (m/s)
    cn = out["cl"] * np.cos(phi) + out["cd"] * np.sin(phi)
    ct = out["cl"] * np.sin(phi) - out["cd"] * np.cos(phi)
    q = 0.5 * rho * W**2 * c                                        # (N/m per unit coeff.)
    Fn, Ft = q * cn, q * ct                                         # per blade (N/m)
    T = B * np.sum(Fn * dr)
    Q = B * np.sum(Ft * r * dr)
    P = Omega * Q
    A = np.pi * R**2
    return {"r_m": r.tolist(), "a": a.tolist(), "ap": ap.tolist(),
            "phi_deg": np.degrees(phi).tolist(), "alpha_deg": out["alpha_deg"].tolist(),
            "cl": out["cl"].tolist(), "cd": out["cd"].tolist(), "F": out["F"].tolist(),
            "W_m_s": W.tolist(), "Re": (W * c / nu).tolist(), "Re_polar": re_s.tolist(),
            "n_re_outside": int(re_out),
            "Fn_N_m": Fn.tolist(), "Ft_N_m": Ft.tolist(),
            "dT_dr_N_m": (B * Fn).tolist(), "dP_dr_W_m": (B * Omega * Ft * r).tolist(),
            "T_N": float(T), "Q_Nm": float(Q), "P_W": float(P),
            "Cp": float(P / (0.5 * rho * A * U**3)), "CT": float(T / (0.5 * rho * A * U**2)),
            "CQ": float(Q / (0.5 * rho * A * U**2 * R)), "TSR": float(Omega * R / U),
            "n_clamped": n_clamped, "n_unconverged": n_unconv}
