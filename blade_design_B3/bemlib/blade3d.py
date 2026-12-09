"""
taero.geometry.blade3d -- the 3-D surface of a blade from its design (radii, chord, twist,
airfoil per section) and the airfoils' coordinates: each section's airfoil, scaled by its
chord and turned by its twist about the pitch axis, placed at its radius (a straight blade:
no prebend, sweep or cone).  Used for wireframe figures (taero.geometry.wireframe), here and
on the courseware's design tool pages (copied by the courseware build).

Coordinates (rotor-plane frame of one blade, right-handed, m):
    x   axial, downwind (along the wind)
    y   tangential, the direction in which the blade moves
    z   radial, root to tip along the pitch axis
Section (airfoil) coordinates, per unit chord: xc from the leading edge (0) to the trailing
edge (1), yc normal to the chord, positive on the upper (suction) surface.  The twist theta
is the angle between the chord line and the rotor plane, positive toward feather (leading
edge turned into the wind), as in taero.bem.steady (alpha = phi - theta - pitch).
With theta = 0 the chord lies in the rotor plane, leading edge ahead (+y), suction side
downwind (+x).  Turning by theta toward feather moves the leading edge upwind (-x):
    chord direction (LE -> TE):     s = ( sin theta, -cos theta, 0)
    suction-side normal:            n = ( cos theta,  sin theta, 0)
    point:  P = r e_z + c [ (xc - a) s + yc n ]
     x = c [ (xc - a) sin theta + yc cos theta ]
     y = c [-(xc - a) cos theta + yc sin theta ]
     z = r
with a the pitch-axis position as a fraction of chord from the leading edge (default 0.25;
the design files carry no pitch-axis data -- a choice for the figure, not a design result).
Every airfoil is resampled to the same points (cosine spacing in xc, finer at the leading
and trailing edges), so point k of one section joins point k of the next: the spanwise
lines of the wireframe, a ruled loft between sections (also across a change of airfoil).

Airfoil coordinates: Selig format text files (a title line, then x y pairs from the
trailing edge over the upper surface to the leading edge and back along the lower
surface), from NREL via airfoiltools.com and the UIUC Airfoil Coordinates Database
(data/airfoils/coords, data/matlab_suite/airfoils/coords; sources in data/sources.json).
Inputs/outputs: plain lists and dicts (JSON-ready).  Units: m, deg.
Packages: numpy.
"""

import numpy as np

N_SIDE = 31          # points per surface after resampling (both surfaces share the LE)


# ---------------------------------------------------------------------------
# 1. Airfoil coordinates
# ---------------------------------------------------------------------------
def parse_selig(text):
    """(x, y) arrays of a Selig-format coordinate file's text (module header); lines that
    are not two numbers (the title, blank lines) are skipped."""
    pts = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) != 2:
            continue
        try:
            pts.append((float(parts[0]), float(parts[1])))
        except ValueError:
            continue
    xy = np.array(pts)
    return xy[:, 0], xy[:, 1]


def resample(x, y, n_side=N_SIDE):
    """The airfoil (x, y) normalized to unit chord and resampled at cosine-spaced
    xc = (1 - cos(pi k / (n - 1))) / 2 on both surfaces.  Returns dict xc, yc: a closed
    outline TE -> upper -> LE -> lower -> TE (2 n_side - 1 points).
    Normalization: the leading edge is the point of smallest x, the trailing edge the
    midpoint of the first and last points; the outline is shifted, turned and scaled so the
    chord line (LE -> TE) runs from (0, 0) to (1, 0) -- some files put the TE slightly off
    y = 0, which would otherwise tilt every section by a fraction of a degree.
    Linear interpolation on each surface."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    i = int(np.argmin(x))
    tx, ty = 0.5 * (x[0] + x[-1]) - x[i], 0.5 * (y[0] + y[-1]) - y[i]
    c, g = np.hypot(tx, ty), np.arctan2(ty, tx)               # chord, chord-line angle
    dx, dy = x - x[i], y - y[i]
    xn = (dx * np.cos(g) + dy * np.sin(g)) / c                # turn by -g, scale by 1/c
    yn = (-dx * np.sin(g) + dy * np.cos(g)) / c
    up_x, up_y = xn[:i + 1][::-1], yn[:i + 1][::-1]          # LE -> TE, upper surface
    lo_x, lo_y = xn[i:], yn[i:]                                # LE -> TE, lower surface
    xs = 0.5 * (1.0 - np.cos(np.pi * np.arange(n_side) / (n_side - 1)))
    order_u, order_l = np.argsort(up_x), np.argsort(lo_x)
    yu = np.interp(xs, up_x[order_u], up_y[order_u])
    yl = np.interp(xs, lo_x[order_l], lo_y[order_l])
    xc = np.concatenate([xs[::-1], xs[1:]])
    yc = np.concatenate([yu[::-1], yl[1:]])
    return {"xc": xc.tolist(), "yc": yc.tolist()}


# ---------------------------------------------------------------------------
# 2. Blade surface
# ---------------------------------------------------------------------------
def blade_surface(r_m, chord_m, twist_deg, airfoil, coords, pitch_axis=0.25):
    """The blade's sections in the rotor-plane frame (module header).
    coords: {airfoil name: resample(...) output}.
    Returns dict x, y, z (lists of n_sections lists of points, m), airfoil (names),
    r_m, chord_m, twist_deg, pitch_axis."""
    r = np.asarray(r_m, float)[:, None]
    c = np.asarray(chord_m, float)[:, None]
    th = np.radians(np.asarray(twist_deg, float))[:, None]
    xc = np.array([coords[n]["xc"] for n in airfoil]) - pitch_axis
    yc = np.array([coords[n]["yc"] for n in airfoil])
    x = c * (xc * np.sin(th) + yc * np.cos(th))
    y = c * (-xc * np.cos(th) + yc * np.sin(th))
    z = np.broadcast_to(r, x.shape)
    return {"x": x.tolist(), "y": y.tolist(), "z": z.tolist(), "airfoil": list(airfoil),
            "r_m": r[:, 0].tolist(), "chord_m": c[:, 0].tolist(),
            "twist_deg": list(map(float, twist_deg)), "pitch_axis": float(pitch_axis)}
