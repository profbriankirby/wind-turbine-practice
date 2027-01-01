"""
rotor_dynamics.py -- Open-Loop Wind Turbine Rotor Dynamics (D1: the NREL 5-MW).

Your name:

Write the two functions below: the rotor-speed equation of the NREL 5-MW
(rotor_acceleration) and its time integration with the classical fourth-order Runge-Kutta
method (simulate).  The equations are in the module's PDF and in the docstrings.  The
aerodynamics come as a table of the power coefficient Cp over tip-speed ratio and pitch,
with the helper cp() of windpower/given.py that interpolates it -- use the helper, so your
numbers match the grader's.  This file is part of your package windpower: keep it in
your windpower folder.  You may use numpy.  Keep the function names and arguments exactly as given: the
grader calls them, and passes the turbine as a dict (the hidden Gradescope cases pass
turbines with other numbers, so do not hard-code any).
"""

import numpy as np

from windpower.given import cp   # the course's table helper (given; do not change it)

_GIVEN = (np, cp)                  # numpy and cp(), for your use


def rotor_acceleration(Omega_rad_s, U_m_s, pitch_deg, turbine):
    """The torques on the rotor and its angular acceleration at each pair
    (Omega_rad_s[i], U_m_s[i]) of rotor speed (rad/s, > 0) and wind speed (m/s), at the
    collective pitch pitch_deg (deg).

    Inputs (from the interface table):
      Omega_rad_s (list of n floats, rad/s): rotor speeds Omega (> 0)
      U_m_s (list of n floats, m/s): wind speeds U, paired with the rotor speeds
      pitch_deg (float, deg): collective pitch beta (held fixed)
      turbine (dict): the drivetrain and the rotor's aerodynamics
        turbine["J_kg_m2"] (float, kg m^2): inertia J of rotor and drivetrain on the rotor
            (low-speed) shaft
        turbine["R_m"] (float, m): rotor radius R
        turbine["rho_kg_m3"] (float, kg/m^3): air density rho
        turbine["k_gen_Nms2"] (float, N m s^2): generator gain k_g of the torque law Q_gen =
            -k_g Omega^2
        turbine["aero"] (dict): either "kind": "table", "cp_table": the performance table
            (Q_aero = P/Omega with C_P from the table) or "kind": "constant", "Q_Nm": Q (a
            constant torque, for a check with a closed form)

    Aerodynamics, by turbine["aero"]["kind"]:
      {"kind": "table", "cp_table": {...}}   Q_aero = P / Omega,
                                             P = (1/2) rho pi R^2 U^3 cp(table, lam, pitch),
                                             lam = Omega R / U
      {"kind": "constant", "Q_Nm": Q}        Q_aero = Q (a test case with a closed form)
    Generator: Q_gen = -k Omega^2 (it brakes the rotor).
    Equation of motion: J dOmega/dt = Q_aero + Q_gen.

    Returns (from the interface table):
      A dict with the keys:
        Q_aero_Nm (list of n floats, N m): aerodynamic torque Q_aero
        Q_gen_Nm (list of n floats, N m): generator torque Q_gen = -k_g Omega^2 (negative: it
            brakes the rotor)
        dOmega_dt_rad_s2 (list of n floats, rad/s^2): angular acceleration dOmega /dt =
            (Q_aero + Q_gen)/J"""
    n = len(Omega_rad_s)
    out = {"Q_aero_Nm": [0.0] * n, "Q_gen_Nm": [0.0] * n, "dOmega_dt_rad_s2": [0.0] * n}
    # replace: fill each entry by the equations above
    return out


def simulate(turbine, wind, pitch_deg, Omega0_rad_s, t_end_s, dt_s):
    """The rotor speed from t = 0 to t_end_s, integrated with classical RK4 at the
    fixed step dt_s (s), from the initial speed Omega0_rad_s (rad/s), at fixed pitch.

    Inputs (from the interface table):
      turbine (dict): the drivetrain and the rotor's aerodynamics
        turbine["J_kg_m2"] (float, kg m^2): inertia J of rotor and drivetrain on the rotor
            (low-speed) shaft
        turbine["R_m"] (float, m): rotor radius R
        turbine["rho_kg_m3"] (float, kg/m^3): air density rho
        turbine["k_gen_Nms2"] (float, N m s^2): generator gain k_g of the torque law Q_gen =
            -k_g Omega^2
        turbine["aero"] (dict): either "kind": "table", "cp_table": the performance table
            (Q_aero = P/Omega with C_P from the table) or "kind": "constant", "Q_Nm": Q (a
            constant torque, for a check with a closed form)
      wind (dict): the wind history: linear in time between the points, constant beyond them
          (numpy.interp)
        wind["t_s"] (list of m floats, s): times of the points
        wind["U_m_s"] (list of m floats, m/s): wind speed at those times
      pitch_deg (float, deg): collective pitch beta (held fixed)
      Omega0_rad_s (float, rad/s): rotor speed at t = 0
      t_end_s (float, s): end time
      dt_s (float, s): fixed RK4 time step Delta t

    RK4, with f(t, Omega) = (Q_aero(Omega, U(t)) + Q_gen(Omega)) / J and step h = dt_s:
      k1 = f(t, W);  k2 = f(t + h/2, W + h k1/2);  k3 = f(t + h/2, W + h k2/2);
      k4 = f(t + h, W + h k3);  W_next = W + h (k1 + 2 k2 + 2 k3 + k4) / 6
    (the wind is evaluated at each stage's own time).

    Returns (from the interface table):
      A dict with the keys:
        t_s (list of N+1 floats, s): times 0, Delta t, 2 Delta t, dots (N =
            round(t_end_s/dt_s)); for the figures, not graded
        Omega_rad_s (list of N+1 floats, rad/s): rotor speed Omega at those times"""
    n = int(round(t_end_s / dt_s))
    out = {"t_s": [i * dt_s for i in range(n + 1)], "Omega_rad_s": [0.0] * (n + 1)}
    # replace: integrate with RK4
    return out
