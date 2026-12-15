"""
blade_structure.py -- Sizing J3: blade structure and pitch bearing of the small SG604x turbine.

Your name:

Write the eight functions below for the small SG604x turbine: the flapwise moment along
the blade (flap_moment), the spar caps for strength and fatigue (cap_thickness), the tip
deflection (tip_deflection), the stiffness the tower clearance demands (stiffness_factor),
the clearance itself (tip_clearance), the rotor's inertia (rotor_inertia), the pitch
bearing's life (ring_life) and the pitch actuator's torque (actuator_torque).  The rules are
in your homework and in the docstrings.  This file is a module of your package windpower:
keep it in your windpower folder.  You may use numpy.  Keep the function names and
arguments exactly as given (the hidden Gradescope cases pass other numbers).  Every output
is a list, even a single number.
"""

import numpy as np


def as_list(x):
    """Given: any number, list or numpy array -> a list of plain floats (the outputs' form)."""
    return np.atleast_1d(np.asarray(x, float)).tolist()


def flap_moment(r_m, Fn_N_m, r_hub_m):
    """The flapwise bending moment at the hub radius and at every section, from the
    out-of-plane force per length F_n at the sections r (m from the shaft):
      M(x) = sum over sections r_j > x of F_n,j dr_j (r_j - x)
    dr_j: section j reaches from the midpoint with its inner neighbor (r_hub for the first)
    to the midpoint with its outer neighbor (the last one as far out as in).
    Returns {"M_Nm": [M(r_hub), M(r_1), ..., M(r_n)]}."""
    raise NotImplementedError


def cap_thickness(h_m, w_m, M_d_Nm, M_del_Nm, Xc_Pa, Xt_Pa, m, gamma_m, gamma_mf, n_eq, t_min_m):
    """Spar-cap thickness at each station (two flanges of width w, depth h):
      t (h - t) = A,  t = (h - sqrt(h^2 - 4 A)) / 2
      ultimate A = |M_d| gamma_m / (w X_c);  fatigue A = |M_DEL| / (w dsig),
      dsig = 2 X_t n_eq^(-1/m) / gamma_mf;  t = max(ultimate, fatigue, t_min)
    Returns {"t_ult_m": [...], "t_fat_m": [...], "t_m": [...]}."""
    raise NotImplementedError


def tip_deflection(s_m, EI_Nm2, M_Nm):
    """Tip deflection of the blade as a cantilever (s from the root): curvature
    M/EI, slope = its integral, deflection = the slope's integral (trapezoids; zero at the
    root).  Returns {"delta_m": [tip deflection]}."""
    raise NotImplementedError


def stiffness_factor(s_m, EI_rest_Nm2, E_Pa, w_m, h_m, t_m, M_Nm, delta_allow_m):
    """The smallest factor k >= 1 on the cap thicknesses t for which the tip deflection
    under M, with EI = EI_rest + 2 E w (k t) ((h - k t)/2)^2, is at most delta_allow.  If k = 1
    already fits, k = 1.  Otherwise bisect between 1 and k_max = min(20, min over the stations
    with t > 0 of h / (3 t)) -- the flange stiffness t (h - t)^2 peaks at t = h/3 and falls
    beyond it -- with 60 halvings, keeping the upper end.
    Returns {"k": [k], "delta_m": [the deflection at k]}."""
    raise NotImplementedError


def tip_clearance(L_m, r_hub_m, cone_deg, tilt_deg, overhang_m, prebend_m, z_hub_m, tower_z,
                  tower_D):
    """Gap between the tip of the downward blade and the tower (x downwind, z up):
      a = (r_hub + L) sin(cone) + prebend;  b = (r_hub + L) cos(cone)
      x_tip = -overhang - a cos(tilt) - b sin(tilt);  z_tip = z_hub + a sin(tilt) - b cos(tilt)
      clearance = -x_tip - D_tower(z_tip) / 2   (D_tower interpolated in tower_z, tower_D)
    Returns {"clearance_m": [...], "x_tip_m": [...], "z_tip_m": [...]}."""
    raise NotImplementedError


def rotor_inertia(s_m, m_kg_m, r_hub_m, cone_deg, B, J_hub_kg_m2, J_gen_kg_m2):
    """The rotor's inertia about the shaft: J_blades = B x int m(s) ((r_hub + s)
    cos(cone))^2 ds (trapezoids, s from the blade root), J = J_blades + J_hub + J_gen.
    Returns {"J_blades_kg_m2": [...], "J_kg_m2": [...]}."""
    raise NotImplementedError


def ring_life(kind, d_pw_m, D_m, Z, rows, F_r_N, F_a_N, M_Nm, movement, revs_req):
    """Life of a pitch-bearing slewing ring by the DG03 2024 approximate method.

    kind "ball" (four-point contact, `rows` rows of Z balls of diameter D, alpha 45 deg) or
    "three-row roller" (axial rows of Z rollers of diameter and length D, a radial row of the
    same); d_pw the pitch diameter; per duty-cycle condition the loads F_r, F_a, M and the
    movement (weight); revs_req the revolutions of summed pitch movement over the life.
      ball:   C_a = 1.3 f_c (rows cos a)^0.7 Z^(2/3) tan a x 3.647 D^1.4 (D in mm > 25.4;
              D^1.8 without 3.647 below), f_c from DG03 Table 2 (alpha 45) at
              gamma = D cos a / d_pw, x 1.243 (conformity 0.52);
              P = 0.75 F_r + F_a + 2.5 M / d_pw;  P_a = (sum w P^3 / sum w)^(1/3);
              L10 = (C_a / P_a)^3
      roller: C_a = f_c,ax D^(7/9) Z^(3/4) D^(29/27), C_r = 1.1 f_c,rad (same), f_c from DG03
              Table 4 at D / d_pw;  P = F_a + 2.5 M / d_pw, P_a and P_r = F_r averaged with
              the exponent 10/3;  L_a = (C_a/P_a)^(10/3), L_r = (C_r/P_r)^(10/3),
              L10 = (L_a^(-9/8) + L_r^(-9/8))^(-8/9)
      life_ratio = L10 x 1e6 / revs_req
    The f_c tables are in your homework.
    Returns {"C_a_N": [...], "P_a_N": [...], "L10_Mrev": [...], "life_ratio": [...]}."""
    raise NotImplementedError


def actuator_torque(F_r_N, F_a_N, M_Nm, d_pw_m, mu, start_factor, J_pitch_kg_m2, alpha_rad_s2):
    """The pitch actuator's torque: bearing friction (DG03 eq. 47)
      T_f = mu d_pw / 2 (4.4 M / d_pw + 2.2 F_r + F_a)
    and T_act = start_factor T_f + J_pitch alpha.
    Returns {"T_f_Nm": [...], "T_act_Nm": [...]}."""
    raise NotImplementedError
