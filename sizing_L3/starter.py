"""
tower.py -- Tower Top and Tower (L3: the small SG604x turbine).

Your name:

Write the eight functions below for the small SG604x turbine: the rotor-nacelle
assembly's mass and center (rna_mass), the moments it puts on the tower top
(tower_top_moments), the yaw bearing's life (yaw_ring_life), the yaw drive's torque
(yaw_drive_torque), the shell buckling of the tower's walls (shell_buckling), the wall
thickness along the height (wall_thickness), the tower's first frequency against the rotor's
1P and 3P (tower_frequency) and the tower's buckling as a column (euler_buckling).  The rules
are in the module's PDF and in the docstrings.  This file is part of your package windpower:
keep it in your windpower folder.  You may use numpy.  Keep the function names and arguments
exactly as given (the hidden Gradescope cases pass other numbers).  Every output is a list,
even a single number.
"""

import numpy as np

G = 9.81      # gravity (m/s^2)


def as_list(x):
    """Given: any number, list or numpy array -> a list of plain floats (the outputs' form)."""
    return np.atleast_1d(np.asarray(x, float)).tolist()


def rna_mass(m_blade_kg, B, m_hub_kg, m_nac_kg, m_yaw_kg, x_rot_m, x_nac_m):
    """The rotor-nacelle assembly (x downwind of the tower axis; the rotor hangs
    upwind, x_rot < 0):
      m_rotor = B m_blade + m_hub,  m_RNA = m_rotor + m_nac + m_yaw,
      x_cm = (m_rotor x_rot + m_nac x_nac) / m_RNA

    Inputs (from the interface table):
      m_blade_kg (float, kg): mass of one blade
      B (int): number of blades
      m_hub_kg (float, kg): hub mass
      m_nac_kg (float, kg): nacelle mass
      m_yaw_kg (float, kg): yaw bearing and drive mass
      x_rot_m (float, m): position of the rotor's center of mass, downwind of the tower axis
          (negative: upwind)
      x_nac_m (float, m): position of the nacelle's center of mass, downwind of the tower axis

    Returns (from the interface table):
      A dict with the keys:
        m_rotor_kg (list of 1 float, kg): rotor mass, B m_blade + m_hub
        m_RNA_kg (list of 1 float, kg): mass of the rotor-nacelle assembly
        x_cm_m (list of 1 float, m): its center of mass, downwind of the tower axis"""
    raise NotImplementedError


def tower_top_moments(U_m_s, T_N, Q_Nm, M_tilt_Nm, M_yaw_Nm, h_s_m, m_rotor_kg, x_rot_m, m_nac_kg,
                      x_nac_m, U_rated_m_s, scale):
    """Moments on the tower top per wind bin (h_s: shaft height above the tower top;
    M_tilt < 0 is nose-up):
      M_grav = g (m_rotor x_rot + m_nac x_nac),  M_fa = T h_s - M_tilt + M_grav,  M_ss = Q
    Design, from the bin nearest U_rated:  aero = scale (M_fa - M_grav),
      M_fa,d = max(|aero + 1.1 M_grav|, |aero + 0.9 M_grav|, |1.1 M_grav|),
      M_yaw,d = scale |M_yaw|

    Inputs (from the interface table):
      U_m_s (list of b floats, m/s): wind speed of each bin
      T_N (list of b floats, N): rotor thrust in each bin
      Q_Nm (list of b floats, N m): rotor torque in each bin
      M_tilt_Nm (list of b floats, N m): aerodynamic tilt moment at the hub (negative: nose-
          up)
      M_yaw_Nm (list of b floats, N m): aerodynamic yaw moment at the hub
      h_s_m (float, m): height of the shaft above the tower top
      m_rotor_kg (float, kg): rotor mass
      x_rot_m (float, m): rotor position downwind of the tower axis
      m_nac_kg (float, kg): nacelle mass
      x_nac_m (float, m): nacelle position downwind of the tower axis
      U_rated_m_s (float, m/s): rated wind speed (the design bin is the nearest)
      scale (float): factor from the operating loads to the characteristic extreme loads (with
          the load factor)

    Returns (from the interface table):
      A dict with the keys:
        M_fa_Nm (list of b floats, N m): fore-aft (tilting) moment on the tower top in each
            bin
        M_ss_Nm (list of b floats, N m): side-side moment (the rotor torque) in each bin
        M_grav_Nm (list of 1 float, N m): moment of the weights about the tower axis
        M_fa_design_Nm (list of 1 float, N m): design fore-aft moment
        M_yaw_design_Nm (list of 1 float, N m): design yaw moment"""
    raise NotImplementedError


