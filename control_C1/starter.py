"""
operating_point.py -- Wind Turbine Control Regions (C1: the NREL 5-MW).

Your name:

Write operating_points(U_m_s, turbine) below: for each wind speed, the IDEAL steady
operating point of the NREL 5-MW (the rules are in your homework and in the function's
docstring).  The aerodynamics come as a table of the power coefficient Cp over tip-speed
ratio and pitch, with the helper cp() of windpower/given.py that interpolates it -- use
the helper, so your numbers match the grader's.  This file is a module of your package
windpower: keep it in your windpower folder.  You may use numpy.  Keep the function
name and arguments exactly as given: the grader calls it, and passes the turbine as a
dict (the practice page and the hidden Gradescope cases pass turbines with other
numbers, so do not hard-code any).
"""

import numpy as np

from windpower.given import cp   # the course's table helper (given; do not change it)

_GIVEN = (np, cp)                  # numpy and cp(), for your use


def operating_points(U_m_s, turbine):
    """The ideal steady operating point at each wind speed in the list U_m_s (m/s).

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): wind speeds U at which to find the steady operating point
      turbine (dict): the turbine's data
        turbine["R_m"] (float, m): rotor radius R
        turbine["rho_kg_m3"] (float, kg/m^3): air density rho
        turbine["rated_power_W"] (float, W): rated ELECTRICAL power P_r
        turbine["generator_efficiency"] (float): generator efficiency eta = electrical /
            mechanical power
        turbine["rotor_speed_min_rad_s"] (float, rad/s): lowest allowed rotor speed Omega_min
        turbine["rotor_speed_rated_rad_s"] (float, rad/s): rated rotor speed Omega_r (the
            highest in steady operation)
        turbine["cut_in_m_s"] (float, m/s): cut-in wind speed
        turbine["cut_out_m_s"] (float, m/s): cut-out wind speed
        turbine["pitch_min_deg"] (float, deg): lowest allowed pitch
        turbine["pitch_max_deg"] (float, deg): highest allowed pitch
        turbine["feather_deg"] (float, deg): pitch of the parked (feathered) rotor
        turbine["cp_table"] (dict): the performance table
            (windpower/data/tables/<turbine>.json), for windpower.given.cp(table, lam,
            pitch_deg)
          turbine["cp_table"]["lambda"] (list of n_lambda floats): tip-speed ratios of the
              rows
          turbine["cp_table"]["pitch_deg"] (list of n_beta floats, deg): pitch angles of the
              columns
          turbine["cp_table"]["Cp"] (n_lambda lists of n_beta floats): power coefficient
              C_P(lambda, beta)

    Rules, for each wind speed U:
      1. Parked if U < cut_in_m_s or U > cut_out_m_s: brake on, pitch = feather_deg, rotor
         speed 0, power 0, Cp 0, region 0.
      2. The best point (lam*, pitch*) of the table: the largest Cp among its entries with
         pitch_min_deg <= pitch <= pitch_max_deg.
      3. Below rated: Omega = lam* U / R, limited to rotor_speed_min_rad_s <= Omega <=
         rotor_speed_rated_rad_s; lam = Omega R / U; pitch = the table pitch (within the
         limits) with the largest cp(table, lam, pitch); Cp = that value;
         P_elec = efficiency x (1/2) rho pi R^2 U^3 Cp.  If P_elec <= rated_power_W:
         region 2, done.
      4. Above rated (region 3): Omega = rotor_speed_rated_rad_s; lam_r = Omega R / U;
         pitch = the pitch at or above the best table pitch at lam_r (toward feather) where
         cp(table, lam_r, pitch) = rated_power_W / (efficiency (1/2) rho pi R^2 U^3); the
         first such crossing, found between consecutive table pitches (cp is linear there).
         If no pitch reaches it at rated speed, use the best pitch at lam_r.
         P_elec = efficiency x (1/2) rho pi R^2 U^3 Cp.

    Returns (from the interface table):
      A dict with the keys:
        pitch_deg (list of n floats, deg): pitch beta at each wind speed
        Omega_rad_s (list of n floats, rad/s): rotor speed Omega (0 when parked)
        P_elec_W (list of n floats, W): electrical power P = eta (1/2) rho pi R^2 U^3 C_P
        brake_on (list of n ints): 1 when parked with the brake on, else 0
        region (list of n ints): control region: 0 parked, 2 below rated, 3 above rated
        Cp (list of n floats): power coefficient C_P at the operating point"""
    n = len(U_m_s)
    out = {"pitch_deg": [0.0] * n, "Omega_rad_s": [0.0] * n, "P_elec_W": [0.0] * n,
           "brake_on": [0] * n, "region": [0] * n, "Cp": [0.0] * n}
    # replace: fill each entry by the rules above
    return out
