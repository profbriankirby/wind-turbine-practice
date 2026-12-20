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

    Inputs (from the interface table):
      beta_deg (list of n floats, deg): pitch angles beta at which to give the gains
      params (dict): the pitch controller's settings
        params["J_kg_m2"] (float, kg m^2): inertia J of rotor and drivetrain on the rotor
            shaft
        params["Omega_ref_rad_s"] (float, rad/s): speed set point Omega_ref (rated speed)
        params["dPdbeta0_W_rad"] (float, W/rad): partial P/partial beta at zero pitch
            (negative), from the performance tables
        params["theta_K_deg"] (float, deg): theta_K, the pitch at which partial P/partial beta
            doubles
        params["wn_rad_s"] (float, rad/s): natural frequency omega_n chosen for the closed
            speed loop
        params["zeta"] (float): damping ratio zeta chosen for the closed speed loop
        params["schedule_range_deg"] (list of 2 floats, deg): [lo, hi]: the pitch used in the
            schedule is held in this range
        params["pitch_min_deg"] (float, deg): lowest pitch (and lowest demand)
        params["pitch_max_deg"] (float, deg): highest pitch
        params["rate_max_deg_s"] (float, deg/s): largest pitch rate of the actuator

      Kp0 = 2 zeta wn J Omega_ref / (-dP/dbeta0),   Ki0 = wn^2 J Omega_ref / (-dP/dbeta0)
      (rad per rad/s and rad per rad: multiply by 180/pi for deg)
      GK(beta) = 1 / (1 + beta_s / theta_K),  beta_s = beta held within schedule_range_deg
      Kp = GK Kp0,  Ki = GK Ki0

    Returns (from the interface table):
      A dict with the keys:
        Kp_deg_s (list of n floats, deg s/rad): proportional gain K_p: deg of pitch per rad/s
            of speed error
        Ki_deg (list of n floats, deg/rad): integral gain K_i: deg of pitch per rad of
            integrated speed error"""
    n = len(beta_deg)
    out = {"Kp_deg_s": [0.0] * n, "Ki_deg": [0.0] * n}
    # replace: compute Kp0, Ki0 and the schedule
    return out


def start_pitch(lambda_, table, pitch_min_deg, pitch_max_deg):
    """The start-up pitch (deg) at each tip-speed ratio in the list lambda_: the
    pitch that gives the rotor the largest aerodynamic TORQUE coefficient CQ.

    Inputs (from the interface table):
      lambda_ (list of n floats): tip-speed ratios lambda at which to give the start pitch
      table (dict): the performance table (windpower/data/tables/<turbine>.json)
        table["lambda"] (list of n_lambda floats): tip-speed ratios of the rows
        table["pitch_deg"] (list of n_beta floats, deg): pitch angles of the columns
        table["CQ"] (n_lambda lists of n_beta floats): torque coefficient C_Q(lambda, beta)
        table["Cp"] (n_lambda lists of n_beta floats): power coefficient C_P(lambda, beta)
      pitch_min_deg (float, deg): lowest allowed pitch
      pitch_max_deg (float, deg): highest allowed pitch

      1. at each table tip-speed ratio: among the table pitches with
         pitch_min_deg <= pitch <= pitch_max_deg, the one of largest CQ;
      2. refine it: through that point and its two neighbors (when both exist) fit the
         parabola CQ = a beta^2 + b beta + c; if a < 0, take its vertex -b/(2a), kept between
         the two neighbors' pitches; otherwise keep the table pitch;
      3. at each requested lambda, interpolate these pitches linearly in lambda
         (numpy.interp: held at the table's ends).

    Returns (from the interface table):
      A dict with the keys:
        pitch_deg (list of n floats, deg): start-up pitch: the pitch of largest C_Q at each
            lambda"""
    out = {"pitch_deg": np.zeros(len(lambda_)).tolist()}
    # replace: steps 1-3
    return out


def pitch_step(state, Omega_f_rad_s, beta_deg, dt_s, params):
    """ONE sample of the PI pitch controller (without the actuator): the filtered
    rotor speed Omega_f_rad_s (rad/s) and the ACTUAL pitch beta_deg (deg) of this sample,
    every dt_s seconds.  state is None on the first sample, else the dict you returned last
    time.

    Inputs (from the interface table):
      state (dict or None): None on the first sample, else the new_state you returned last
          time
      Omega_f_rad_s (float, rad/s): filtered rotor speed Omega_f of this sample
      beta_deg (float, deg): ACTUAL pitch of this sample (the gains are scheduled on it)
      dt_s (float, s): sample interval Delta t
      params (dict): as in pitch_gains, and:
        params["J_kg_m2"] (float, kg m^2): inertia J
        params["Omega_ref_rad_s"] (float, rad/s): speed set point Omega_ref (the gains always
            use it)
        params["dPdbeta0_W_rad"] (float, W/rad): partial P/partial beta at zero pitch
        params["theta_K_deg"] (float, deg): theta_K
        params["wn_rad_s"] (float, rad/s): omega_n
        params["zeta"] (float): zeta
        params["schedule_range_deg"] (list of 2 floats, deg): schedule range
        params["pitch_min_deg"] (float, deg): lowest demand (in control H the supervisor
            raises it)
        params["pitch_max_deg"] (float, deg): highest demand
        params["rate_max_deg_s"] (float, deg/s): actuator rate limit (pitch_actuator)
        params["Omega_set_rad_s"] (optional float, rad/s): when present, the speed set point
            used in the error instead of Omega_ref (control H ramps it after a start)

    In the capstone, control H, the supervisor raises the floor (pitch_min_deg) and ramps the
    set point (Omega_set_rad_s) after a start.
      e = Omega_f - Omega_set;  g = GK(beta)  (the schedule at the ACTUAL pitch)
      I starts at the actual pitch (first sample); then I = clip(I + g Ki0 e dt, pitch_min,
      pitch_max)
      beta_dem = clip(g Kp0 e + I, pitch_min, pitch_max)

    Returns (from the interface table):
      A tuple (outputs, new_state): outputs is a dict with the key below; new_state is any
        dict you need at the next sample (e.g. the integrator).
      Keys of outputs:
        beta_dem_deg (float, deg): pitch demand beta_dem"""
    # replace: the PI with the clamp
    return {"beta_dem_deg": 0.0}, {}


def pitch_actuator(beta_deg, beta_dem_deg, dt_s, params):
    """The pitch after one step of the actuator (deg): move from beta_deg toward the
    demand beta_dem_deg by at most rate_max_deg_s dt_s, then clip to
    [pitch_min_deg, pitch_max_deg].  (In the capstone the turbine's own actuator does this.)

    Inputs (from the interface table):
      beta_deg (float, deg): pitch now
      beta_dem_deg (float, deg): pitch demand
      dt_s (float, s): time step Delta t
      params (dict): as in pitch_gains (uses rate_max_deg_s, pitch_min_deg, pitch_max_deg)

    Returns (from the interface table):
      A float: the pitch (deg) after one step of the actuator."""
    # replace: the rate limit
    return 0.0


def pitch_controller(Omega_f_rad_s, dt_s, params):
    """GIVEN (do not change): the PI pitch controller and its actuator over a whole history,
    one sample per filtered rotor speed Omega_f_rad_s[n] (rad/s): the actual pitch starts at
    params["beta0_deg"]; at each sample pitch_step gives the demand, then pitch_actuator
    moves the pitch.

    Inputs (from the interface table):
      Omega_f_rad_s (list of n floats, rad/s): filtered rotor speed history
      dt_s (float, s): sample interval Delta t
      params (dict): as in pitch_gains, and the starting pitch
        params["J_kg_m2"] (float, kg m^2): inertia J of rotor and drivetrain on the rotor
            shaft
        params["Omega_ref_rad_s"] (float, rad/s): speed set point Omega_ref (rated speed)
        params["dPdbeta0_W_rad"] (float, W/rad): partial P/partial beta at zero pitch
            (negative), from the performance tables
        params["theta_K_deg"] (float, deg): theta_K, the pitch at which partial P/partial beta
            doubles
        params["wn_rad_s"] (float, rad/s): natural frequency omega_n chosen for the closed
            speed loop
        params["zeta"] (float): damping ratio zeta chosen for the closed speed loop
        params["schedule_range_deg"] (list of 2 floats, deg): [lo, hi]: the pitch used in the
            schedule is held in this range
        params["pitch_min_deg"] (float, deg): lowest pitch (and lowest demand)
        params["pitch_max_deg"] (float, deg): highest pitch
        params["rate_max_deg_s"] (float, deg/s): largest pitch rate of the actuator
        params["beta0_deg"] (float, deg): actual pitch at the first sample

    Returns (from the interface table):
      A dict with the keys:
        beta_dem_deg (list of n floats, deg): pitch demand at each sample
        beta_deg (list of n floats, deg): actual pitch at each sample (before its move)"""
    beta = float(params["beta0_deg"])
    state = None
    out = {"beta_dem_deg": [], "beta_deg": []}
    for W in Omega_f_rad_s:
        o, state = pitch_step(state, float(W), beta, dt_s, params)
        out["beta_dem_deg"].append(o["beta_dem_deg"])
        out["beta_deg"].append(beta)
        beta = pitch_actuator(beta, o["beta_dem_deg"], dt_s, params)
    return out