def yaw_ring_life(kind, d_pw_m, C_a_N, C_r_N, F_r_N, F_a_N, M_Nm, t_frac, years, yaw_rate_deg_s,
                  yaw_fraction):
    """Life of the yaw slewing ring (DG03 2024 approximate method).  kind "ball":
    P = 0.75 F_r + F_a + 2.5 M / D_pw, L10 = (C_a / P_a)^3.  kind "three-row roller":
    P = F_a + 2.5 M / D_pw and P_r = F_r, L_a = (C_a / P_a)^(10/3), L_r = (C_r / P_r)^(10/3),
    L10 = (L_a^-9/8 + L_r^-9/8)^(-8/9).  Loads averaged over the bins weighted by the time
    fractions t_k: P = (sum t_k P_k^p / sum t_k)^(1/p), p = 3 (ball) or 10/3 (roller).
    Required revolutions = yaw rate x yaw fraction x years x 365.25 x 86400 x sum t_k / 360.

    Inputs (from the interface table):
      kind (str): bearing type: "ball" or "three-row roller"
      d_pw_m (float, m): pitch diameter d_pw of the rolling elements
      C_a_N (float, N): basic dynamic axial rating C_a (from the catalog)
      C_r_N (float, N): basic dynamic radial rating C_r (roller bearings; 0 for ball)
      F_r_N (list of b floats, N): radial force in each bin
      F_a_N (float, N): axial force (the weight of the rotor-nacelle assembly)
      M_Nm (list of b floats, N m): tilting moment in each bin
      t_frac (list of b floats): fraction of the time spent in each bin
      years (float, years): design life
      yaw_rate_deg_s (float, deg/s): yaw rate
      yaw_fraction (float): fraction of the time the nacelle yaws

    Returns (from the interface table):
      A dict with the keys:
        P_a_N (list of 1 float, N): equivalent dynamic axial load over the bins
        L10_Mrev (list of 1 float, 10^6 rev): rating life L_10
        revs_req (list of 1 float, rev): required revolutions of yaw over the life
        life_ratio (list of 1 float): L_10 / the required revolutions"""
    raise NotImplementedError


def yaw_drive_torque(T_design_N, m_RNA_kg, M_fa_design_Nm, M_ss_design_Nm, d_pw_m, mu,
                     M_yaw_design_Nm, J_nac_kg_m2, J_rot_kg_m2, m_rotor_kg, x_rot_m, alpha_rad_s2):
    """The yaw drive's torque:
      J_yaw = J_nac + J_rot / 2 + m_rotor x_rot^2
      T_f = mu D_pw / 2 (4.4 M / D_pw + 2.2 F_r + F_a), M = hypot(M_fa,d, M_ss,d),
            F_r = T_design, F_a = 1.1 m_RNA g      (DG03 eq. 47)
      T_yaw = T_f + M_yaw,d + J_yaw alpha

    Inputs (from the interface table):
      T_design_N (float, N): design thrust (the radial load on the yaw bearing)
      m_RNA_kg (float, kg): mass of the rotor-nacelle assembly
      M_fa_design_Nm (float, N m): design fore-aft moment
      M_ss_design_Nm (float, N m): design side-side moment
      d_pw_m (float, m): pitch diameter d_pw
      mu (float): friction coefficient mu of the bearing
      M_yaw_design_Nm (float, N m): design aerodynamic yaw moment
      J_nac_kg_m2 (float, kg m^2): nacelle inertia about the yaw axis
      J_rot_kg_m2 (float, kg m^2): rotor inertia about its shaft
      m_rotor_kg (float, kg): rotor mass
      x_rot_m (float, m): rotor position from the yaw axis
      alpha_rad_s2 (float, rad/s^2): yaw acceleration to provide

    Returns (from the interface table):
      A dict with the keys:
        J_yaw_kg_m2 (list of 1 float, kg m^2): inertia about the yaw axis, J_nac + J_rot/2 +
            m_rotor x_rot^2
        T_f_Nm (list of 1 float, N m): friction torque of the yaw bearing (DG03 eq. 47)
        T_yaw_Nm (list of 1 float, N m): yaw drive torque"""
    raise NotImplementedError


def shell_buckling(D_m, t_m, E_Pa, f_y_Pa, Q, l_seg_m):
    """EN 1993-1-6 Annex D, meridional compression, at each station (r = (D - t)/2,
    omega = l_seg / sqrt(r t)):
      C_x = 1.36 - 1.83/omega + 2.07/omega^2 (omega <= 1.7); 1 (up to 0.5 r/t);
            max(1 + 0.2 (1 - 2 omega t / r), 0.6) beyond
      sigma_cr = 0.605 E C_x t / r;  dw = sqrt(r/t) t / Q;
      alpha = 0.62 / (1 + 1.91 (dw / t)^1.44);  lambda = sqrt(f_y / sigma_cr),
      lambda_p = sqrt(alpha / 0.4);  chi = 1 (lambda <= 0.2),
      1 - 0.6 (lambda - 0.2) / (lambda_p - 0.2) (lambda < lambda_p), alpha / lambda^2 beyond

    Inputs (from the interface table):
      D_m (list of n floats, m): outer diameter of each tower station
      t_m (list of n floats, m): wall thickness of each station
      E_Pa (float, Pa): Young's modulus E
      f_y_Pa (float, Pa): yield strength f_y
      Q (float): fabrication quality parameter Q_fab (EN 1993-1-6 Table D.1)
      l_seg_m (float, m): length l of a shell segment between stiffening rings or flanges

    Returns (from the interface table):
      A dict with the keys:
        C_x (list of n floats): length factor C_x
        sigma_cr_Pa (list of n floats, Pa): elastic critical meridional buckling stress
        alpha (list of n floats): elastic imperfection reduction factor alpha_x
        chi (list of n floats): buckling reduction factor chi_x"""
    raise NotImplementedError


