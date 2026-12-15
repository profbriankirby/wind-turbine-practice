"""
windpower.given -- the helpers the course hands out, shared by every module of the students'
package (docs/INTERFACE.md).  GIVEN: do not edit; the graders use this exact file.

  cp(table, lam, pitch_deg)    bilinear interpolation of a coefficient table over tip-speed
                               ratio and pitch, clipped to the table's edges (the helper of
                               controls C and D): between two table pitches the result is
                               linear in pitch
  table_value(table, key, lam, pitch_deg)   the same for any coefficient of the table
                               ("Cp", "CQ", "CT")
  load_sheet(path)             a turbine data sheet (data/turbines/<turbine>.json): a dict
  polar_at(polar, Re)          (CL(alpha), CD(alpha)) of an airfoil polar at Reynolds number
                               Re: each tabulated Re interpolated in alpha (deg) by pchip; a
                               multi-Re polar (the XFOIL database) blended linearly in log Re
                               between the two tables around Re (the nearest table outside the
                               range); a single-table polar (published wind-tunnel data) used as
                               it is.  The course's steady BEM uses exactly this lookup
                               (turbine_aerodynamics taero.polars.lookup), with
                               Re = sqrt(U^2 + (Omega r)^2) c / nu at each section
  load_rotor(path)             a rotor file (blade, polars, air): a dict

Units: tip-speed ratio (-), pitch and angle of attack in deg.  Packages: numpy; scipy for
polar_at only.
"""

import json

import numpy as np


def table_value(table, key, lam, pitch_deg):
    """Bilinear interpolation of table[key] at (lam, pitch_deg), clipped to the table.

    table: {"lambda": [...], "pitch_deg": [...], key: [[value at each pitch] for each
    lambda]}."""
    L = np.asarray(table["lambda"], float)
    B = np.asarray(table["pitch_deg"], float)
    C = np.asarray(table[key], float)
    x = min(max(float(lam), L[0]), L[-1])
    y = min(max(float(pitch_deg), B[0]), B[-1])
    i = int(np.clip(np.searchsorted(L, x) - 1, 0, L.size - 2))
    j = int(np.clip(np.searchsorted(B, y) - 1, 0, B.size - 2))
    tx = (x - L[i]) / (L[i + 1] - L[i])
    ty = (y - B[j]) / (B[j + 1] - B[j])
    return float((1 - tx) * (1 - ty) * C[i, j] + tx * (1 - ty) * C[i + 1, j]
                 + (1 - tx) * ty * C[i, j + 1] + tx * ty * C[i + 1, j + 1])


def cp(table, lam, pitch_deg):
    """Power coefficient at tip-speed ratio lam and pitch pitch_deg (deg)."""
    return table_value(table, "Cp", lam, pitch_deg)


def load_sheet(path):
    """A turbine data sheet as a dict."""
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _tables(polar):
    """[(Re, cl(alpha), cd(alpha)), ...] ascending in Re (only converged, usable tables)."""
    # scipy only here: the table helpers above need numpy alone (controls C and D install
    # numpy only)
    from scipy.interpolate import PchipInterpolator
    tabs = polar.get("tables")
    if tabs is None:
        tabs = [dict(polar, Re=None, converged=True)]
    out = []
    for t in tabs:
        if not t.get("converged", True) or not t.get("usable", True):
            continue
        a = np.asarray(t["alpha_deg"], float)
        out.append((t["Re"], PchipInterpolator(a, np.asarray(t["cl"], float)),
                    PchipInterpolator(a, np.asarray(t["cd"], float))))
    if not out:
        raise ValueError("polar %s has no converged table" % polar.get("name"))
    return sorted(out, key=lambda x: -1.0 if x[0] is None else x[0])


_CACHE = {}


def polar_at(polar, Re=None):
    """(CL(alpha), CD(alpha)) of the polar at Reynolds number Re: two functions of the angle
    of attack in deg (module header)."""
    key = id(polar)
    if key not in _CACHE:
        _CACHE[key] = (polar, _tables(polar))         # keep the polar alive with its tables
    tabs = _CACHE[key][1]
    if len(tabs) == 1 or tabs[0][0] is None:
        return tabs[0][1], tabs[0][2]
    Re = 1e6 if Re is None else Re                    # as the course's lookup
    res = np.array([t[0] for t in tabs], float)
    if Re <= res[0] or Re >= res[-1]:
        t = tabs[0] if Re <= res[0] else tabs[-1]
        return t[1], t[2]
    k = int(np.searchsorted(res, Re) - 1)
    w = (np.log(Re) - np.log(res[k])) / (np.log(res[k + 1]) - np.log(res[k]))
    a, b = tabs[k], tabs[k + 1]
    return (lambda x: (1 - w) * a[1](x) + w * b[1](x),
            lambda x: (1 - w) * a[2](x) + w * b[2](x))


def load_rotor(path):
    """A rotor file: {"name", "blade": {B, R, r_hub, r_m, dr_m, chord_m, twist_deg,
    airfoil}, "polars": {name: polar}, "air": {rho_kg_m3, nu_m2_s}}."""
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)
