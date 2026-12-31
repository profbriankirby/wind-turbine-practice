"""
windpower/tables.py -- Building Rotor Performance Tables (T3: a small 2-m rotor, SG604x airfoils).

Your name:

Your module of the windpower package: the steady blade element momentum (BEM)
analysis of the 2-m SG604x rotor, its rotor coefficients, its performance tables, and the
sensitivity of its power to pitch.  The method is in the module's PDF and in the docstrings.
The polars are given, with their lookup windpower.given.polar_at -- use it, so your numbers
match the grader's.  You may use numpy and scipy.  Keep the function names and arguments
exactly as given: the grader calls them.

rotor (dict, from windpower.given.load_rotor("windpower/data/rotors/<rotor>.json")):
  blade: B (blades), R (tip radius, m), r_hub (m), r_m, dr_m (section radii and widths, m),
         chord_m, twist_deg, airfoil (the polar name of each section)
  polars: {name: polar}  (for windpower.given.polar_at)
  air: rho_kg_m3, nu_m2_s
"""

import numpy as np
from scipy.optimize import brentq                           # noqa: F401  (for your solver)

from windpower.given import polar_at                       # noqa: F401  (the polar lookup)

_GIVEN = (brentq, polar_at)   # the root finder and the polar lookup, for your use


def bem_sections(rotor, U_m_s, Omega_rad_s, pitch_deg):
    """The BEM solution of every section of the blade at one operating point: wind
    U_m_s (m/s), rotor speed Omega_rad_s (rad/s), collective pitch pitch_deg (deg).

    Inputs (from the interface table):
      rotor (dict): the rotor, read with windpower.given.load_rotor from
          windpower/data/rotors/<rotor>.json
        rotor["blade"] (dict): the blade
          rotor["blade"]["B"] (int): number of blades B
          rotor["blade"]["R"] (float, m): tip radius R
          rotor["blade"]["r_hub"] (float, m): hub radius
          rotor["blade"]["r_m"] (list of n floats, m): radius r of each section (its midpoint)
          rotor["blade"]["dr_m"] (list of n floats, m): radial width dr of each section
          rotor["blade"]["chord_m"] (list of n floats, m): chord c of each section
          rotor["blade"]["twist_deg"] (list of n floats, deg): twist theta of each section
          rotor["blade"]["airfoil"] (list of n str): name of each section's polar (a key of
              polars)
        rotor["polars"] (dict): the polars by name, each for windpower.given.polar_at
        rotor["air"] (dict): the air
          rotor["air"]["rho_kg_m3"] (float, kg/m^3): density rho
          rotor["air"]["nu_m2_s"] (float, m^2/s): kinematic viscosity nu (for the Reynolds
              number)
      U_m_s (float, m/s): wind speed U
      Omega_rad_s (float, rad/s): rotor speed Omega
      pitch_deg (float, deg): collective pitch beta

    For each section (radius r, chord c, twist theta, its polar):
      lambda_r = Omega r / U;  sigma = B c / (2 pi r);  Re = sqrt(U^2 + (Omega r)^2) c / nu
      CL(alpha), CD(alpha) = polar_at(polar, Re)
      at an inflow angle phi (rad):
        alpha = phi - (theta + pitch), in deg, wrapped to [-180, 180)
        cn = CL cos phi + CD sin phi;  ct = CL sin phi - CD cos phi
        F = (2/pi) acos(exp(-(B/2)(R - r)/(r |sin phi|))), at least 1e-6
        k = sigma cn / (4 F sin^2 phi)
        if phi > 0: a = k/(1+k) for k <= 2/3; else Buhl's correction
              a = (g1 - sqrt(g2)) / g3,  g1 = 2Fk - (10/9 - F),
              g2 = max(2Fk - F(4/3 - F), 0),  g3 = 2Fk - (25/9 - 2F)
              (a = 1 - 1/(2 sqrt(g2)) if |g3| < 1e-6)
        if phi < 0: a = k/(k-1) if k > 1, else 0
        k' = 0 if lambda_r < 0.5, else sigma ct / (4 F sin phi cos phi);  a' = k'/(1 - k')
        residual  f(phi) = sin(phi)/(1 - a) - cos(phi)(1 - k')/lambda_r
      phi: the root of f, bracketed in turn in (1e-6, pi/2), (-pi/4, -1e-6), (pi/2, pi - 1e-6)
      (the first bracket where f changes sign), found with scipy.optimize.brentq(f, lo, hi,
      xtol=1e-10, rtol=1e-15); if no bracket has a sign change, phi = atan2(1, lambda_r).
      Then W = sqrt((U (1 - a))^2 + (Omega r (1 + a'))^2) and, per blade and unit span,
      F_n = 1/2 rho W^2 c cn,  F_t = 1/2 rho W^2 c ct.

    Fn_N_m, Ft_N_m.

    Returns (from the interface table):
      A dict with the keys:
        a (list of n floats): axial induction factor a of each section
        ap (list of n floats): tangential induction factor a' of each section
        phi_deg (list of n floats, deg): inflow angle phi of each section
        alpha_deg (list of n floats, deg): angle of attack alpha = phi - (theta + beta)
        cl (list of n floats): lift coefficient C_L at that angle of attack
        cd (list of n floats): drag coefficient C_D at that angle of attack
        Fn_N_m (list of n floats, N/m): normal (out-of-plane) force F_n per blade and unit
            span
        Ft_N_m (list of n floats, N/m): tangential (in-plane) force F_t per blade and unit
            span"""
    n = len(rotor["blade"]["r_m"])
    keys = ("a", "ap", "phi_deg", "alpha_deg", "cl", "cd", "Fn_N_m", "Ft_N_m")
    out = {k: np.zeros(n).tolist() for k in keys}
    # replace: solve each section
    return out


