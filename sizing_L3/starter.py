"""
tower.py -- Sizing L3: tower top and tower of the small SG604x turbine.

Your name:

Write the eight functions below for the small SG604x turbine: the rotor-nacelle
assembly's mass and center (rna_mass), the moments it puts on the tower top
(tower_top_moments), the yaw bearing's life (yaw_ring_life), the yaw drive's torque
(yaw_drive_torque), the shell buckling of the tower's walls (shell_buckling), the wall
thickness along the height (wall_thickness), the tower's first frequency against the rotor's
1P and 3P (tower_frequency) and the tower's buckling as a column (euler_buckling).  The rules
are in your homework and in the docstrings.  This file is a module of your package windpower:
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
    Returns {"m_rotor_kg": [..], "m_RNA_kg": [..], "x_cm_m": [..]}."""
    raise NotImplementedError


def tower_top_moments(U_m_s, T_N, Q_Nm, M_tilt_Nm, M_yaw_Nm, h_s_m, m_rotor_kg, x_rot_m, m_nac_kg,
                      x_nac_m, U_rated_m_s, scale):
    """Moments on the tower top per wind bin (h_s: shaft height above the tower top;
    M_tilt < 0 is nose-up):
      M_grav = g (m_rotor x_rot + m_nac x_nac),  M_fa = T h_s - M_tilt + M_grav,  M_ss = Q
    Design, from the bin nearest U_rated:  aero = scale (M_fa - M_grav),
      M_fa,d = max(|aero + 1.1 M_grav|, |aero + 0.9 M_grav|, |1.1 M_grav|),
      M_yaw,d = scale |M_yaw|
    Returns {"M_fa_Nm": [per bin], "M_ss_Nm": [per bin], "M_grav_Nm": [..],
    "M_fa_design_Nm": [..], "M_yaw_design_Nm": [..]}."""
    raise NotImplementedError


def yaw_ring_life(kind, d_pw_m, C_a_N, C_r_N, F_r_N, F_a_N, M_Nm, t_frac, years, yaw_rate_deg_s,
                  yaw_fraction):
    """Life of the yaw slewing ring (DG03 2024 approximate method).  kind "ball":
    P = 0.75 F_r + F_a + 2.5 M / D_pw, L10 = (C_a / P_a)^3.  kind "three-row roller":
    P = F_a + 2.5 M / D_pw and P_r = F_r, L_a = (C_a / P_a)^(10/3), L_r = (C_r / P_r)^(10/3),
    L10 = (L_a^-9/8 + L_r^-9/8)^(-8/9).  Loads averaged over the bins weighted by the time
    fractions t_k: P = (sum t_k P_k^p / sum t_k)^(1/p), p = 3 (ball) or 10/3 (roller).
    Required revolutions = yaw rate x yaw fraction x years x 365.25 x 86400 x sum t_k / 360.
    Returns {"P_a_N": [..], "L10_Mrev": [..], "revs_req": [..], "life_ratio": [L10 x 1e6 /
    revs_req]}."""
    raise NotImplementedError


def yaw_drive_torque(T_design_N, m_RNA_kg, M_fa_design_Nm, M_ss_design_Nm, d_pw_m, mu,
                     M_yaw_design_Nm, J_nac_kg_m2, J_rot_kg_m2, m_rotor_kg, x_rot_m, alpha_rad_s2):
    """The yaw drive's torque:
      J_yaw = J_nac + J_rot / 2 + m_rotor x_rot^2
      T_f = mu D_pw / 2 (4.4 M / D_pw + 2.2 F_r + F_a), M = hypot(M_fa,d, M_ss,d),
            F_r = T_design, F_a = 1.1 m_RNA g      (DG03 eq. 47)
      T_yaw = T_f + M_yaw,d + J_yaw alpha
    Returns {"J_yaw_kg_m2": [..], "T_f_Nm": [..], "T_yaw_Nm": [..]}."""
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
    Returns {"C_x": [..], "sigma_cr_Pa": [..], "alpha": [..], "chi": [..]} (one per station)."""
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
    Returns {"t_m", "t_stress_m", "t_buckling_m", "t_fatigue_m"} (lists, one per station)."""
    raise NotImplementedError


def tower_frequency(z_m, EI_Nm2, m_kg_m, M_top_kg, n_min_rpm, n_max_rpm, margin):
    """First bending frequency by the Rayleigh quotient, with the static deflection
    w(z) of the tower (z from its base) under a unit top force: curvature (L - z)/EI,
    integrated twice (trapezoids, zero at the base);
      omega^2 = int EI (w'')^2 dz / (int m w^2 dz + M_top w_top^2),  f1 = omega / (2 pi)
    and the soft-stiff window [n_max/60 (1 + margin), 3 n_min/60 (1 - margin)].
    Returns {"f1_Hz": [..], "window_lo_Hz": [..], "window_hi_Hz": [..]}."""
    raise NotImplementedError


def euler_buckling(EI_min_Nm2, L_m, m_RNA_kg, m_tower_kg):
    """The tower as a cantilever column: P_cr = pi^2 EI_min / (4 L^2);
    utilization = 1.1 g (m_RNA + m_tower / 2) / P_cr.
    Returns {"P_cr_N": [..], "utilization": [..]}."""
    raise NotImplementedError
