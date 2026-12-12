"""
pitch_control.py -- Control F1: pitch control of the NREL 5-MW.

Your name:

Write the three functions below: the gain-scheduled gains of the NREL 5-MW's
pitch controller (pitch_gains), the start-up pitch schedule (start_pitch), and the PI pitch
controller with its rate-limited actuator, sample by sample (pitch_controller).  The rules
are in your homework and in the docstrings.  You may use numpy.  Keep the function names and
arguments exactly as given: the grader calls them, and passes the parameters as a dict (the
hidden Gradescope cases pass other numbers, so do not hard-code any).
"""

import numpy as np


def pitch_gains(beta_deg, params):
    """The scheduled PI gains at each pitch in the list beta_deg (deg).

    params (dict): J_kg_m2 (drivetrain inertia), Omega_ref_rad_s (speed set point),
    dPdbeta0_W_rad (dP/dbeta at zero pitch, W/rad, negative), theta_K_deg (the pitch at which
    dP/dbeta doubles), wn_rad_s and zeta (the closed loop's natural frequency and damping),
    schedule_range_deg ([lo, hi]: the pitch is held within this range for the schedule),
    pitch_min_deg, pitch_max_deg, rate_max_deg_s (used by pitch_controller).

      Kp0 = 2 zeta wn J Omega_ref / (-dP/dbeta0),   Ki0 = wn^2 J Omega_ref / (-dP/dbeta0)
      (rad per rad/s and rad per rad: multiply by 180/pi for deg)
      GK(beta) = 1 / (1 + beta_s / theta_K),  beta_s = beta held within schedule_range_deg
      Kp = GK Kp0,  Ki = GK Ki0

    Returns a dict of two lists, one entry per pitch: Kp_deg_s (deg per rad/s), Ki_deg (deg
    per rad).
    """
    n = len(beta_deg)
    out = {"Kp_deg_s": [0.0] * n, "Ki_deg": [0.0] * n}
    # replace: compute Kp0, Ki0 and the schedule
    return out


def start_pitch(lambda_, table, pitch_min_deg, pitch_max_deg):
    """The start-up pitch (deg) at each tip-speed ratio in the list lambda_: the
    pitch that gives the rotor the largest aerodynamic TORQUE coefficient CQ.

    table (dict): lambda, pitch_deg (lists), Cp and CQ ([[value at each pitch] for each
    lambda]).
      1. at each table tip-speed ratio: among the table pitches with
         pitch_min_deg <= pitch <= pitch_max_deg, the one of largest CQ;
      2. refine it: through that point and its two neighbors (when both exist) fit the
         parabola CQ = a beta^2 + b beta + c; if a < 0, take its vertex -b/(2a), kept between
         the two neighbors' pitches; otherwise keep the table pitch;
      3. at each requested lambda, interpolate these pitches linearly in lambda
         (numpy.interp: held at the table's ends).

    Returns a dict with one list: pitch_deg.
    """
    out = {"pitch_deg": np.zeros(len(lambda_)).tolist()}
    # replace: steps 1-3
    return out


def pitch_controller(Omega_f_rad_s, dt_s, params):
    """The PI pitch controller and its actuator, one sample per filtered rotor speed
    Omega_f_rad_s[n] (rad/s), every dt_s seconds.

    params: as in pitch_gains, plus beta0_deg (the pitch before the first sample).
    At each sample, with the actual pitch beta (beta0 at the first):
      e = Omega_f - Omega_ref;  g = GK(beta)  (the schedule at the ACTUAL pitch)
      I = beta0 before the first sample; then I = clip(I + g Ki0 e dt, pitch_min, pitch_max)
      beta_dem = clip(g Kp0 e + I, pitch_min, pitch_max)
      record beta_dem and beta; then move the pitch toward the demand by at most
      rate_max_deg_s dt, and clip it to [pitch_min, pitch_max].

    Returns a dict of two lists, one entry per sample: beta_dem_deg, beta_deg (the pitch at
    the sample, before its move).
    """
    n = len(Omega_f_rad_s)
    out = {"beta_dem_deg": [0.0] * n, "beta_deg": [0.0] * n}
    # replace: the PI with the clamp and the rate-limited actuator
    return out
