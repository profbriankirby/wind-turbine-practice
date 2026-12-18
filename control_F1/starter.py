"""
pitch_control.py -- Wind Turbine Collective Pitch Controller (F1: the NREL 5-MW).

Your name:

Write the four functions below: the gain-scheduled gains of the NREL 5-MW's
pitch controller (pitch_gains), the start-up pitch schedule (start_pitch), one sample of the
PI pitch controller (pitch_step) and one step of its rate-limited actuator
(pitch_actuator).  pitch_controller, given, runs the last two over a whole history; the
grader calls it, and the capstone (control H) calls pitch_step.  The rules are in your
homework and in the docstrings.  This file is a module of your package windpower: keep it
in your windpower folder.  You may use numpy.  Keep the function names and arguments
exactly as given: the grader calls them, and passes the parameters as a dict (the hidden
Gradescope cases pass other numbers, so do not hard-code any).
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


def pitch_step(state, Omega_f_rad_s, beta_deg, dt_s, params):
    """ONE sample of the PI pitch controller (without the actuator): the filtered
    rotor speed Omega_f_rad_s (rad/s) and the ACTUAL pitch beta_deg (deg) of this sample,
    every dt_s seconds.  state is None on the first sample, else the dict you returned last
    time.

    params: as in pitch_gains; pitch_min_deg is the lowest demand; Omega_set_rad_s, when the
    dict has it, is the speed set point (else Omega_ref_rad_s is): in the capstone, control H,
    the supervisor raises the floor and ramps the set point after a start.  The gains always
    use Omega_ref_rad_s.
      e = Omega_f - Omega_set;  g = GK(beta)  (the schedule at the ACTUAL pitch)
      I starts at the actual pitch (first sample); then I = clip(I + g Ki0 e dt, pitch_min,
      pitch_max)
      beta_dem = clip(g Kp0 e + I, pitch_min, pitch_max)

    Returns (outputs, new_state): outputs is a dict with beta_dem_deg; new_state is any dict
    you need next time (e.g. the integrator I).
    """
    # replace: the PI with the clamp
    return {"beta_dem_deg": 0.0}, {}


def pitch_actuator(beta_deg, beta_dem_deg, dt_s, params):
    """The pitch after one step of the actuator (deg): move from beta_deg toward the
    demand beta_dem_deg by at most rate_max_deg_s dt_s, then clip to
    [pitch_min_deg, pitch_max_deg].  (In the capstone the turbine's own actuator does this.)
    """
    # replace: the rate limit
    return 0.0


def pitch_controller(Omega_f_rad_s, dt_s, params):
    """GIVEN (do not change): the PI pitch controller and its actuator over a whole history,
    one sample per filtered rotor speed Omega_f_rad_s[n] (rad/s): the actual pitch starts at
    params["beta0_deg"]; at each sample pitch_step gives the demand, then pitch_actuator
    moves the pitch.  Returns a dict of two lists, one entry per sample: beta_dem_deg,
    beta_deg (the pitch at the sample, before its move)."""
    beta = float(params["beta0_deg"])
    state = None
    out = {"beta_dem_deg": [], "beta_deg": []}
    for W in Omega_f_rad_s:
        o, state = pitch_step(state, float(W), beta, dt_s, params)
        out["beta_dem_deg"].append(o["beta_dem_deg"])
        out["beta_deg"].append(beta)
        beta = pitch_actuator(beta, o["beta_dem_deg"], dt_s, params)
    return out