def wall_thickness(D_m, N_N, M_Nm, M_del_Nm, f_y_Pa, E_Pa, gamma_M0, gamma_M1, dsigma_C_Pa,
                   gamma_Mf, Q, l_seg_m, t_min_m):
    """At each station the smallest wall t (m) for each criterion, by bisection with
    60 halvings between 0.1 mm and t_max = min(0.2 m, D/4) keeping the upper end (t_max if
    even that fails):
      stress    N/A + M/W <= f_y / gamma_M0
      buckling  N/A + M/W <= chi f_y / gamma_M1    (chi from shell_buckling)
      fatigue   M_DEL / W <= k_s 0.737 dsigma_C (5e6 / 1e7)^(1/5) / gamma_Mf,
                k_s = (0.025 / t)^0.2 for t > 25 mm, else 1
    (tube: A = pi/4 (D^2 - d^2), W = pi/64 (D^4 - d^4) / (D/2), d = D - 2t);
    t = the largest of the three, at least t_min.

    Inputs (from the interface table):
      D_m (list of n floats, m): outer diameter of each station
      N_N (list of n floats, N): design axial (compressive) force
      M_Nm (list of n floats, N m): design bending moment
      M_del_Nm (list of n floats, N m): fatigue damage-equivalent moment range
      f_y_Pa (float, Pa): yield strength f_y
      E_Pa (float, Pa): Young's modulus E
      gamma_M0 (float): partial factor for yielding
      gamma_M1 (float): partial factor for buckling
      dsigma_C_Pa (float, Pa): detail category Delta sigma_C of the weld (at 2 times 10^6
          cycles)
      gamma_Mf (float): partial factor for fatigue strength
      Q (float): fabrication quality parameter
      l_seg_m (float, m): shell segment length
      t_min_m (float, m): smallest wall thickness

    Returns (from the interface table):
      A dict with the keys:
        t_m (list of n floats, m): wall thickness: the largest of the three, at least t_min
        t_stress_m (list of n floats, m): thickness for the stress check
        t_buckling_m (list of n floats, m): thickness for shell buckling
        t_fatigue_m (list of n floats, m): thickness for weld fatigue"""
    raise NotImplementedError


def tower_frequency(z_m, EI_Nm2, m_kg_m, M_top_kg, n_min_rpm, n_max_rpm, margin):
    """First bending frequency by the Rayleigh quotient, with the static deflection
    w(z) of the tower (z from its base) under a unit top force: curvature (L - z)/EI,
    integrated twice (trapezoids, zero at the base);
      omega^2 = int EI (w'')^2 dz / (int m w^2 dz + M_top w_top^2),  f1 = omega / (2 pi)
    and the soft-stiff window [n_max/60 (1 + margin), 3 n_min/60 (1 - margin)].

    Inputs (from the interface table):
      z_m (list of n floats, m): height of each station above the tower base
      EI_Nm2 (list of n floats, N m^2): bending stiffness EI
      m_kg_m (list of n floats, kg/m): mass per unit length m
      M_top_kg (float, kg): mass on the tower top (the rotor-nacelle assembly)
      n_min_rpm (float, rpm): lowest operating rotor speed
      n_max_rpm (float, rpm): highest operating rotor speed
      margin (float): frequency margin to 1P and 3P (e.g. 0.1 for 10 %)

    Returns (from the interface table):
      A dict with the keys:
        f1_Hz (list of 1 float, Hz): first bending frequency by the Rayleigh quotient
        window_lo_Hz (list of 1 float, Hz): lower edge of the soft-stiff window: 1P at the top
            speed, plus the margin
        window_hi_Hz (list of 1 float, Hz): upper edge: 3P at the lowest speed, minus the
            margin"""
    raise NotImplementedError


def euler_buckling(EI_min_Nm2, L_m, m_RNA_kg, m_tower_kg):
    """The tower as a cantilever column: P_cr = pi^2 EI_min / (4 L^2);
    utilization = 1.1 g (m_RNA + m_tower / 2) / P_cr.

    Inputs (from the interface table):
      EI_min_Nm2 (float, N m^2): smallest bending stiffness along the tower
      L_m (float, m): tower height
      m_RNA_kg (float, kg): mass on the tower top
      m_tower_kg (float, kg): tower mass

    Returns (from the interface table):
      A dict with the keys:
        P_cr_N (list of 1 float, N): Euler buckling load of the cantilever, pi^2 EI/(4L^2)
        utilization (list of 1 float): factored weight / P_cr (at most 1 to pass)"""
    raise NotImplementedError