def rotor_coefficients(rotor, U_m_s, Omega_rad_s, pitch_deg):
    """Thrust, torque, power and their coefficients at each operating point
    (U_m_s[i], Omega_rad_s[i], pitch_deg[i]):
      T = B sum F_n dr;  Q = B sum F_t r dr;  P = Omega Q;
      Cp = P / (1/2 rho pi R^2 U^3);  CT = T / (1/2 rho pi R^2 U^2);
      CQ = Q / (1/2 rho pi R^3 U^2)

    Inputs (from the interface table):
      rotor (dict): the rotor, read with windpower.given.load_rotor from
          windpower/data/rotors/<rotor>.json
        rotor["blade"] (dict): the blade
          rotor["blade"]["B"] (int): number of blades B
          rotor["blade"]["R"] (float, m): tip radius R
          rotor["blade"]["r_hub"] (float, m): hub radius
          rotor["blade"]["r_m"] (list of n floats, m): radius r of each section (its midpoint)
          rotor["blade"]["dr_m"] (list of n floats, m): radial width dr of each section
          rotor["blade"]["chord_m"] (list of n floats, m): chord c of each section
          rotor["blade"]["twist_deg"] (list of n floats, deg): twist theta of each section
          rotor["blade"]["airfoil"] (list of n str): name of each section's polar (a key of
              polars)
        rotor["polars"] (dict): the polars by name, each for windpower.given.polar_at
        rotor["air"] (dict): the air
          rotor["air"]["rho_kg_m3"] (float, kg/m^3): density rho
          rotor["air"]["nu_m2_s"] (float, m^2/s): kinematic viscosity nu (for the Reynolds
              number)
      U_m_s (list of k floats, m/s): wind speed U of each operating point
      Omega_rad_s (list of k floats, rad/s): rotor speed Omega of each operating point
      pitch_deg (list of k floats, deg): collective pitch beta of each operating point

    Returns (from the interface table):
      A dict with the keys:
        T_N (list of k floats, N): rotor thrust T
        Q_Nm (list of k floats, N m): aerodynamic torque Q
        P_W (list of k floats, W): aerodynamic power P = Omega Q
        Cp (list of k floats): power coefficient C_P
        CT (list of k floats): thrust coefficient C_T
        CQ (list of k floats): torque coefficient C_Q"""
    n = len(U_m_s)
    out = {k: [0.0] * n for k in ("T_N", "Q_Nm", "P_W", "Cp", "CT", "CQ")}
    # replace: one BEM solution per operating point
    return out


