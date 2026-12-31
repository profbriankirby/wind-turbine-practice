"""
design_loads.py -- Wind Turbine Design-Load Table Building Blocks (I3: the small SG604x turbine).

Your name:

Write the six functions below: the building blocks of the small SG604x turbine's design-load
table -- the extreme operating gust (eog_wind), the wind-speed bins (rayleigh_bins), rainflow
counting and the lifetime damage-equivalent load (fatigue_del), the root moments in the
pitched blade's frame (blade_frame), the design table with the partial safety factors
(design_table), and the small-turbine simplified load model (slm_loads).  The rules are in
the module's PDF and in the docstrings.  This file is part of your package windpower: keep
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

    Inputs (from the interface table):
      t_s (list of n floats, s): times at which to give the wind
      U_hub_m_s (float, m/s): hub-height wind speed V_hub before the gust
      D_m (float, m): rotor diameter D
      z_hub_m (float, m): hub height z_hub
      iec_class (str): wind class: "I", "II" or "III" (sets V_ref)
      turb_class (str): turbulence class: "A", "B" or "C" (sets I_ref)
      t0_s (float, s): time at which the 10.5-s gust starts

    V_ref = 50, 42.5, 37.5 m/s for classes "I", "II", "III"; I_ref = 0.16, 0.14, 0.12 for
    turbulence classes "A", "B", "C".
      sigma_1 = I_ref (0.75 V_hub + 5.6);  Lambda_1 = 0.7 z_hub (z_hub <= 60 m) else 42 m
      V_e1 = 0.8 x 1.4 V_ref
      V_gust = min(1.35 (V_e1 - V_hub), 3.3 sigma_1 / (1 + 0.1 D / Lambda_1))
      V(t) = V_hub - 0.37 V_gust sin(3 pi tau / T) (1 - cos(2 pi tau / T)),
             tau = t - t0 in [0, T], T = 10.5 s; V_hub elsewhere

    Returns (from the interface table):
      A dict with the keys:
        U_m_s (list of n floats, m/s): wind speed V(t) at each time
        V_gust_m_s (list of 1 float, m/s): gust magnitude V_gust"""
    raise NotImplementedError


def rayleigh_bins(edges_m_s, V_ave_m_s):
    """The probability of each wind-speed bin [edges[k], edges[k+1]) for a Rayleigh
    distribution of mean V_ave: F(V) = 1 - exp(-(pi/4)(V / V_ave)^2).

    Inputs (from the interface table):
      edges_m_s (list of k+1 floats, m/s): bin edges; bin j is [edges[j], edges[j+1])
      V_ave_m_s (float, m/s): annual mean wind speed V_ave at hub height

    Returns (from the interface table):
      A dict with the keys:
        p (list of k floats): probability of each bin"""
    raise NotImplementedError


def fatigue_del(histories, repeats, m, n_eq):
    """The lifetime damage-equivalent load of several load histories.

    Inputs (from the interface table):
      histories (list of h lists of floats): load histories (any load unit, e.g. N m); lengths
          may differ
      repeats (list of h floats): how many times each history occurs in the lifetime
      m (float): S-N (Woehler) slope m
      n_eq (float): equivalent number of cycles N_eq of the DEL

    Rainflow-count each history (ASTM E1049 three-point method): keep its turning points
    (first point, every peak and valley, last point); push them on a stack; whenever the
    newest range X = |s[-1] - s[-2]| is at least the one before it, Y = |s[-2] - s[-3]|,
    count Y -- as a HALF cycle if it contains the stack's first point (then drop that
    point), else as a FULL cycle (drop Y's two points, keep the newest).  The ranges left on
    the stack at the end are half cycles.  Then, with n_i the counts (1 or 0.5) and S_i the
    ranges,
      DEL = ( sum over histories of repeats x sum_i n_i S_i^m  /  n_eq )^(1/m)

    Returns (from the interface table):
      A dict with the keys:
        DEL (list of 1 float): lifetime damage-equivalent load range, in the histories' unit
        cycles (list of 1 float): total counted cycles, sum repeats times sum_i n_i"""
    raise NotImplementedError


