"""
courseware.blade_eval -- check and evaluate a student's blade design (blade.json) with the
steady BEM of turbine_aerodynamics (bemlib: a copy of taero.bem.steady and
taero.polars.lookup made by the build), for the blade design B assignments.

Design file (JSON):
    {"design_TSR": 7.0,                 tip-speed ratio the blade is designed for (-)
     "r_m":       [...],                section radii from the rotor axis (m), increasing
     "chord_m":   [...],                chord per section (m)
     "twist_deg": [...],                twist per section (deg; angle between chord line and
                                        rotor plane, positive toward feather)
     "airfoil":   ["S818", ...]}        airfoil per section, from the allowed list
Spec (assignment_<name>.yaml "design:"): B, R_m, r_hub_m, U_m_s, rho, nu, tsr_range, and the rules
(n_sections, chord_m, twist_deg, design_TSR as [low, high], airfoils).

Method
------
Annuli: each section's annulus reaches halfway to its neighbors; the first starts at the hub
radius, the last ends at the tip:  edges = [r_hub, (r_i + r_i+1)/2 ..., R],  dr = diff(edges).
Performance: steady BEM (Ning 2014 residual; Prandtl tip loss, Buhl high-induction
correction; taero.bem.steady) at the design wind speed U and rotor speed
Omega = lambda U / R over the tip-speed ratios of tsr_range, every section's polar at its
own Reynolds number (taero.polars.lookup on the XFOIL database).  Pitch 0 (the twist is the
whole blade angle):
    Cp(lambda) = P / (1/2 rho pi R^2 U^3),  peak Cp and its lambda from the grid, refined by
    a parabola through the best grid point and its neighbors.
Design point (the student's design_TSR): Cp there, the drop from the peak, and the
blade-root flap moment  M = sum F_n (r - r_hub) dr  (N m; F_n the normal force per span).
Shape: within each stretch of one airfoil, the chord does not increase outboard of that
stretch's maximum (a step up where the airfoil changes is allowed: the next airfoil's lower
design lift coefficient needs more chord -- the optimum blade has such steps).
Robustness band (only when the spec has `hidden_band`, i.e. on Gradescope; 3_support/docs/PLAN.md
decision 16): the mean Cp over n tip-speed ratios evenly spaced from (1 - w) to (1 + w) times
the stated design TSR,
    Cp_band = (1/n) sum_k Cp(lambda_d (1 - w + 2 w k / (n - 1))),   k = 0 ... n-1,
which rewards a blade that works well near its operating point, not only at its peak.
Angle of attack along the blade at the design point, against each section's design angle
(maximum CL/CD of its polar at its own Re; taero.bem.design.design_point_at) -- for figures.

Inputs: design dict, spec dict, polars {name: polar dict}.  Outputs: plain dicts.
Units: SI; deg.  Packages: numpy, scipy (through bemlib).
"""

import json

import numpy as np

from bemlib.lookup import at_reynolds, table_interpolants
from bemlib.steady import steady_bem

KEYS = {"design_TSR": "number", "r_m": "list", "chord_m": "list", "twist_deg": "list",
        "airfoil": "list"}


# ---------------------------------------------------------------------------
# 1. Rules (codes and numbers; the wording is in course.yaml messages design_*)
# ---------------------------------------------------------------------------
def parse(text):
    """The design dict from the file text, or (None, problem dict)."""
    try:
        d = json.loads(text)
    except ValueError as err:
        return None, {"code": "design_json_error", "error": str(err)}
    if not isinstance(d, dict):
        return None, {"code": "design_json_error", "error": "the file must hold one {...}"}
    return d, None


def violations(d, spec):
    """List of rule violations, each {"code", ...numbers}; empty when the design is valid."""
    out = []
    for k, kind in KEYS.items():
        if k not in d:
            out.append({"code": "design_missing_key", "key": k})
        elif kind == "list" and not isinstance(d[k], list):
            out.append({"code": "design_not_list", "key": k})
        elif kind == "number" and not isinstance(d[k], (int, float)):
            out.append({"code": "design_not_number", "key": k})
    if out:
        return out
    rules = spec["rules"]
    n = len(d["r_m"])
    lo, hi = rules["n_sections"]
    if not lo <= n <= hi:
        out.append({"code": "design_count", "n": n, "lo": lo, "hi": hi})
    for k in ("chord_m", "twist_deg", "airfoil"):
        if len(d[k]) != n:
            out.append({"code": "design_length", "key": k, "n": len(d[k]), "n_r": n})
    if out:
        return out
    try:
        arrs = {k: np.asarray(d[k], float) for k in ("r_m", "chord_m", "twist_deg")}
    except (TypeError, ValueError):
        return [{"code": "design_not_numbers"}]
    r = arrs["r_m"]
    if np.any(np.diff(r) <= 0):
        out.append({"code": "design_not_increasing"})
    ranges = {"r_m": (spec["r_hub_m"], spec["R_m"]), "chord_m": tuple(rules["chord_m"]),
              "twist_deg": tuple(rules["twist_deg"])}
    for k, (a, b) in ranges.items():
        bad = np.flatnonzero((arrs[k] < a) | (arrs[k] > b) | ~np.isfinite(arrs[k]))
        if bad.size:
            out.append({"code": "design_range", "key": k, "n_bad": int(bad.size), "n": n,
                        "lo": a, "hi": b, "section": int(bad[0]) + 1,
                        "value": float(arrs[k][bad[0]])})
    a, b = rules["design_TSR"]
    if not a <= d["design_TSR"] <= b:
        out.append({"code": "design_range", "key": "design_TSR", "n_bad": 1, "n": 1, "lo": a,
                    "hi": b, "section": 1, "value": float(d["design_TSR"])})
    for i, name in enumerate(d["airfoil"]):
        if name not in rules["airfoils"]:
            out.append({"code": "design_airfoil", "section": i + 1, "name": str(name),
                        "allowed": ", ".join(rules["airfoils"])})
            break
    return out


