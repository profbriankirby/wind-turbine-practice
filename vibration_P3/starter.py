"""
rotating_blade.py -- The Rotating Blade and the Campbell Diagram (P3: the small SG604x turbine).

Your name:

Write the five functions below: the centrifugal tension and geometric stiffness of a
rotating blade (geometric_stiffness); its flap and edge frequencies over a range of rotor speeds,
the Campbell diagram (blade_campbell); the Southwell coefficient of a mode (southwell); the
multi-blade (Coleman) transform of a 3-blade rotor on a tilting, yawing mount and its whirl
frequencies (coleman); and the crossings of the blade frequencies with the rotor harmonics in
the operating range (nP_crossings).  The rules are in your homework and in the docstrings.
This file is a module of your package windpower: keep it in your windpower folder.  You may
use numpy and scipy, and your own code from blade_modes.py (family N): copy the functions you
need into this file, so that Gradescope finds them.  Keep the function names and arguments
exactly as given (the hidden Gradescope cases pass other numbers).

Blade: stations r (m) from the blade root (0) to the tip; the root sits at the hub radius
r_h from the rotor axis, so a station is at R = r_h + r from the axis.  One Euler-Bernoulli
element per station interval with the MEAN of its two stations' m and EI (as family N); two
DOFs per node (deflection w, slope dw/dr), the root clamped.  Rotor speeds n in rpm; the
angular speed Omega = 2 pi n / 60 (rad/s).
"""

import numpy as np
from scipy.linalg import eig, eigh


def geometric_stiffness(r_m, m_kg_m, Omega_rad_s, r_hub_m):
    """Centrifugal tension and geometric stiffness of the blade spinning at Omega:
        T(r) = Omega^2 * integral from r to the tip of m(s) (r_h + s) ds    (N; zero at the tip)
    with each element's mean mass (so T is quadratic in r inside an element), and per element
        K_g,e = integral over the element of T(r) N'(r)^T N'(r) dr,
    N the Hermite cubic shape functions (xi = (r - r_a) / L_e):
        N = [1 - 3 xi^2 + 2 xi^3, L_e (xi - 2 xi^2 + xi^3), 3 xi^2 - 2 xi^3, L_e (xi^3 - xi^2)]
    (4-point Gauss-Legendre quadrature is exact), assembled along the blade.
    Returns {"T_N": the tension at the stations (list),
             "Kg": the full (2 n_stations) x (2 n_stations) matrix, root DOFs included}."""
    raise NotImplementedError


def blade_campbell(r_m, m_kg_m, EI_flap_Nm2, EI_edge_Nm2, r_hub_m, rpm, n_modes):
    """The rotating blade's lowest n_modes flap and edge frequencies (Hz) at each rotor
    speed in rpm, the root clamped:
        flap:  (K_EI,flap + K_g) phi = omega^2 M phi
        edge:  (K_EI,edge + K_g - Omega^2 M) phi = omega^2 M phi     (spin softening)
    M the consistent mass matrix (family N's element), f = omega / (2 pi), ascending.
    Returns {"f_flap_Hz": one row of n_modes values per rotor speed,
             "f_edge_Hz": the same for edge}."""
    raise NotImplementedError


def southwell(rpm, f_Hz):
    """Fit f^2 = f0^2 + S (n / 60)^2 by linear least squares (n in rpm, so n / 60 in
    revolutions per second and S dimensionless), to one mode's frequencies f (Hz) at the speeds n.
    Returns {"f0_Hz": sqrt of the intercept, "S": the slope}."""
    raise NotImplementedError


def coleman(m_q_kg, s_q_kgm, I_b_kgm2, k_q_N_m, J_tilt_kgm2, J_yaw_kgm2, k_tilt_Nm_rad,
            k_yaw_Nm_rad, Omega_rad_s, psi1_rad):
    """Three blades, one flap coordinate q_b each (modal mass m_q, first moment s_q =
    int m phi R dr, blade inertia I_b = int m R^2 dr, modal stiffness k_q), at azimuths
    psi_b = psi_1 + 2 pi (b - 1) / 3, on a mount that tilts (alpha) and yaws (gamma) with
    inertias J_tilt, J_yaw and springs k_tilt, k_yaw.  Build M(psi), C(psi), K(psi) in the
    rotating coordinates [q1, q2, q3, alpha, gamma] from the equations in your homework, then
    the multi-blade coordinates z = [q0, qc, qs, alpha, gamma]:
        q_b = q0 + qc cos psi_b + qs sin psi_b:   x = T1 z,  T2, T3 the derivatives' matrices,
        M_B = T1^-1 M T1,  C_B = T1^-1 (2 Omega M T2 + C T1),
        K_B = T1^-1 (Omega^2 M T3 + Omega C T2 + K T1).
    Frequencies: the eigenvalues of [[0, I], [-M_B^-1 K_B, -M_B^-1 C_B]], f = |Im lambda| / (2 pi),
    the five positive ones in ascending order.
    Returns {"M_B", "C_B", "K_B": 5x5 lists of lists, "f_Hz": 5 values}."""
    raise NotImplementedError


def nP_crossings(rpm, f_Hz, harmonics, rpm_min, rpm_max):
    """Crossings of the frequency curves f_Hz (one row per rotor speed in rpm, one
    column per curve) with the lines h n / 60 (Hz) for each harmonic h: where
    d(n) = f(n) - h n / 60 changes sign between two rows (or is zero at a row), linear
    interpolation n* = n_i - d_i (n_(i+1) - n_i) / (d_(i+1) - d_i); keep rpm_min <= n* <= rpm_max.
    Returns {"rpm": crossing speeds, "curve": their column (0 = first),
             "harmonic": their h}, sorted by speed, then curve, then harmonic."""
    raise NotImplementedError