def performance_tables(rotor, lambda_, pitch_deg, U_ref_m_s):
    """The performance tables: Cp, CQ and CT at every tip-speed ratio of lambda_
    (rows) and pitch of pitch_deg (columns), at the wind speed U_ref_m_s with
    Omega = lambda U_ref / R.

    Inputs (from the interface table):
      rotor (dict): the rotor, read with windpower.given.load_rotor from
          windpower/data/rotors/<rotor>.json
        rotor["blade"] (dict): the blade
          rotor["blade"]["B"] (int): number of blades B
          rotor["blade"]["R"] (float, m): tip radius R
          rotor["blade"]["r_hub"] (float, m): hub radius
          rotor["blade"]["r_m"] (list of n floats, m): radius r of each section (its midpoint)
          rotor["blade"]["dr_m"] (list of n floats, m): radial width dr of each section
          rotor["blade"]["chord_m"] (list of n floats, m): chord c of each section
          rotor["blade"]["twist_deg"] (list of n floats, deg): twist theta of each section
          rotor["blade"]["airfoil"] (list of n str): name of each section's polar (a key of
              polars)
        rotor["polars"] (dict): the polars by name, each for windpower.given.polar_at
        rotor["air"] (dict): the air
          rotor["air"]["rho_kg_m3"] (float, kg/m^3): density rho
          rotor["air"]["nu_m2_s"] (float, m^2/s): kinematic viscosity nu (for the Reynolds
              number)
      lambda_ (list of n_lambda floats): tip-speed ratios lambda (the rows)
      pitch_deg (list of n_beta floats, deg): pitch angles beta (the columns)
      U_ref_m_s (float, m/s): wind speed at which the tables are computed (Omega = lambda U/R)

    pitch_deg[j]).

    Returns (from the interface table):
      A dict with the keys:
        Cp (n_lambda lists of n_beta floats): power coefficient C_P; row i at lambda_[i],
            column j at pitch_deg[j]
        CQ (n_lambda lists of n_beta floats): torque coefficient C_Q, the same grid
        CT (n_lambda lists of n_beta floats): thrust coefficient C_T, the same grid"""
    out = {k: [[0.0] * len(pitch_deg) for _ in lambda_] for k in ("Cp", "CQ", "CT")}
    # replace: fill the grid
    return out


def pitch_sensitivity(rotor, U_m_s, Omega_rad_s, pitch_deg):
    """The FROZEN-WAKE sensitivity of the power to pitch at each operating point,
    and the straight-line fit that gives theta_K (control F's gain schedule).

    Inputs (from the interface table):
      rotor (dict): the rotor, read with windpower.given.load_rotor from
          windpower/data/rotors/<rotor>.json
        rotor["blade"] (dict): the blade
          rotor["blade"]["B"] (int): number of blades B
          rotor["blade"]["R"] (float, m): tip radius R
          rotor["blade"]["r_hub"] (float, m): hub radius
          rotor["blade"]["r_m"] (list of n floats, m): radius r of each section (its midpoint)
          rotor["blade"]["dr_m"] (list of n floats, m): radial width dr of each section
          rotor["blade"]["chord_m"] (list of n floats, m): chord c of each section
          rotor["blade"]["twist_deg"] (list of n floats, deg): twist theta of each section
          rotor["blade"]["airfoil"] (list of n str): name of each section's polar (a key of
              polars)
        rotor["polars"] (dict): the polars by name, each for windpower.given.polar_at
        rotor["air"] (dict): the air
          rotor["air"]["rho_kg_m3"] (float, kg/m^3): density rho
          rotor["air"]["nu_m2_s"] (float, m^2/s): kinematic viscosity nu (for the Reynolds
              number)
      U_m_s (list of k floats, m/s): wind speed U of each operating point (region 3)
      Omega_rad_s (list of k floats, rad/s): rotor speed Omega of each operating point
      pitch_deg (list of k floats, deg): pitch beta that holds rated power at each point

    At each operating point (U, Omega, beta):
      1. solve the BEM there and keep each section's a and a';
      2. with a, a' held, phi = atan2(U (1 - a), Omega r (1 + a')) per section; recompute
         the loads (CL, CD at the new angle of attack) at pitch beta + 0.01 deg and
         beta - 0.01 deg, and the torque Q at each;
      3. dQ/dbeta = (Q+ - Q-) / (0.02 deg), per radian;  dP/dbeta = Omega dQ/dbeta.
    Then fit dP/dbeta = dP0 + slope beta by least squares (numpy.polyfit, degree 1, beta in
    deg): dPdbeta0 = dP0, theta_K = dP0 / slope.

    Returns (from the interface table):
      A dict with the keys:
        dPdbeta_W_rad (list of k floats, W/rad): frozen-wake sensitivity partial P/partial
            beta at each point
        dPdbeta0_W_rad (float, W/rad): the straight-line fit's value at beta = 0
        theta_K_deg (float, deg): theta_K: the pitch at which the fitted sensitivity doubles"""
    out = {"dPdbeta_W_rad": [0.0] * len(U_m_s), "dPdbeta0_W_rad": 0.0, "theta_K_deg": 0.0}
    # replace: the frozen-wake differences and the fit
    return out
