"""
drivetrain.py -- Sizing K3: main shaft, bearings and drivetrain of the small SG604x turbine.

Your name:

Write the eight functions below for the small SG604x turbine: the stresses in its main
shaft (shaft_stresses), the shaft's static and fatigue checks (shaft_check), the diameter
they require (shaft_diameter), the bending moment at the front main bearing (hub_moment),
the two main bearings' required ratings (bearing_ratings), the gearing (gear_stages), the
generator's size from its torque (generator_size) and the brake's stop (brake_stop).  The
rules are in your homework and in the docstrings.  This file is a module of your package
windpower: keep it in your windpower folder.  You may use numpy.  Keep the function names
and arguments exactly as given (the hidden Gradescope cases pass other numbers).  Every
output is a list, even a single number.
"""

import numpy as np


def as_list(x):
    """Given: any number, list or numpy array -> a list of plain floats (the outputs' form)."""
    return np.atleast_1d(np.asarray(x, float)).tolist()


def shaft_stresses(d_m, k, M_Nm, Q_Nm, F_N):
    """Stresses (Pa) in a hollow round shaft, outer diameter d, inner diameter k d,
    under a bending moment M, a torque Q and an axial force F:
      sigma_b = 32 M / (pi d^3 (1 - k^4)),  tau = 16 Q / (pi d^3 (1 - k^4)),
      sigma_a = 4 F / (pi d^2 (1 - k^2)),   von Mises = sqrt((sigma_b + sigma_a)^2 + 3 tau^2)
    Returns {"sigma_b_Pa": [..], "tau_Pa": [..], "sigma_a_Pa": [..], "von_mises_Pa": [..]}."""
    raise NotImplementedError


def shaft_check(d_m, k, M_design_Nm, Q_design_Nm, F_design_N, M_alt_Nm, Q_mean_Nm, Q_alt_Nm,
                F_mean_N, S_y_Pa, S_ut_Pa, k_b, K_f, K_fs, gamma_m):
    """Static and fatigue checks of the shaft (Shigley, 10th ed.):
      endurance limit S_e = k_a k_b 0.5 S_ut, k_a = 4.51 (S_ut / 1e6)^-0.265 (machined)
      static use = von Mises(design M, Q, F) / (S_y / gamma_m)
      DE-Goodman: sigma'_a = sqrt((K_f sigma_b(M_alt))^2 + 3 (K_fs tau(Q_alt))^2),
                  sigma'_m = sqrt(sigma_a(F_mean)^2 + 3 tau(Q_mean)^2),
                  n_f = 1 / (sigma'_a / S_e + sigma'_m / S_ut)
    Returns {"S_e_Pa": [..], "n_f": [..], "static_use": [..]}."""
    raise NotImplementedError


def shaft_diameter(k, M_design_Nm, Q_design_Nm, F_design_N, M_alt_Nm, Q_mean_Nm, Q_alt_Nm,
                   F_mean_N, S_y_Pa, S_ut_Pa, k_b, K_f, K_fs, gamma_m, n_f_req):
    """The smallest outer diameter (hollow ratio k kept) that passes each check:
    d_static with static use <= 1, d_fatigue with n_f >= n_f_req, each by bisection between
    0.001 m and 10 m (80 halvings, keeping the upper end); d = the larger.
    Returns {"d_static_m": [..], "d_fatigue_m": [..], "d_m": [..]}."""
    raise NotImplementedError


def hub_moment(W_N, L1_m, M_tilt_Nm, M_yaw_Nm, M_tilt_design_Nm, M_yaw_design_Nm, gamma_f):
    """The bending moment at the front main bearing, from the rotor weight W hung L1
    ahead of it and the aerodynamic hub moments (tilt positive nose-down, like W L1):
      per wind bin   M_k = sqrt((W L1 + M_tilt,k)^2 + M_yaw,k^2)       (keep the signs)
      design         M_d = gamma_f sqrt((W L1 + |M_tilt,d|)^2 + M_yaw,d^2)
    Returns {"M_bend_Nm": [one per bin], "M_design_Nm": [..]}."""
    raise NotImplementedError


def bearing_ratings(W_N, L2_m, M_bend_Nm, T_N, Omega_rad_s, t_frac, years, e, Y1, Y2):
    """Required dynamic ratings of the two main (roller) bearings, L2 apart:
      rear R2_k = M_k / L2,  front R1_k = W + R2_k
      front P_k = R1_k;  rear P_k = R2_k + Y1 T_k if T_k <= e R2_k, else 0.67 R2_k + Y2 T_k
      P_eq = (sum t_k Omega_k P_k^(10/3) / sum t_k Omega_k)^(3/10)
      revolutions = years x 365.25 x 86400 x sum t_k Omega_k / (2 pi)
      C = P_eq (revolutions / 1e6)^(3/10)
    Returns {"P_front_N", "P_rear_N", "revolutions", "C_front_N", "C_rear_N"} (lists)."""
    raise NotImplementedError


def gear_stages(n_gen_rpm, n_rotor_rpm, g_max, Q_rotor_Nm):
    """Gear ratio G = n_gen / n_rotor, the number of stages ceil(ln G / ln g_max)
    (0 if G <= 1), and the generator's torque.
    Returns {"G": [..], "stages": [..], "T_gen_Nm": [..]}."""
    raise NotImplementedError


def generator_size(T_Nm, sigma_Pa, aspect, r_pub_m, L_pub_m):
    """The generator's air-gap radius from its torque: T = 2 pi sigma r^2 L with
    L = 2 aspect r, so r = (T / (4 pi sigma aspect))^(1/3); also D^2 L = (2 r)^2 L and the
    air-gap shear stress of a published machine of radius r_pub and length L_pub.
    Returns {"r_m": [..], "L_m": [..], "D2L_m3": [..], "sigma_pub_Pa": [..]}."""
    raise NotImplementedError


def brake_stop(J_kg_m2, Omega0_rad_s, T_brake_Nm, Q_rated_Nm):
    """The brake alone (blades feathered) stopping the rotor from Omega_0:
    stopping time J Omega_0 / T_b, the heat it absorbs (the rotor's kinetic energy) and
    the brake torque over the rated torque.
    Returns {"t_stop_s": [..], "E_J": [..], "brake_over_rated": [..]}."""
    raise NotImplementedError
