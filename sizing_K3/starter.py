"""
drivetrain.py -- Main Shaft, Main Bearings and Drivetrain (K3: the small SG604x turbine).

Your name:

Write the eight functions below for the small SG604x turbine: the stresses in its main
shaft (shaft_stresses), the shaft's static and fatigue checks (shaft_check), the diameter
they require (shaft_diameter), the bending moment at the front main bearing (hub_moment),
the two main bearings' required ratings (bearing_ratings), the gearing (gear_stages), the
generator's size from its torque (generator_size) and the brake's stop (brake_stop).  The
rules are in the module's PDF and in the docstrings.  This file is part of your package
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

    Inputs (from the interface table):
      d_m (float, m): outer diameter d of the hollow shaft
      k (float): hollow ratio kappa_h = inner / outer diameter
      M_Nm (float, N m): bending moment M
      Q_Nm (float, N m): torque Q
      F_N (float, N): axial force F

    Returns (from the interface table):
      A dict with the keys:
        sigma_b_Pa (list of 1 float, Pa): bending stress sigma_b at the surface
        tau_Pa (list of 1 float, Pa): torsional shear stress tau at the surface
        sigma_a_Pa (list of 1 float, Pa): axial stress sigma_a
        von_mises_Pa (list of 1 float, Pa): von Mises stress sqrt (sigma_b + sigma_a)^2 + 3
            tau^2"""
    raise NotImplementedError


def shaft_check(d_m, k, M_design_Nm, Q_design_Nm, F_design_N, M_alt_Nm, Q_mean_Nm, Q_alt_Nm,
                F_mean_N, S_y_Pa, S_ut_Pa, k_b, K_f, K_fs, gamma_m):
    """Static and fatigue checks of the shaft (Shigley, 10th ed.):
      endurance limit S_e = k_a k_b 0.5 S_ut, k_a = 4.51 (S_ut / 1e6)^-0.265 (machined)
      static use = von Mises(design M, Q, F) / (S_y / gamma_m)
      DE-Goodman: sigma'_a = sqrt((K_f sigma_b(M_alt))^2 + 3 (K_fs tau(Q_alt))^2),
                  sigma'_m = sqrt(sigma_a(F_mean)^2 + 3 tau(Q_mean)^2),
                  n_f = 1 / (sigma'_a / S_e + sigma'_m / S_ut)

    Inputs (from the interface table):
      d_m (float, m): outer diameter d
      k (float): hollow ratio kappa_h
      M_design_Nm (float, N m): design (ultimate) bending moment
      Q_design_Nm (float, N m): design torque
      F_design_N (float, N): design axial force
      M_alt_Nm (float, N m): alternating bending moment amplitude (the shaft turns: bending is
          fully reversed)
      Q_mean_Nm (float, N m): mean torque
      Q_alt_Nm (float, N m): alternating torque amplitude
      F_mean_N (float, N): mean axial force
      S_y_Pa (float, Pa): yield strength S_y
      S_ut_Pa (float, Pa): ultimate tensile strength S_ut
      k_b (float): Marin size factor k_b
      K_f (float): fatigue stress-concentration factor in bending K_f
      K_fs (float): fatigue stress-concentration factor in torsion K_fs
      gamma_m (float): partial safety factor of the material for the static check

    Returns (from the interface table):
      A dict with the keys:
        S_e_Pa (list of 1 float, Pa): endurance limit S_e = k_a k_b 0.5 S_ut
        n_f (list of 1 float): fatigue safety factor by DE-Goodman
        static_use (list of 1 float): static utilization: von Mises / (S_y/gamma_m), at most 1
            to pass"""
    raise NotImplementedError


def shaft_diameter(k, M_design_Nm, Q_design_Nm, F_design_N, M_alt_Nm, Q_mean_Nm, Q_alt_Nm,
                   F_mean_N, S_y_Pa, S_ut_Pa, k_b, K_f, K_fs, gamma_m, n_f_req):
    """The smallest outer diameter (hollow ratio k kept) that passes each check:
    d_static with static use <= 1, d_fatigue with n_f >= n_f_req, each by bisection between
    0.001 m and 10 m (80 halvings, keeping the upper end); d = the larger.

    Inputs (from the interface table):
      k (float): hollow ratio kappa_h (kept)
      M_design_Nm (float, N m): design bending moment
      Q_design_Nm (float, N m): design torque
      F_design_N (float, N): design axial force
      M_alt_Nm (float, N m): alternating bending moment amplitude
      Q_mean_Nm (float, N m): mean torque
      Q_alt_Nm (float, N m): alternating torque amplitude
      F_mean_N (float, N): mean axial force
      S_y_Pa (float, Pa): yield strength
      S_ut_Pa (float, Pa): ultimate tensile strength
      k_b (float): Marin size factor
      K_f (float): fatigue stress-concentration factor in bending
      K_fs (float): fatigue stress-concentration factor in torsion
      gamma_m (float): partial safety factor of the material (static)
      n_f_req (float): required fatigue safety factor

    Returns (from the interface table):
      A dict with the keys:
        d_static_m (list of 1 float, m): smallest diameter that passes the static check
        d_fatigue_m (list of 1 float, m): smallest diameter that passes the fatigue check
        d_m (list of 1 float, m): shaft diameter: the larger of the two"""
    raise NotImplementedError


