"""
taero.polars.lookup -- lift and drag of a section at its own Reynolds number, from a polar
with several Re tables (the XFOIL database, POLARS = xfoil), and the interpolants used by
the BEM for single-table polars.

Purpose
-------
A blade section's polar depends on Re = W c / nu.  The XFOIL database holds each airfoil at
Re = 1e4 ... 1e7 (scripts/01b_xfoil_polars.py); a section uses the tables around its own
Re, so one database serves a 3-m and a 280-m rotor alike.

Method
------
Tables: the converged and usable tables of the airfoil (usable: the XFOIL data cover
alpha <= 0 to >= 6 deg, the attached-flow working range), ascending in Re; each one interpolated in
alpha by pchip (as MATLAB).  At a section Reynolds number Re_s, with Re_k <= Re_s <= Re_k+1:
    w = (log Re_s - log Re_k) / (log Re_k+1 - log Re_k)
    CL(alpha) = (1 - w) CL_k(alpha) + w CL_k+1(alpha),   CD likewise
(linear in log Re: lift and drag change about evenly per decade of Re).  Outside the
tabulated range the nearest table is used (no extrapolation) and the section is flagged.
The data range of the blend (used to count sections outside the XFOIL data) is the
intersection of the two tables' ranges.
Section Reynolds number: the BEM uses the speed without induction,
    Re_s = sqrt(U^2 + (Omega r)^2) c / nu
(as CCBlade, Ning 2014): known before the BEM iteration, and within a few per cent of the
induced speed W at normal operation -- a small change in log Re.

Inputs: polar dicts (single table: alpha_deg, cl, cd, lo_deg, hi_deg; multi-Re: tables).
Outputs: interpolant tuples (cl(alpha), cd(alpha), lo_deg, hi_deg) and flags.
Packages: numpy, scipy.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator


def table_interpolants(polar):
    """[(Re, cl(alpha), cd(alpha), lo, hi), ...] ascending in Re for a multi-Re polar (only
    converged tables); [(None, ...)] for a single-table polar."""
    tabs = polar.get("tables")
    if tabs is None:
        tabs = [dict(polar, Re=None, converged=True)]
    out = []
    for t in tabs:
        if not t.get("converged", True) or not t.get("usable", True):
            continue                      # failed, or too short an angle range
        a = np.asarray(t["alpha_deg"], float)
        out.append((t["Re"], PchipInterpolator(a, np.asarray(t["cl"], float)),
                    PchipInterpolator(a, np.asarray(t["cd"], float)),
                    float(t.get("lo_deg", -180.0)), float(t.get("hi_deg", 180.0))))
    if not out:
        raise ValueError("polar %s has no converged table" % polar.get("name"))
    return sorted(out, key=lambda x: -1.0 if x[0] is None else x[0])


def at_reynolds(tables, Re):
    """Interpolant tuple (cl(alpha), cd(alpha), lo, hi) at Reynolds number Re (module
    header), and a flag: True when Re lies outside the tabulated range."""
    if len(tables) == 1 or tables[0][0] is None:
        t = tables[0]
        return (t[1], t[2], t[3], t[4]), False
    res = np.array([t[0] for t in tables], float)
    if Re <= res[0] or Re >= res[-1]:
        t = tables[0] if Re <= res[0] else tables[-1]
        return (t[1], t[2], t[3], t[4]), not np.isclose(Re, t[0])
    k = int(np.searchsorted(res, Re) - 1)
    w = (np.log(Re) - np.log(res[k])) / (np.log(res[k + 1]) - np.log(res[k]))
    a, b = tables[k], tables[k + 1]

    def cl(x):
        return (1 - w) * a[1](x) + w * b[1](x)

    def cd(x):
        return (1 - w) * a[2](x) + w * b[2](x)
    return (cl, cd, max(a[3], b[3]), min(a[4], b[4])), False


def coefficients(polar, alpha_deg, Re=None):
    """CL, CD of a polar at angles alpha (deg) and Reynolds number Re (module header)."""
    (fl, fd, _, _), _ = at_reynolds(table_interpolants(polar), Re if Re else 1e6)
    a = np.asarray(alpha_deg, float)
    return fl(a), fd(a)
