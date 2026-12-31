"""
blade_structure.py -- Blade Bending, Pitch Drive and Bearing (J3: the small SG604x turbine).

Your name:

Write the eight functions below for the small SG604x turbine: the flapwise moment along
the blade (flap_moment), the spar caps for strength and fatigue (cap_thickness), the tip
deflection (tip_deflection), the stiffness the tower clearance demands (stiffness_factor),
the clearance itself (tip_clearance), the rotor's inertia (rotor_inertia), the pitch
bearing's life (ring_life) and the pitch actuator's torque (actuator_torque).  The rules are
in the module's PDF and in the docstrings.  This file is part of your package windpower:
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

    Inputs (from the interface table):
      r_m (list of n floats, m): radius r of each blade section, from the shaft
      Fn_N_m (list of n floats, N/m): out-of-plane force per unit span F_n at each section
      r_hub_m (float, m): hub radius (the blade root)

    Returns (from the interface table):
      A dict with the keys:
        M_Nm (list of n+1 floats, N m): flapwise bending moment at the hub radius, then at
            each section"""
    raise NotImplementedError


def cap_thickness(h_m, w_m, M_d_Nm, M_del_Nm, Xc_Pa, Xt_Pa, m, gamma_m, gamma_mf, n_eq, t_min_m):
    """Spar-cap thickness at each station (two flanges of width w, depth h):
      t (h - t) = A,  t = (h - sqrt(h^2 - 4 A)) / 2
      ultimate A = |M_d| gamma_m / (w X_c);  fatigue A = |M_DEL| / (w dsig),
      dsig = 2 X_t n_eq^(-1/m) / gamma_mf;  t = max(ultimate, fatigue, t_min)

    Inputs (from the interface table):
      h_m (list of n floats, m): depth h between the outer faces of the two spar caps at each
          station
      w_m (list of n floats, m): spar-cap width w
      M_d_Nm (list of n floats, N m): design (ultimate) flapwise moment M_d
      M_del_Nm (list of n floats, N m): fatigue damage-equivalent moment range M_DEL
      Xc_Pa (float, Pa): compressive strength X_c of the cap material
      Xt_Pa (float, Pa): tensile strength X_t of the cap material
      m (float): S-N slope m of the cap material
      gamma_m (float): partial safety factor of the material for ultimate strength
      gamma_mf (float): partial safety factor of the material for fatigue
      n_eq (float): equivalent number of cycles N_eq of the DEL
      t_min_m (float, m): smallest cap thickness

    Returns (from the interface table):
      A dict with the keys:
        t_ult_m (list of n floats, m): thickness needed for the ultimate load
        t_fat_m (list of n floats, m): thickness needed for fatigue
        t_m (list of n floats, m): cap thickness: the largest of the two and t_min"""
    raise NotImplementedError


def tip_deflection(s_m, EI_Nm2, M_Nm):
    """Tip deflection of the blade as a cantilever (s from the root): curvature
    M/EI, slope = its integral, deflection = the slope's integral (trapezoids; zero at the
    root).

    Inputs (from the interface table):
      s_m (list of n floats, m): distance s from the blade root of each station
      EI_Nm2 (list of n floats, N m^2): flapwise bending stiffness EI
      M_Nm (list of n floats, N m): flapwise bending moment M

    Returns (from the interface table):
      A dict with the keys:
        delta_m (list of 1 float, m): tip deflection delta"""
    raise NotImplementedError


def stiffness_factor(s_m, EI_rest_Nm2, E_Pa, w_m, h_m, t_m, M_Nm, delta_allow_m):
    """The smallest factor k >= 1 on the cap thicknesses t for which the tip deflection
    under M, with EI = EI_rest + 2 E w (k t) ((h - k t)/2)^2, is at most delta_allow.  If k = 1
    already fits, k = 1.  Otherwise bisect between 1 and k_max = min(20, min over the stations
    with t > 0 of h / (3 t)) -- the flange stiffness t (h - t)^2 peaks at t = h/3 and falls
    beyond it -- with 60 halvings, keeping the upper end.

    Inputs (from the interface table):
      s_m (list of n floats, m): distance s from the blade root
      EI_rest_Nm2 (list of n floats, N m^2): flapwise stiffness of everything but the caps
      E_Pa (float, Pa): modulus E of the cap material along the fibers
      w_m (list of n floats, m): cap width w
      h_m (list of n floats, m): depth h between the caps' outer faces
      t_m (list of n floats, m): cap thickness t sized for strength
      M_Nm (list of n floats, N m): flapwise moment of the deflection check
      delta_allow_m (float, m): allowed tip deflection

    Returns (from the interface table):
      A dict with the keys:
        k (list of 1 float): smallest factor k ge 1 on the cap thicknesses that meets the
            allowed deflection
        delta_m (list of 1 float, m): tip deflection with the factor applied"""
    raise NotImplementedError