# ---------------------------------------------------------------------------
# 2. Performance with the BEM
# ---------------------------------------------------------------------------
def blade_dict(d, spec):
    """The design as a taero blade dict (module header: annuli)."""
    r = np.asarray(d["r_m"], float)
    edges = np.concatenate([[spec["r_hub_m"]], 0.5 * (r[1:] + r[:-1]), [spec["R_m"]]])
    return {"B": int(spec["B"]), "R": float(spec["R_m"]), "r_hub": float(spec["r_hub_m"]),
            "r_m": r.tolist(), "dr_m": np.diff(edges).tolist(),
            "chord_m": [float(c) for c in d["chord_m"]],
            "twist_deg": [float(t) for t in d["twist_deg"]], "airfoil": list(d["airfoil"])}


def evaluate(d, spec, polars, interpolants=None):
    """Performance of a valid design (module header).  Returns dict tsr, cp (curve), peak_cp,
    tsr_peak, cp_design, cp_drop, flap_moment_Nm, chord_monotonic, and the design point's
    r_m, alpha_deg, alpha_best_deg, Re (for the figures)."""
    bl = blade_dict(d, spec)
    U, R, rho, nu = spec["U_m_s"], spec["R_m"], spec["rho"], spec["nu"]
    itp = interpolants or {n: table_interpolants(polars[n]) for n in set(bl["airfoil"])}
    sec = [itp[n] for n in bl["airfoil"]]
    t0, t1, dt = spec["tsr_range"]
    tsr = np.arange(t0, t1 + 1e-9, dt)

    def run(lam):
        return steady_bem(bl, polars, U, lam * U / R, 0.0, rho, nu, None, sec)
    cp = np.array([run(lam)["Cp"] for lam in tsr])
    i = int(np.argmax(cp))
    peak, tpk = float(cp[i]), float(tsr[i])
    if 0 < i < tsr.size - 1:                       # parabola through the best three points
        y0, y1, y2 = cp[i - 1:i + 2]
        den = y0 - 2 * y1 + y2
        if den < 0:
            s = 0.5 * (y0 - y2) / den
            tpk = float(tsr[i] + s * dt)
            peak = float(y1 - 0.25 * (y0 - y2) * s)
    dp = run(float(d["design_TSR"]))
    band = spec.get("hidden_band")
    cp_band = None
    if band:                                        # Gradescope only (module header)
        w, nb = float(band["half_width"]), int(band["n"])
        lam_b = float(d["design_TSR"]) * np.linspace(1 - w, 1 + w, nb)
        cp_band = float(np.mean([run(lam)["Cp"] for lam in lam_b]))
    r = np.asarray(bl["r_m"])
    M = float(np.sum(np.asarray(dp["Fn_N_m"]) * (r - bl["r_hub"]) * np.asarray(bl["dr_m"])))
    c = np.asarray(bl["chord_m"])
    names = list(bl["airfoil"])
    monotonic = True
    start = 0
    for j in range(1, len(names) + 1):              # stretches of one airfoil
        if j == len(names) or names[j] != names[start]:
            seg = c[start:j]
            k = int(np.argmax(seg))
            monotonic &= bool(np.all(np.diff(seg[k:]) <= 1e-12))
            start = j
    best = []
    for s_, re_ in zip(sec, dp["Re_polar"]):
        fl, fd, lo, hi = at_reynolds(s_, re_)[0]
        a = np.arange(np.ceil(lo / 0.1) * 0.1, hi + 1e-9, 0.1)
        cl, cd = fl(a), fd(a)
        best.append(float(a[int(np.argmax(np.where(cl > 0, cl / cd, -np.inf)))]))
    return {"tsr": tsr.tolist(), "cp": cp.tolist(), "peak_cp": peak, "tsr_peak": tpk,
            "cp_band_mean": cp_band,
            "cp_design": float(dp["Cp"]), "cp_drop": peak - float(dp["Cp"]),
            "flap_moment_Nm": M, "chord_monotonic": monotonic,
            "r_m": r.tolist(), "alpha_deg": dp["alpha_deg"], "alpha_best_deg": best,
            "Re": dp["Re"], "chord_m": c.tolist(), "twist_deg": bl["twist_deg"]}
