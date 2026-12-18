"""
design_loads.py -- Wind Turbine Design-Load Table Building Blocks (I3: the small SG604x turbine).

Your name:

Write the six functions below: the building blocks of the small SG604x turbine's design-load
table -- the extreme operating gust (eog_wind), the wind-speed bins (rayleigh_bins), rainflow
counting and the lifetime damage-equivalent load (fatigue_del), the root moments in the
pitched blade's frame (blade_frame), the design table with the partial safety factors
(design_table), and the small-turbine simplified load model (slm_loads).  The rules are in
your homework and in the docstrings.  This file is a module of your package windpower: keep
it in your windpower folder.  You may use numpy.  Keep the function names and arguments
exactly as given: the grader calls them (the hidden Gradescope cases pass other numbers, so
do not hard-code any).  Every output is a list, even a single number.
"""

import numpy as np


def as_list(x):
    """Given: any number, list or numpy array -> a list of plain floats (the outputs' form)."""
    return np.atleast_1d(np.asarray(x, float)).tolist()


def eog_wind(t_s, U_hub_m_s, D_m, z_hub_m, iec_class, turb_class, t0_s):
    """The extreme operating gust of IEC 61400-1 (eqs. 5, 11, 17-18) at the times t_s.

    V_ref = 50, 42.5, 37.5 m/s for classes "I", "II", "III"; I_ref = 0.16, 0.14, 0.12 for
    turbulence classes "A", "B", "C".
      sigma_1 = I_ref (0.75 V_hub + 5.6);  Lambda_1 = 0.7 z_hub (z_hub <= 60 m) else 42 m
      V_e1 = 0.8 x 1.4 V_ref
      V_gust = min(1.35 (V_e1 - V_hub), 3.3 sigma_1 / (1 + 0.1 D / Lambda_1))
      V(t) = V_hub - 0.37 V_gust sin(3 pi tau / T) (1 - cos(2 pi tau / T)),
             tau = t - t0 in [0, T], T = 10.5 s; V_hub elsewhere
    Returns {"U_m_s": [V at each t], "V_gust_m_s": [V_gust]}."""
    raise NotImplementedError


def rayleigh_bins(edges_m_s, V_ave_m_s):
    """The probability of each wind-speed bin [edges[k], edges[k+1]) for a Rayleigh
    distribution of mean V_ave: F(V) = 1 - exp(-(pi/4)(V / V_ave)^2).
    Returns {"p": [one probability per bin]}."""
    raise NotImplementedError


def fatigue_del(histories, repeats, m, n_eq):
    """The lifetime damage-equivalent load of several load histories.

    Rainflow-count each history (ASTM E1049 three-point method): keep its turning points
    (first point, every peak and valley, last point); push them on a stack; whenever the
    newest range X = |s[-1] - s[-2]| is at least the one before it, Y = |s[-2] - s[-3]|,
    count Y -- as a HALF cycle if it contains the stack's first point (then drop that
    point), else as a FULL cycle (drop Y's two points, keep the newest).  The ranges left on
    the stack at the end are half cycles.  Then, with n_i the counts (1 or 0.5) and S_i the
    ranges,
      DEL = ( sum over histories of repeats x sum_i n_i S_i^m  /  n_eq )^(1/m)
    Returns {"DEL": [DEL], "cycles": [sum over histories of repeats x sum_i n_i]}."""
    raise NotImplementedError


def blade_frame(M_oop_Nm, M_ip_Nm, pitch_deg):
    """Root moments rotated from the rotor frame (out of plane, in plane) into the
    pitched blade's frame, element by element:
      M_flap,b = M_oop cos(beta) + M_ip sin(beta);  M_edge,b = -M_oop sin(beta) + M_ip cos(beta)
    Returns {"M_flap_b_Nm": [...], "M_edge_b_Nm": [...]}."""
    raise NotImplementedError


def design_table(cases, channels):
    """The design load of each channel (IEC 61400-1 Table 3).

    cases: list of {"name": str, "class": "N" or "A", "extremes": {channel: characteristic
    load}}; channels: the channel names to tabulate.  For each channel: gamma_f |load| for
    every case (gamma_f = 1.35 for N, 1.1 for A), the largest of them, and its case's index.
    Returns {"design": [one per channel], "governing": [case index per channel, as a float]}."""
    raise NotImplementedError


def slm_loads(design):
    """The simplified load model of IEC 61400-2:2006 (7.4) for a small turbine.

    design (dict): B, R (m), rho (kg/m^3), P_design (W), eta, lambda_design, n_design and
    n_max (rpm), m_B (kg), R_cog (m), I_B (kg m^2), m_r (kg), L_rb, L_rt (m), A_proj_B (m^2),
    V_ave, V_ref, V_e50 (m/s), M_brake (N m), T_d (s).  w = n pi/30; Q_design = P_design /
    (eta w_design); C_l,max = 2.0; g = 9.81 m/s^2.  Your homework lists the equations of cases
    A-I.  Returns:
      "A_ranges":      [dF_zB, dM_xB, dM_yB, dF_x,shaft, dM_x,shaft, dM_shaft]  (case A)
      "flap_BCHI_Nm":  [M_yB of B, C, H, I]
      "torque_FG_Nm":  [M_x,shaft of F, G]
      "bending_BE_Nm": [M_shaft of B, E]
      "thrust_DH_N":   [F_x,shaft of D, H]
      "design":        3.0 x the largest of: flapwise, thrust, torque, bending (that order)"""
    raise NotImplementedError
