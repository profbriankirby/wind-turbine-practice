"""
blade_design.py -- Blade design, Part A: the Glauert optimum rotor.

Your name:

Write the two functions below (the equations are in the module's PDF).  You may use
numpy and scipy (for example scipy.optimize.brentq to solve for a).  Keep the function
names and arguments exactly as given: the grader calls them.
"""

import numpy as np


def glauert_optimum(lam_r):
    """Optimum axial induction a, tangential induction a' and inflow angle phi
    (rad) of an ideal rotor with wake rotation, at the local speed ratios lam_r.

    Inputs (from the interface table):
      lam_r (float or list of n floats): local speed ratios lambda_r = lambda r/R

    Equations:  (1 - a) (4 a - 1)^2 / (1 - 3 a) = lam_r^2,  1/4 < a < 1/3
                a' = (1 - 3 a) / (4 a - 1)
                phi = atan((1 - a) / (lam_r (1 + a')))

    Tuple elements, in order (as the grader names them):
      a (array of n floats): optimum axial induction factor a (1/4 < a < 1/3)
      ap (array of n floats): optimum tangential induction factor a'
      phi_rad (array of n floats, rad): inflow angle phi

    Returns (from the interface table):
      A tuple (a, ap, phi) of three 1-D numpy arrays, each as long as lam_r.
      Tuple elements, in order (as the grader names them):
        a (array of n floats): optimum axial induction factor a (1/4 < a < 1/3)
        ap (array of n floats): optimum tangential induction factor a'
        phi_rad (array of n floats, rad): inflow angle phi"""
    lam_r = np.atleast_1d(np.asarray(lam_r, dtype=float))
    a = np.zeros_like(lam_r)       # replace: solve for a at each lam_r
    ap = np.zeros_like(lam_r)      # replace
    phi = np.zeros_like(lam_r)     # replace
    return a, ap, phi


def design_geometry(TSR, r, R, B, cl_d, alpha_d, cap=None):
    """Chord (m) and twist (deg) of the optimum blade at tip-speed ratio TSR.

    Inputs (from the interface table):
      TSR (float): design tip-speed ratio lambda
      r (list of n floats, m): radius r of each blade station
      R (float, m): tip radius R
      B (int): number of blades B
      cl_d (float or list of n floats): design lift coefficient C_L,d at each station
      alpha_d (float or list of n floats, deg): design angle of attack alpha_d at each station
      cap (float or None, m): largest allowed chord (None: no limit)

    Equations:  lam_r = TSR r / R;  a, phi from glauert_optimum(lam_r)
                F = (2/pi) acos(exp(-(B/2) (R - r) / (r sin(phi))))
                chord = 8 pi r F a sin(phi)^2 / ((1 - a) B cl_d cos(phi)),
                        limited to at most cap when cap is given
                twist = phi (in degrees) - alpha_d

    Tuple elements, in order (as the grader names them):
      chord_m (array of n floats, m): chord c of the optimum blade (with the tip-loss factor
          F)
      twist_deg (array of n floats, deg): twist theta = phi - alpha_d

    Returns (from the interface table):
      A tuple (chord, twist) of two 1-D numpy arrays, each as long as r.
      Tuple elements, in order (as the grader names them):
        chord_m (array of n floats, m): chord c of the optimum blade (with the tip-loss factor
            F)
        twist_deg (array of n floats, deg): twist theta = phi - alpha_d"""
    r = np.asarray(r, dtype=float)
    chord = np.zeros_like(r)       # replace
    twist = np.zeros_like(r)       # replace
    return chord, twist