def tip_clearance(L_m, r_hub_m, cone_deg, tilt_deg, overhang_m, prebend_m, z_hub_m, tower_z,
                  tower_D):
    """Gap between the tip of the downward blade and the tower (x downwind, z up):
      a = (r_hub + L) sin(cone) + prebend;  b = (r_hub + L) cos(cone)
      x_tip = -overhang - a cos(tilt) - b sin(tilt);  z_tip = z_hub + a sin(tilt) - b cos(tilt)
      clearance = -x_tip - D_tower(z_tip) / 2   (D_tower interpolated in tower_z, tower_D)

    Inputs (from the interface table):
      L_m (float, m): blade length L
      r_hub_m (float, m): hub radius
      cone_deg (float, deg): rotor cone (precone) angle, positive away from the tower
      tilt_deg (float, deg): shaft tilt angle
      overhang_m (float, m): distance upwind from the tower axis to the rotor center
      prebend_m (float, m): upwind pre-bend of the blade tip
      z_hub_m (float, m): hub height
      tower_z (list of m floats, m): heights of the tower stations
      tower_D (list of m floats, m): outer diameter of the tower at those heights

    Returns (from the interface table):
      A dict with the keys:
        clearance_m (list of 1 float, m): gap between the tip of the downward blade and the
            tower surface (undeflected)
        x_tip_m (list of 1 float, m): downwind position of that tip from the tower axis
        z_tip_m (list of 1 float, m): height of that tip"""
    raise NotImplementedError


def rotor_inertia(s_m, m_kg_m, r_hub_m, cone_deg, B, J_hub_kg_m2, J_gen_kg_m2):
    """The rotor's inertia about the shaft: J_blades = B x int m(s) ((r_hub + s)
    cos(cone))^2 ds (trapezoids, s from the blade root), J = J_blades + J_hub + J_gen.

    Inputs (from the interface table):
      s_m (list of n floats, m): distance s from the blade root
      m_kg_m (list of n floats, kg/m): blade mass per unit length m(s)
      r_hub_m (float, m): hub radius
      cone_deg (float, deg): cone angle
      B (int): number of blades
      J_hub_kg_m2 (float, kg m^2): hub inertia about the shaft
      J_gen_kg_m2 (float, kg m^2): generator (and gearbox) inertia referred to the rotor shaft

    Returns (from the interface table):
      A dict with the keys:
        J_blades_kg_m2 (list of 1 float, kg m^2): inertia of the blades about the shaft
        J_kg_m2 (list of 1 float, kg m^2): drivetrain inertia on the rotor shaft, J = J_blades
            + J_hub + J_gen"""
    raise NotImplementedError


def ring_life(kind, d_pw_m, D_m, Z, rows, F_r_N, F_a_N, M_Nm, movement, revs_req):
    """Life of a pitch-bearing slewing ring by the DG03 2024 approximate method.

    Inputs (from the interface table):
      kind (str): bearing type: "ball" (four-point contact) or "three-row roller"
      d_pw_m (float, m): pitch diameter d_pw of the rolling elements
      D_m (float, m): ball diameter, or roller diameter and length
      Z (int): rolling elements per row
      rows (int): number of rows (ball bearings)
      F_r_N (list of c floats, N): radial force of each duty-cycle condition
      F_a_N (list of c floats, N): axial force of each condition
      M_Nm (list of c floats, N m): tilting moment of each condition
      movement (list of c floats): weight of each condition: its share of the pitch movement
      revs_req (float, rev): revolutions of summed pitch movement over the design life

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
    The f_c tables are in the module's PDF.

    Returns (from the interface table):
      A dict with the keys:
        C_a_N (list of 1 float, N): basic dynamic axial load rating C_a
        P_a_N (list of 1 float, N): equivalent dynamic axial load P_a over the duty cycle
        L10_Mrev (list of 1 float, 10^6 rev): rating life L_10
        life_ratio (list of 1 float): L_10 / the required revolutions (at least 1 to pass)"""
    raise NotImplementedError


def actuator_torque(F_r_N, F_a_N, M_Nm, d_pw_m, mu, start_factor, J_pitch_kg_m2, alpha_rad_s2):
    """The pitch actuator's torque: bearing friction (DG03 eq. 47)
      T_f = mu d_pw / 2 (4.4 M / d_pw + 2.2 F_r + F_a)
    and T_act = start_factor T_f + J_pitch alpha.

    Inputs (from the interface table):
      F_r_N (float, N): radial force on the pitch bearing (design case)
      F_a_N (float, N): axial force
      M_Nm (float, N m): tilting moment
      d_pw_m (float, m): pitch diameter d_pw
      mu (float): friction coefficient mu of the bearing
      start_factor (float): factor on the friction torque for starting (breakaway)
      J_pitch_kg_m2 (float, kg m^2): blade inertia about the pitch axis
      alpha_rad_s2 (float, rad/s^2): pitch acceleration to provide

    Returns (from the interface table):
      A dict with the keys:
        T_f_Nm (list of 1 float, N m): friction torque of the bearing (DG03 eq. 47)
        T_act_Nm (list of 1 float, N m): actuator torque: start_factor times T_f + J alpha"""
    raise NotImplementedError
