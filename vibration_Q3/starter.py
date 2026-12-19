"""
forced_response.py -- Forced Response and Dynamic Loads (Q3: the small SG604x turbine).

Your name:

Write the six functions below: the tower's 1P response to a rotor mass imbalance
(imbalance_response); the 1P moment of a blade pitched off its partners (pitch_imbalance); the
aerodynamic damping of the fore-aft mode (aero_damping); Newmark time integration of modal
equations under a load history (newmark_modal); the dynamic amplification of fatigue, flexible
against rigid tower (dynamic_amplification); and the lifetime re-check of the tower-base weld
(lifetime_recheck).  The rules are in your homework and in the docstrings; each docstring lists
every input and every returned key with its unit.  This file is a module of your package
windpower: keep it in your windpower folder.  You may use numpy and scipy, and your own code
from earlier families (e.g. your rainflow counting from sizing I): copy the functions you need
into this file, so that Gradescope finds them.  Keep the function names and arguments exactly as
given (the hidden Gradescope cases pass other numbers).

A tower mode is a one-degree-of-freedom modal system: coordinate x = the tower-top deflection
(m), modal mass m* (kg), omega = 2 pi f (rad/s), k* = m* omega^2, c = 2 zeta m* omega.
"""

import numpy as np


def imbalance_response(rpm, dS_kgm, f_Hz, m_modal_kg, zeta):
    """Steady 1P response of the side-side mode to a mass imbalance.
    Inputs:  rpm (list of n floats, rpm): rotor speeds n;  dS_kgm (float, kg m): residual first
             mass moment;  f_Hz (float, Hz) and m_modal_kg (float, kg): the mode;  zeta (float).
    Physics: Omega = 2 pi n / 60;  F = dS Omega^2;  r = Omega / omega;
             DAF = 1 / sqrt((1 - r^2)^2 + (2 zeta r)^2);  x = F / k* x DAF.
    Returns {"F_N": list of n (N), "DAF": list of n, "x_m": list of n (m)}."""
    raise NotImplementedError


def pitch_imbalance(rho, R_m, U_m_s, dCT_dbeta_per_rad, dtheta_deg, r_T_m, n_blades):
    """The 1P moment of one blade pitched d_theta off its partners.
    Inputs:  rho (kg/m^3), R_m (m), U_m_s (m/s), dCT_dbeta_per_rad (1/rad): the rotor's thrust
             coefficient's pitch slope, dtheta_deg (deg), r_T_m (m): the blade's center of
             thrust, n_blades (int).
    Physics: dT_b = (1/2) rho pi R^2 U^2 (dC_T/dbeta) d_theta / N_b (d_theta in rad);  M = dT_b r_T.
    Returns {"dT_blade_N": float (N), "M_1P_Nm": float (N m)}."""
    raise NotImplementedError


def aero_damping(lambda_, CT, U_m_s, Omega_rad_s, R_m, rho, m_modal_kg, f_Hz):
    """Aerodynamic damping of the fore-aft mode (frozen wake, constant speed and pitch).
    Inputs:  lambda_ (list of n floats) and CT (list of n floats): the thrust coefficient's
             table row; U_m_s (m/s), Omega_rad_s (rad/s), R_m (m), rho (kg/m^3); m_modal_kg (kg)
             and f_Hz (Hz): the fore-aft mode.
    Physics: lambda = Omega R / U; C_T and dC_T/dlambda by numpy.interp (central difference,
             step 0.01); dT/dU = rho pi R^2 U [C_T - (lambda / 2) dC_T/dlambda];
             zeta = (dT/dU) / (2 m* omega).
    Returns {"lambda", "CT", "dCT_dlambda", "dTdU_N_s_m" (N s/m), "zeta_aero"} (floats)."""
    raise NotImplementedError


def newmark_modal(t_s, F_N, m_kg, f_Hz, zeta, x0, v0):
    """Newmark-beta, average acceleration (gamma = 1/2, beta = 1/4), for k decoupled
    modal equations m x'' + c x' + k x = F(t).
    Inputs:  t_s (list of n floats, s; constant step); F_N (n floats, or n lists of k floats, N);
             m_kg, f_Hz, zeta, x0 (m), v0 (m/s): a float each, or a list of k floats.
    Physics: a_0 = (F_0 - c v_0 - k x_0) / m;  k^ = k + 2c/dt + 4m/dt^2;
             F^ = F_(n+1) + m (4 x_n/dt^2 + 4 v_n/dt + a_n) + c (2 x_n/dt + v_n);  x_(n+1) = F^/k^;
             v_(n+1) = 2 (x_(n+1) - x_n)/dt - v_n;  a_(n+1) = 4 (x_(n+1) - x_n)/dt^2 - 4 v_n/dt - a_n.
    Returns {"x_m": n lists of k floats (m)}."""
    raise NotImplementedError


def dynamic_amplification(M_qs_Nm, M_dyn_Nm, m, n_eq):
    """Damage-equivalent loads of the rigid and flexible moment histories.
    Inputs:  M_qs_Nm, M_dyn_Nm (lists of n floats, N m): moments of the same wind; m (float):
             S-N slope; n_eq (float): equivalent cycles.
    Physics: rainflow as in sizing I (ASTM E1049 three-point method; residue and starting-point
             cycles count 0.5); DEL = (sum n_i S_i^m / N_eq)^(1/m).
    Returns {"DEL_qs_Nm": float, "DEL_dyn_Nm": float (N m), "ratio": DEL_dyn / DEL_qs}."""
    raise NotImplementedError


def lifetime_recheck(DEL_bins_Nm, probs, n_eq_10min, life_years, W_m3, dsigma_C_Pa, m,
                     gamma_F, gamma_M):
    """Miner damage of a welded section over the design life.
    Inputs:  DEL_bins_Nm (list of b floats, N m; each for n_eq_10min cycles per 10 minutes),
             probs (list of b floats), n_eq_10min (float), life_years (years), W_m3 (m^3),
             dsigma_C_Pa (Pa, at 2e6 cycles), m (float), gamma_F, gamma_M (floats).
    Physics: S_i = gamma_F DEL_i / W;  N_i = 2e6 (dsigma_C / (gamma_M S_i))^m;
             D = sum p_i (life_years x 365.25 x 24 x 6) n_eq / N_i;  life = life_years / D.
    Returns {"damage": float, "life_years": float (years)}."""
    raise NotImplementedError
