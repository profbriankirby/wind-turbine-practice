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

    Inputs (from the interface table):
      rpm (list of n floats, rpm): rotor speeds n
      dS_kgm (float, kg m): residual first mass moment of the rotor (the imbalance)
      f_Hz (float, Hz): natural frequency of the tower's side-side mode
      m_modal_kg (float, kg): its modal mass, with the tower-top deflection as the coordinate
      zeta (float): its damping ratio

    Physics: Omega = 2 pi n / 60;  F = dS Omega^2;  r = Omega / omega;
             DAF = 1 / sqrt((1 - r^2)^2 + (2 zeta r)^2);  x = F / k* x DAF.

    Returns (from the interface table):
      A dict with the keys:
        F_N (list of n floats, N): imbalance force Delta S Omega^2 at each speed
        DAF (list of n floats): dynamic amplification factor at each speed
        x_m (list of n floats, m): steady amplitude of the tower-top deflection at each speed"""
    raise NotImplementedError


def pitch_imbalance(rho, R_m, U_m_s, dCT_dbeta_per_rad, dtheta_deg, r_T_m, n_blades):
    """The 1P moment of one blade pitched d_theta off its partners.

    Inputs (from the interface table):
      rho (float, kg/m^3): air density
      R_m (float, m): rotor radius
      U_m_s (float, m/s): wind speed
      dCT_dbeta_per_rad (float, 1/rad): slope of the rotor's thrust coefficient with pitch
      dtheta_deg (float, deg): pitch error of the one blade
      r_T_m (float, m): radius of the blade's center of thrust
      n_blades (int): number of blades

    Physics: dT_b = (1/2) rho pi R^2 U^2 (dC_T/dbeta) d_theta / N_b (d_theta in rad);  M = dT_b r_T.

    Returns (from the interface table):
      A dict with the keys:
        dT_blade_N (float, N): the mis-pitched blade's change of thrust
        M_1P_Nm (float, N m): the rotating moment it makes (1P tilt and yaw)"""
    raise NotImplementedError


def aero_damping(lambda_, CT, U_m_s, Omega_rad_s, R_m, rho, m_modal_kg, f_Hz):
    """Aerodynamic damping of the fore-aft mode (frozen wake, constant speed and pitch).

    Inputs (from the interface table):
      lambda_ (list of n floats): tip-speed ratios of the table
      CT (list of n floats): thrust coefficients at those ratios (the operating pitch)
      U_m_s (float, m/s): wind speed
      Omega_rad_s (float, rad/s): rotor speed
      R_m (float, m): rotor radius
      rho (float, kg/m^3): air density
      m_modal_kg (float, kg): modal mass of the fore-aft mode
      f_Hz (float, Hz): its natural frequency

    Physics: lambda = Omega R / U; C_T and dC_T/dlambda by numpy.interp (central difference,
             step 0.01); dT/dU = rho pi R^2 U [C_T - (lambda / 2) dC_T/dlambda];
             zeta = (dT/dU) / (2 m* omega).

    Returns (from the interface table):
      A dict with the keys:
        lambda (float): the operating tip-speed ratio Omega R/U
        CT (float): C_T at that ratio (linear interpolation)
        dCT_dlambda (float): its slope (central difference, step 0.01)
        dTdU_N_s_m (float, N s/m): thrust change per wind-speed change at constant rotor speed
            and pitch
        zeta_aero (float): aerodynamic damping ratio of the fore-aft mode"""
    raise NotImplementedError


def newmark_modal(t_s, F_N, m_kg, f_Hz, zeta, x0, v0):
    """Newmark-beta, average acceleration (gamma = 1/2, beta = 1/4), for k decoupled
    modal equations m x'' + c x' + k x = F(t).

    Inputs (from the interface table):
      t_s (list of n floats, s): equally spaced times
      F_N (list of n floats, or n lists of k floats, N): modal force of each of the k modes at
          each time
      m_kg (float or list of k floats, kg): modal masses
      f_Hz (float or list of k floats, Hz): natural frequencies
      zeta (float or list of k floats): damping ratios
      x0 (float or list of k floats, m): initial displacements
      v0 (float or list of k floats, m/s): initial velocities

    Physics: a_0 = (F_0 - c v_0 - k x_0) / m;  k^ = k + 2c/dt + 4m/dt^2;
             F^ = F_(n+1) + m (4 x_n/dt^2 + 4 v_n/dt + a_n) + c (2 x_n/dt + v_n);  x_(n+1) = F^/k^;
             v_(n+1) = 2 (x_(n+1) - x_n)/dt - v_n;  a_(n+1) = 4 (x_(n+1) - x_n)/dt^2 - 4 v_n/dt - a_n.

    Returns (from the interface table):
      A dict with the keys:
        x_m (n lists of k floats, m): modal displacement of each mode at each time"""
    raise NotImplementedError


def dynamic_amplification(M_qs_Nm, M_dyn_Nm, m, n_eq):
    """Damage-equivalent loads of the rigid and flexible moment histories.

    Inputs (from the interface table):
      M_qs_Nm (list of n floats, N m): the rigid (quasi-static) moment history
      M_dyn_Nm (list of n floats, N m): the flexible (dynamic) moment history of the same wind
      m (float): S-N slope of the damage-equivalent load
      n_eq (float): equivalent number of cycles

    Physics: rainflow as in sizing I (ASTM E1049 three-point method; residue and starting-point
             cycles count 0.5); DEL = (sum n_i S_i^m / N_eq)^(1/m).

    Returns (from the interface table):
      A dict with the keys:
        DEL_qs_Nm (float, N m): damage-equivalent load of the rigid history
        DEL_dyn_Nm (float, N m): damage-equivalent load of the flexible history
        ratio (float): DEL_dyn / DEL_qs, the dynamic amplification of fatigue"""
    raise NotImplementedError


def lifetime_recheck(DEL_bins_Nm, probs, n_eq_10min, life_years, W_m3, dsigma_C_Pa, m,
                     gamma_F, gamma_M):
    """Miner damage of a welded section over the design life.

    Inputs (from the interface table):
      DEL_bins_Nm (list of b floats, N m): damage-equivalent moment of each wind bin,
          n_eq_10min cycles per 10 minutes
      probs (list of b floats): probability of each bin
      n_eq_10min (float): equivalent cycles per 10 minutes
      life_years (float, years): design life
      W_m3 (float, m^3): section modulus of the welded section
      dsigma_C_Pa (float, Pa): detail category: stress range at 2e6 cycles
      m (float): slope of the S-N curve
      gamma_F (float): partial factor on the loads
      gamma_M (float): partial factor on the fatigue strength

    Physics: S_i = gamma_F DEL_i / W;  N_i = 2e6 (dsigma_C / (gamma_M S_i))^m;
             D = sum p_i (life_years x 365.25 x 24 x 6) n_eq / N_i;  life = life_years / D.

    Returns (from the interface table):
      A dict with the keys:
        damage (float): Miner damage over the design life
        life_years (float, years): the life at which the damage reaches 1"""
    raise NotImplementedError
