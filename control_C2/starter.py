"""
operating_point.py -- Control C2: steady operating point of the IEA 15-MW.

Your name:

Write operating_points(U_m_s, turbine) below: for each wind speed, the IDEAL steady
operating point of the IEA 15-MW (the rules are in your homework and in the function's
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

    turbine (dict): R_m (rotor radius, m), rho_kg_m3 (air density), rated_power_W (rated
    ELECTRICAL power), generator_efficiency (electrical / mechanical power),
    rotor_speed_min_rad_s, rotor_speed_rated_rad_s, cut_in_m_s, cut_out_m_s, pitch_min_deg,
    pitch_max_deg, feather_deg, cp_table (the table for cp()).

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

    Returns a dict of lists, one entry per wind speed:
      pitch_deg, Omega_rad_s, P_elec_W, brake_on (1 or 0), region (0, 2 or 3), Cp.
    """
    n = len(U_m_s)
    out = {"pitch_deg": [0.0] * n, "Omega_rad_s": [0.0] * n, "P_elec_W": [0.0] * n,
           "brake_on": [0] * n, "region": [0] * n, "Cp": [0.0] * n}
    # replace: fill each entry by the rules above
    return out