def blade_frame(M_oop_Nm, M_ip_Nm, pitch_deg):
    """Root moments rotated from the rotor frame (out of plane, in plane) into the
    pitched blade's frame, element by element:
      M_flap,b = M_oop cos(beta) + M_ip sin(beta);  M_edge,b = -M_oop sin(beta) + M_ip cos(beta)

    Inputs (from the interface table):
      M_oop_Nm (list of n floats, N m): root moment out of the rotor plane
      M_ip_Nm (list of n floats, N m): root moment in the rotor plane
      pitch_deg (list of n floats, deg): pitch beta at each sample

    Returns (from the interface table):
      A dict with the keys:
        M_flap_b_Nm (list of n floats, N m): flapwise moment in the pitched blade's frame
        M_edge_b_Nm (list of n floats, N m): edgewise moment in the pitched blade's frame"""
    raise NotImplementedError


def design_table(cases, channels):
    """The design load of each channel (IEC 61400-1 Table 3).

    Inputs (from the interface table):
      cases (list of dicts): load cases, each "name": str, "class": "N" (normal) or "A"
          (abnormal), "extremes": channel: characteristic load
      channels (list of c str): channel names to tabulate (keys of each case's extremes)

    For each channel: gamma_f |load| for every case (gamma_f = 1.35 for N, 1.1 for A), the
    largest of them, and its case's index.

    Returns (from the interface table):
      A dict with the keys:
        design (list of c floats): design load of each channel, gamma_f |F_k| of the governing
            case (the channel's unit)
        governing (list of c floats): index of the governing case of each channel (a whole
            number, as a float)"""
    raise NotImplementedError


def slm_loads(design):
    """The simplified load model of IEC 61400-2:2006 (7.4) for a small turbine.

    Inputs (from the interface table):
      design (dict): the small turbine's design data for the simplified load model of IEC
          61400-2
        design["B"] (int): number of blades B
        design["R"] (float, m): rotor radius R
        design["rho"] (float, kg/m^3): air density rho
        design["P_design"] (float, W): design electrical power
        design["eta"] (float): efficiency from rotor to electrical output
        design["lambda_design"] (float): design tip-speed ratio
        design["n_design"] (float, rpm): design rotor speed
        design["n_max"] (float, rpm): largest rotor speed
        design["m_B"] (float, kg): mass of one blade
        design["R_cog"] (float, m): radius of a blade's center of gravity
        design["I_B"] (float, kg m^2): flapwise inertia of one blade about the rotor center
        design["m_r"] (float, kg): rotor mass (blades and hub)
        design["L_rb"] (float, m): distance from the rotor center to the first bearing
        design["L_rt"] (float, m): distance from the rotor center to the yaw axis
        design["A_proj_B"] (float, m^2): projected (planform) area of one blade
        design["V_ave"] (float, m/s): annual mean wind speed
        design["V_ref"] (float, m/s): reference wind speed of the class
        design["V_e50"] (float, m/s): 50-year extreme wind speed
        design["M_brake"] (float, N m): brake torque on the rotor shaft
        design["T_d"] (float, s): response time of the brake

    w = n pi/30; Q_design = P_design / (eta w_design); C_l,max = 2.0; g = 9.81 m/s^2.  Your
    module's PDF lists the equations of cases A-I.

    Returns (from the interface table):
      A dict with the keys:
        A_ranges (list of 6 floats, N or N m): case A (fatigue) ranges: Delta F_zB [N], Delta
            M_xB, Delta M_yB [N m], Delta F_x,shaft [N], Delta M_x,shaft, Delta M_shaft [N m]
        flap_BCHI_Nm (list of 4 floats, N m): blade flapwise moment M_yB of cases B, C, H, I
        torque_FG_Nm (list of 2 floats, N m): shaft torque M_x,shaft of cases F, G
        bending_BE_Nm (list of 2 floats, N m): shaft bending moment M_shaft of cases B, E
        thrust_DH_N (list of 2 floats, N): shaft thrust F_x,shaft of cases D, H
        design (list of 4 floats, N m or N): design loads, 3.0 times the largest flapwise
            moment [N m], thrust [N], torque [N m], bending moment [N m]"""
    raise NotImplementedError
