"""
taero.geometry.wireframe -- a wireframe figure of a blade (taero.geometry.blade3d surface)
seen from four directions, all to true scale (equal axes, orthographic projection):

  (a) an oblique 3-D view (projection angles VIEW_TURN_DEG, VIEW_TILT_DEG; drawn on plain
      2-D axes by project(), so it needs no 3-D toolkit and keeps its scale)
  (b) seen from upwind, looking downwind along the rotor axis: the planform (the chord
      distribution as it sweeps the rotor disk)
  (c) seen from ahead of the moving blade, looking at the leading edge: thickness and how
      far the twisted sections reach upwind and downwind
  (d) seen from the tip, looking toward the root: every section outline, showing the twist
      (sections turn from a large angle at the root to near the rotor plane at the tip)

Wireframe: the outline of every section (colored by airfoil) and spanwise lines through the
same chordwise points of neighboring sections (gray; leading and trailing edges darker).
Frame and conventions: taero.geometry.blade3d (x downwind, y direction of motion, z root to
tip).  Pure plotting: takes the surface dict, returns a matplotlib figure (no file I/O), so
the courseware's design tool pages draw the same figure in the browser.
Packages: numpy, matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt

SPAN_EVERY = 5          # spanwise lines through every 5th chordwise point (plus LE, TE)
VIEW_TURN_DEG = 35.0    # oblique view: turn of the eye about the direction of motion (deg)
VIEW_TILT_DEG = 30.0    # oblique view: tilt of the eye toward the downwind side (deg)


def project(x, y, z, turn_deg=VIEW_TURN_DEG, tilt_deg=VIEW_TILT_DEG):
    """Screen coordinates (u to the right, v up the page; m) of blade points for the
    oblique view (orthographic, so true scale along any line parallel to the screen).
    Start from the planform view (b): eye upwind, u = z (root left, tip right), v = y
    (leading edge up), x pointing away from the eye.  Turn the blade about the y axis by
    `turn` (the tip swings away from the eye), then tilt it about the new horizontal screen
    axis by `tilt` (the downwind side comes up):
        z' =  z cos(turn) + x sin(turn)          (horizontal, after the turn)
        x' = -z sin(turn) + x cos(turn)          (depth, after the turn)
        u  =  z'
        v  =  y cos(tilt) + x' sin(tilt)
    turn = tilt = 0 gives view (b); sections (z constant) then show as their thickness in u
    and their chord and twist in v."""
    tr, tl = np.radians(turn_deg), np.radians(tilt_deg)
    x, y, z = (np.asarray(q, float) for q in (x, y, z))
    u = z * np.cos(tr) + x * np.sin(tr)
    depth = -z * np.sin(tr) + x * np.cos(tr)
    v = y * np.cos(tl) + depth * np.sin(tl)
    return u, v


def _colors(names, palette=None):
    """{airfoil: color}: a fixed color per airfoil in order of first appearance."""
    order = list(dict.fromkeys(names))
    pal = palette or ["C0", "C1", "C2", "C4", "C5", "C6"]
    return {n: pal[i % len(pal)] for i, n in enumerate(order)}


def _lines(s):
    """Arrays x, y, z (sections x points), the spanwise-line point indices, the LE index."""
    x, y, z = (np.asarray(s[k]) for k in ("x", "y", "z"))
    n_pts = x.shape[1]
    le = (n_pts - 1) // 2                                     # leading-edge point
    idx = sorted(set(list(range(0, n_pts, SPAN_EVERY)) + [0, le, n_pts - 1]))
    return x, y, z, idx, le


def _draw(ax, a, b, s, idx, le, col):
    """Section outlines (by airfoil color) and spanwise lines of projected coordinates."""
    for i, n in enumerate(s["airfoil"]):
        ax.plot(a[i], b[i], color=col[n], lw=0.9)
    edge = (0, le, a.shape[1] - 1)
    for k in idx:
        ax.plot(a[:, k], b[:, k], color="0.25" if k in edge else "0.65",
                lw=0.9 if k in edge else 0.5)


def wireframe_figure(s, title="", note="", palette=None):
    """The four-view wireframe figure of surface s (module header); returns the figure."""
    x, y, z, idx, le = _lines(s)
    col = _colors(s["airfoil"], palette)
    fig = plt.figure(figsize=(13, 9.6))
    gs = fig.add_gridspec(3, 2, width_ratios=[3.0, 1.0], height_ratios=[1.3, 1, 1],
                          hspace=0.45, wspace=0.18, top=0.88 if note else 0.92,
                          bottom=0.06, left=0.06, right=0.98)
    if title:
        fig.suptitle(title, fontsize=13, y=0.985)
    if note:
        fig.text(0.06, 0.95, note, fontsize=8.5, va="top", wrap=True)

    # (a) oblique view
    ax = fig.add_subplot(gs[0, :])
    u, v = project(x, y, z)
    _draw(ax, u, v, s, idx, le, col)
    for i, dx in ((0, -8), (-1, 8)):
        ax.annotate("r = %.2f m" % z[i, 0], (u[i, le], v[i, le]), fontsize=8,
                    ha="right" if dx < 0 else "left", xytext=(dx, 4),
                    textcoords="offset points")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("(a) Oblique view, to scale: the planform view (b) turned %g deg about the "
                 "direction of motion and tilted %g deg (leading edge up, root left)"
                 % (VIEW_TURN_DEG, VIEW_TILT_DEG), fontsize=10)

    # (b) seen from upwind: the y - z plane
    ax = fig.add_subplot(gs[1, 0])
    _draw(ax, z, y, s, idx, le, col)
    ax.set_aspect("equal")
    ax.set(xlabel="radius z (m)", ylabel="y, direction of motion (m)")
    ax.set_title("(b) Seen from upwind (looking downwind along the rotor axis): the "
                 "planform; leading edge on top", fontsize=10)
    ax.grid(alpha=0.25)

    # (c) seen from ahead of the blade: the x - z plane
    ax = fig.add_subplot(gs[2, 0])
    _draw(ax, z, x, s, idx, le, col)
    ax.set_aspect("equal")
    ax.set(xlabel="radius z (m)", ylabel="x, downwind (m)")
    ax.set_title("(c) Seen from ahead of the moving blade (looking at the leading edge): "
                 "thickness and twist; wind from below", fontsize=10)
    ax.grid(alpha=0.25)

    # (d) seen from the tip: the x - y plane, every section outline
    ax = fig.add_subplot(gs[1:, 1])
    for i, n in enumerate(s["airfoil"]):
        ax.plot(x[i], y[i], color=col[n], lw=0.9)
    ax.plot(x[:, le], y[:, le], "o", color="0.25", ms=2)
    ax.axvline(0, color="0.6", lw=0.6, ls=":")
    ax.set_aspect("equal")
    ax.set(xlabel="x, downwind (m)", ylabel="y, direction of motion (m)")
    ax.set_title("(d) Seen from the tip: section\noutlines (dots: leading edges);\nrotor "
                 "plane dotted, wind left to right", fontsize=10)
    ax.grid(alpha=0.25)
    for n, c in col.items():
        ax.plot([], [], color=c, lw=2, label=n)
    ax.legend(fontsize=8, title="airfoil", title_fontsize=8, loc="best")
    return fig
