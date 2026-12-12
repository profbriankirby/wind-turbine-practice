"""
rotor_dynamics.py -- Control D1: rotor dynamics of the NREL 5-MW.

Your name:

Write the two functions below: the rotor-speed equation of the NREL 5-MW
(rotor_acceleration) and its time integration with the classical fourth-order Runge-Kutta
method (simulate).  The equations are in your homework and in the docstrings.  The
aerodynamics come as a table of the power coefficient Cp over tip-speed ratio and pitch,
with a helper cp() that interpolates it -- use the helper, so your numbers match the
grader's.  You may use numpy.  Keep the function names and arguments exactly as given: the
grader calls them, and passes the turbine as a dict (the hidden Gradescope cases pass
turbines with other numbers, so do not hard-code any).
"""

import numpy as np


def cp(table, lam, pitch_deg):
    """Power coefficient at tip-speed ratio lam and pitch pitch_deg (deg): bilinear
    interpolation of table (given -- do not change it).

    table: {"lambda": [...], "pitch_deg": [...], "Cp": [[Cp at each pitch] for each lambda]}.
    Values outside the table are clipped to its edge."""
    L = np.asarray(table["lambda"], float)
    B = np.asarray(table["pitch_deg"], float)
    C = np.asarray(table["Cp"], float)
    x = min(max(float(lam), L[0]), L[-1])
    y = min(max(float(pitch_deg), B[0]), B[-1])
    i = int(np.clip(np.searchsorted(L, x) - 1, 0, L.size - 2))
    j = int(np.clip(np.searchsorted(B, y) - 1, 0, B.size - 2))
    tx = (x - L[i]) / (L[i + 1] - L[i])
    ty = (y - B[j]) / (B[j + 1] - B[j])
    return float((1 - tx) * (1 - ty) * C[i, j] + tx * (1 - ty) * C[i + 1, j]
                 + (1 - tx) * ty * C[i, j + 1] + tx * ty * C[i + 1, j + 1])


def rotor_acceleration(Omega_rad_s, U_m_s, pitch_deg, turbine):
    """The torques on the rotor and its angular acceleration at each pair
    (Omega_rad_s[i], U_m_s[i]) of rotor speed (rad/s, > 0) and wind speed (m/s), at the
    collective pitch pitch_deg (deg).

    turbine (dict): J_kg_m2 (drivetrain inertia on the rotor shaft), R_m (rotor radius),
    rho_kg_m3 (air density), k_gen_Nms2 (generator gain k), aero (the aerodynamics):
      {"kind": "table", "cp_table": {...}}   Q_aero = P / Omega,
                                             P = (1/2) rho pi R^2 U^3 cp(table, lam, pitch),
                                             lam = Omega R / U
      {"kind": "constant", "Q_Nm": Q}        Q_aero = Q (a test case with a closed form)
    Generator: Q_gen = -k Omega^2 (it brakes the rotor).
    Equation of motion: J dOmega/dt = Q_aero + Q_gen.

    Returns a dict of three lists, one entry per pair:
      Q_aero_Nm, Q_gen_Nm (N m), dOmega_dt_rad_s2 (rad/s^2).
    """
    n = len(Omega_rad_s)
    out = {"Q_aero_Nm": [0.0] * n, "Q_gen_Nm": [0.0] * n, "dOmega_dt_rad_s2": [0.0] * n}
    # replace: fill each entry by the equations above
    return out


def simulate(turbine, wind, pitch_deg, Omega0_rad_s, t_end_s, dt_s):
    """The rotor speed from t = 0 to t_end_s, integrated with classical RK4 at the
    fixed step dt_s (s), from the initial speed Omega0_rad_s (rad/s), at fixed pitch.

    wind (dict): t_s and U_m_s, two lists of equal length: the wind speed is linear in time
    between these points and constant beyond them (numpy.interp does exactly this).
    turbine: as in rotor_acceleration.

    RK4, with f(t, Omega) = (Q_aero(Omega, U(t)) + Q_gen(Omega)) / J and step h = dt_s:
      k1 = f(t, W);  k2 = f(t + h/2, W + h k1/2);  k3 = f(t + h/2, W + h k2/2);
      k4 = f(t + h, W + h k3);  W_next = W + h (k1 + 2 k2 + 2 k3 + k4) / 6
    (the wind is evaluated at each stage's own time).

    Returns a dict of two lists of round(t_end_s / dt_s) + 1 entries:
      t_s (0, dt, 2 dt, ...; for the figures), Omega_rad_s (graded).
    """
    n = int(round(t_end_s / dt_s))
    out = {"t_s": [i * dt_s for i in range(n + 1)], "Omega_rad_s": [0.0] * (n + 1)}
    # replace: integrate with RK4
    return out
