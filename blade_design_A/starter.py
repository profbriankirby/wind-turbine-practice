"""
blade_design.py -- Blade design, Part A: the Glauert optimum rotor.

Your name:

Write the two functions below (the equations are in the assignment PDF).  You may use
numpy and scipy (for example scipy.optimize.brentq to solve for a).  Keep the function
names and arguments exactly as given: the grader calls them.
"""

import numpy as np


def glauert_optimum(lam_r):
    """Optimum axial induction a, tangential induction a' and inflow angle phi (rad) of an
    ideal rotor with wake rotation, at the local speed ratios lam_r.

    Equations:  (1 - a) (4 a - 1)^2 / (1 - 3 a) = lam_r^2,  1/4 < a < 1/3
                a' = (1 - 3 a) / (4 a - 1)
                phi = atan((1 - a) / (lam_r (1 + a')))
    Returns: a, ap, phi -- three 1-D numpy arrays, the same length as lam_r.
    """
    lam_r = np.atleast_1d(np.asarray(lam_r, dtype=float))
    a = np.zeros_like(lam_r)       # replace: solve for a at each lam_r
    ap = np.zeros_like(lam_r)      # replace
    phi = np.zeros_like(lam_r)     # replace
    return a, ap, phi


def design_geometry(TSR, r, R, B, cl_d, alpha_d, cap=None):
    """Chord (m) and twist (deg) of the optimum blade at tip-speed ratio TSR.

    Equations:  lam_r = TSR r / R;  a, phi from glauert_optimum(lam_r)
                F = (2/pi) acos(exp(-(B/2) (R - r) / (r sin(phi))))
                chord = 8 pi r F a sin(phi)^2 / ((1 - a) B cl_d cos(phi)),
                        limited to at most cap when cap is given
                twist = phi (in degrees) - alpha_d
    Returns: chord, twist -- two 1-D numpy arrays, the same length as r.
    """
    r = np.asarray(r, dtype=float)
    chord = np.zeros_like(r)       # replace
    twist = np.zeros_like(r)       # replace
    return chord, twist
