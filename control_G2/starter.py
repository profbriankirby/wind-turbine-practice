"""
supervisor.py -- Control G2: the supervisor of the IEA 15-MW.

Your name:

Write the two functions below: the feather pitch of the IEA 15-MW from its
torque-coefficient table (feather_pitch), and its supervisor, the logic that parks, starts,
runs and stops the turbine, sample by sample (supervisor).  The rules are in your homework
and in the docstrings.  This file is a module of your package windpower: keep it in your
windpower folder.  You may use numpy.  Keep the function names and arguments exactly as
given: the grader calls them, and passes the parameters as a dict (the hidden Gradescope
cases pass other numbers, so do not hard-code any).
"""

import numpy as np

_GIVEN = (np,)                    # numpy, for your use


def feather_pitch(table, above_deg):
    """The feather pitch (deg): the pitch of zero aerodynamic torque at standstill.

    table: {"lambda": [...], "pitch_deg": [...], "CQ": [[CQ at each pitch] for each
    lambda], ...} (windpower/data/tables).  Along the table's FIRST row (its smallest
    tip-speed ratio, the rotor nearly at rest), find the first pitch >= above_deg where CQ
    changes from positive to zero or negative, and interpolate linearly between the two
    table pitches for CQ = 0.
    Returns a dict: feather_deg (a number).
    """
    return {"feather_deg": 0.0}            # replace


def supervisor(U_meas_m_s, Omega_rad_s, beta_deg, dt_s, params):
    """The supervisor's decisions at each sample k (time t = k dt_s), from the
    measured wind U_meas_m_s[k] (m/s), rotor speed Omega_rad_s[k] (rad/s) and pitch
    beta_deg[k] (deg).

    params (dict): U_cut_in_m_s, U_cut_out_m_s, U_restart_m_s, wind_filter_s (s),
    feather_deg, start_pitch_deg, start_tol_deg, start_schedule {"lambda", "pitch_deg"},
    start_ramp_s (s), overspeed_trip (x Omega_ref), Omega_ref_rad_s, Omega_cut_in_rad_s,
    R_m, pitch_min_deg, rate_max_deg_s, shutdown_rate_deg_s, emergency_rate_deg_s,
    brake_speed_fraction (x Omega_ref).

    Wind filter: U_f = (1 - a) U_meas + a U_f(previous), a = exp(-dt / wind_filter_s);
    U_f starts at the first measurement.
    Modes: 0 parked, 1 starting, 2 running, 3 stopping.  The first mode is parked if the
    rotor is at rest (Omega = 0) with beta >= feather - start_tol, else running.  At each
    sample, test (with this sample's U_f, Omega, beta) at most one change:
      parked -> starting   if U_cut_in <= U_f <= U_restart
      starting -> running  if |beta - start_pitch| <= start_tol (remember Omega and t here:
                           the start ramp begins)
      running -> stopping  if U_f > U_cut_out (a cut-out stop), else if
                           Omega > overspeed_trip Omega_ref (an overspeed stop)
      stopping -> parked   if Omega = 0 and beta >= feather - start_tol
    Commands of each mode (brake_on, generator_on, override_on: 0 or 1):
      parked    brake 1, generator 0, override 1, pitch target = feather
      starting  brake 1, generator 0, override 1, pitch target = start_pitch
      running   brake 0, generator 1, override 0, pitch target = the pitch FLOOR: pitch_min,
                raised to the start schedule's pitch at lambda_f = Omega R / max(U_f, 0.1)
                (linear interpolation, held at the schedule's ends) while
                Omega < Omega_cut_in
      stopping  brake 1 once Omega <= brake_speed_fraction Omega_ref (else 0), generator 1,
                override 1, pitch target = feather
    pitch_rate_deg_s: shutdown_rate (cut-out stop) or emergency_rate (overspeed stop) while
    stopping, else rate_max.
    speed_ref_rad_s: while running after a start, min(Omega_ref, Omega_0 + Omega_ref
    (t - t_0) / start_ramp_s) with Omega_0 and t_0 from the start; otherwise Omega_ref.

    Returns a dict of lists, one entry per sample: mode, U_f_m_s, brake_on, generator_on,
    override_on, pitch_target_deg, pitch_rate_deg_s, speed_ref_rad_s.
    """
    n = len(U_meas_m_s)
    out = {k: [0] * n for k in ("mode", "brake_on", "generator_on", "override_on")}
    out.update({k: [0.0] * n for k in ("U_f_m_s", "pitch_target_deg", "pitch_rate_deg_s",
                                         "speed_ref_rad_s")})
    # replace: one pass over the samples with the mode as state
    return out