def hub_moment(W_N, L1_m, M_tilt_Nm, M_yaw_Nm, M_tilt_design_Nm, M_yaw_design_Nm, gamma_f):
    """The bending moment at the front main bearing, from the rotor weight W hung L1
    ahead of it and the aerodynamic hub moments (tilt positive nose-down, like W L1):
      per wind bin   M_k = sqrt((W L1 + M_tilt,k)^2 + M_yaw,k^2)       (keep the signs)
      design         M_d = gamma_f sqrt((W L1 + |M_tilt,d|)^2 + M_yaw,d^2)

    Inputs (from the interface table):
      W_N (float, N): rotor weight m_rotor g
      L1_m (float, m): distance from the rotor center to the front main bearing
      M_tilt_Nm (list of b floats, N m): aerodynamic tilt moment at the hub in each wind bin
          (positive nose-down)
      M_yaw_Nm (list of b floats, N m): aerodynamic yaw moment at the hub in each wind bin
      M_tilt_design_Nm (float, N m): characteristic design tilt moment
      M_yaw_design_Nm (float, N m): characteristic design yaw moment
      gamma_f (float): partial safety factor of the load

    Returns (from the interface table):
      A dict with the keys:
        M_bend_Nm (list of b floats, N m): bending moment at the front bearing in each bin
        M_design_Nm (list of 1 float, N m): design bending moment at the front bearing"""
    raise NotImplementedError


def bearing_ratings(W_N, L2_m, M_bend_Nm, T_N, Omega_rad_s, t_frac, years, e, Y1, Y2):
    """Required dynamic ratings of the two main (roller) bearings, L2 apart:
      rear R2_k = M_k / L2,  front R1_k = W + R2_k
      front P_k = R1_k;  rear P_k = R2_k + Y1 T_k if T_k <= e R2_k, else 0.67 R2_k + Y2 T_k
      P_eq = (sum t_k Omega_k P_k^(10/3) / sum t_k Omega_k)^(3/10)
      revolutions = years x 365.25 x 86400 x sum t_k Omega_k / (2 pi)
      C = P_eq (revolutions / 1e6)^(3/10)

    Inputs (from the interface table):
      W_N (float, N): rotor weight m_rotor g
      L2_m (float, m): distance between the two main bearings
      M_bend_Nm (list of b floats, N m): bending moment at the front bearing in each bin
      T_N (list of b floats, N): rotor thrust in each bin
      Omega_rad_s (list of b floats, rad/s): rotor speed in each bin
      t_frac (list of b floats): fraction of the time spent in each bin
      years (float, years): design life
      e (float): the rear bearing's limit ratio e of axial to radial load
      Y1 (float): axial load factor below e
      Y2 (float): axial load factor above e

    Returns (from the interface table):
      A dict with the keys:
        P_front_N (list of 1 float, N): equivalent dynamic load of the front bearing over the
            life
        P_rear_N (list of 1 float, N): equivalent dynamic load of the rear bearing
        revolutions (list of 1 float, rev): rotor revolutions in the design life
        C_front_N (list of 1 float, N): required dynamic rating of the front bearing
        C_rear_N (list of 1 float, N): required dynamic rating of the rear bearing"""
    raise NotImplementedError


def gear_stages(n_gen_rpm, n_rotor_rpm, g_max, Q_rotor_Nm):
    """Gear ratio G = n_gen / n_rotor, the number of stages ceil(ln G / ln g_max)
    (0 if G <= 1), and the generator's torque.

    Inputs (from the interface table):
      n_gen_rpm (float, rpm): generator speed at rated
      n_rotor_rpm (float, rpm): rotor speed at rated
      g_max (float): largest ratio of one gear stage
      Q_rotor_Nm (float, N m): rated rotor torque

    Returns (from the interface table):
      A dict with the keys:
        G (list of 1 float): overall gear ratio n_g = n_gen/n_rotor
        stages (list of 1 float): number of stages (a whole number, as a float)
        T_gen_Nm (list of 1 float, N m): generator torque Q/n_g"""
    raise NotImplementedError


def generator_size(T_Nm, sigma_Pa, aspect, r_pub_m, L_pub_m):
    """The generator's air-gap radius from its torque: T = 2 pi sigma r^2 L with
    L = 2 aspect r, so r = (T / (4 pi sigma aspect))^(1/3); also D^2 L = (2 r)^2 L and the
    air-gap shear stress of a published machine of radius r_pub and length L_pub.

    Inputs (from the interface table):
      T_Nm (float, N m): generator torque T
      sigma_Pa (float, Pa): air-gap shear stress sigma
      aspect (float): aspect ratio L/D of the active part
      r_pub_m (float, m): air-gap radius of a published machine
      L_pub_m (float, m): active length of that machine

    Returns (from the interface table):
      A dict with the keys:
        r_m (list of 1 float, m): air-gap radius r
        L_m (list of 1 float, m): active length L
        D2L_m3 (list of 1 float, m^3): D^2 L, the size measure of the machine
        sigma_pub_Pa (list of 1 float, Pa): air-gap shear stress of the published machine at
            torque T"""
    raise NotImplementedError


def brake_stop(J_kg_m2, Omega0_rad_s, T_brake_Nm, Q_rated_Nm):
    """The brake alone (blades feathered) stopping the rotor from Omega_0:
    stopping time J Omega_0 / T_b, the heat it absorbs (the rotor's kinetic energy) and
    the brake torque over the rated torque.

    Inputs (from the interface table):
      J_kg_m2 (float, kg m^2): drivetrain inertia on the rotor shaft
      Omega0_rad_s (float, rad/s): rotor speed when the brake is applied
      T_brake_Nm (float, N m): brake torque on the rotor shaft
      Q_rated_Nm (float, N m): rated rotor torque

    Returns (from the interface table):
      A dict with the keys:
        t_stop_s (list of 1 float, s): stopping time J Omega_0/T_b
        E_J (list of 1 float, J): heat absorbed by the brake (the rotor's kinetic energy)
        brake_over_rated (list of 1 float): brake torque / rated torque"""
    raise NotImplementedError
