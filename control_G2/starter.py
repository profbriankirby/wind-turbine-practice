"""
supervisor.py -- Wind Turbine Supervisory Controller (G2: the IEA 15-MW).

Your name:

Write the two functions below: the feather pitch of the IEA 15-MW from its
torque-coefficient table (feather_pitch), and one sample of its supervisor, the logic that
parks, starts, runs and stops the turbine (supervisor_step).  supervisor, given, runs
supervisor_step over whole histories; the grader calls it, and the capstone (control H)
calls supervisor_step.  The rules are in your homework
and in the docstrings.  This file is a module of your package windpower: keep it in your
windpower folder.  You may use numpy.  Keep the function names and arguments exactly as
given: the grader calls them, and passes the parameters as a dict (the hidden Gradescope
cases pass other numbers, so do not hard-code any).
"""

import numpy as np

_GIVEN = (np,)                    # numpy, for your use


def feather_pitch(table, above_deg):
    """The feather pitch (deg): the pitch of zero aerodynamic torque at standstill.

    Inputs (from the interface table):
      table (dict): the performance table (windpower/data/tables/<turbine>.json)
        table["lambda"] (list of n_lambda floats): tip-speed ratios of the rows (the first,
            smallest, is the rotor nearly at rest)
        table["pitch_deg"] (list of n_beta floats, deg): pitch angles of the columns
        table["CQ"] (n_lambda lists of n_beta floats): torque coefficient C_Q(lambda, beta)
      above_deg (float, deg): search the first row only at pitches at or above this

    Along the table's FIRST row (its smallest
    tip-speed ratio, the rotor nearly at rest), find the first pitch >= above_deg where CQ
    changes from positive to zero or negative, and interpolate linearly between the two
    table pitches for CQ = 0.

    Returns (from the interface table):
      A dict with the keys:
        feather_deg (float, deg): feather pitch: where C_Q at standstill falls to zero"""
    return {"feather_deg": 0.0}            # replace


def supervisor_step(state, t_s, U_meas_m_s, Omega_rad_s, beta_deg, dt_s, params):
    """ONE sample of the supervisor: its decisions at time t_s (s), from the
    measured wind U_meas_m_s (m/s), rotor speed Omega_rad_s (rad/s) and pitch beta_deg (deg)
    of this sample, every dt_s seconds.  state is None on the first sample, else the dict
    you returned last time (the mode, the filtered wind, what the start ramp and a stop
    need to remember).

    Inputs (from the interface table):
      state (dict or None): None on the first sample, else the new_state you returned last
          time
      t_s (float, s): time of this sample
      U_meas_m_s (float, m/s): measured wind speed
      Omega_rad_s (float, rad/s): rotor speed
      beta_deg (float, deg): actual pitch
      dt_s (float, s): sample interval Delta t
      params (dict): the supervisor's settings
        params["U_cut_in_m_s"] (float, m/s): cut-in wind speed
        params["U_cut_out_m_s"] (float, m/s): cut-out wind speed
        params["U_restart_m_s"] (float, m/s): highest filtered wind at which a parked turbine
            restarts (below cut-out: the hysteresis)
        params["wind_filter_s"] (float, s): time constant of the wind filter
        params["feather_deg"] (float, deg): feather pitch (parked)
        params["start_tol_deg"] (float, deg): how close the pitch must be to its target to
            count as reached
        params["start_pitch_deg"] (float, deg): pitch held while starting
        params["start_schedule"] (dict): the start-up pitch against tip-speed ratio (control
            F's start_pitch)
          params["start_schedule"]["lambda"] (list of m floats): tip-speed ratios
          params["start_schedule"]["pitch_deg"] (list of m floats, deg): start-up pitch at
              each
        params["start_ramp_s"] (float, s): time over which the speed reference ramps up to
            rated after a start
        params["overspeed_trip"] (float): trip speed as a multiple of Omega_ref
        params["Omega_ref_rad_s"] (float, rad/s): rated (reference) rotor speed Omega_ref
        params["Omega_cut_in_rad_s"] (float, rad/s): generator cut-in speed; below it the
            pitch floor follows the start schedule
        params["R_m"] (float, m): rotor radius R
        params["pitch_min_deg"] (float, deg): lowest pitch in operation
        params["rate_max_deg_s"] (float, deg/s): normal pitch rate
        params["shutdown_rate_deg_s"] (float, deg/s): pitch rate of a cut-out stop
        params["emergency_rate_deg_s"] (float, deg/s): pitch rate of an overspeed stop
        params["brake_speed_fraction"] (float): the brake closes below this fraction of
            Omega_ref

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

    The capstone (control H) calls this function once per time step of the turbine
    simulation.

    Returns (from the interface table):
      A tuple (commands, new_state): commands is a dict with the keys below (numbers);
        new_state is any dict you need at the next sample.
      Keys of outputs:
        mode (int): 0 parked, 1 starting, 2 running, 3 stopping
        U_f_m_s (float, m/s): filtered wind speed U_f
        brake_on (int): 1 brake applied, else 0
        generator_on (int): 1 generator connected, else 0
        override_on (int): 1 when the supervisor sets the pitch (pitch target), 0 when the
            pitch controller does
        pitch_target_deg (float, deg): pitch target while overriding; the pitch floor while
            running
        pitch_rate_deg_s (float, deg/s): pitch rate to use
        speed_ref_rad_s (float, rad/s): speed reference for the pitch controller (ramped after
            a start)"""
    out = {"mode": 0, "U_f_m_s": 0.0, "brake_on": 0, "generator_on": 0, "override_on": 0,
           "pitch_target_deg": 0.0, "pitch_rate_deg_s": 0.0, "speed_ref_rad_s": 0.0}
    # replace: the mode as state, the transitions, the commands
    return out, {}


def supervisor(U_meas_m_s, Omega_rad_s, beta_deg, dt_s, params):
    """GIVEN (do not change): the supervisor over whole histories, one call of
    supervisor_step per sample (t = k dt_s).

    Inputs (from the interface table):
      U_meas_m_s (list of n floats, m/s): measured wind history
      Omega_rad_s (list of n floats, rad/s): rotor speed history
      beta_deg (list of n floats, deg): pitch history
      dt_s (float, s): sample interval Delta t (sample k at t = k Delta t)
      params (dict): the supervisor's settings
        params["U_cut_in_m_s"] (float, m/s): cut-in wind speed
        params["U_cut_out_m_s"] (float, m/s): cut-out wind speed
        params["U_restart_m_s"] (float, m/s): highest filtered wind at which a parked turbine
            restarts (below cut-out: the hysteresis)
        params["wind_filter_s"] (float, s): time constant of the wind filter
        params["feather_deg"] (float, deg): feather pitch (parked)
        params["start_tol_deg"] (float, deg): how close the pitch must be to its target to
            count as reached
        params["start_pitch_deg"] (float, deg): pitch held while starting
        params["start_schedule"] (dict): the start-up pitch against tip-speed ratio (control
            F's start_pitch)
          params["start_schedule"]["lambda"] (list of m floats): tip-speed ratios
          params["start_schedule"]["pitch_deg"] (list of m floats, deg): start-up pitch at
              each
        params["start_ramp_s"] (float, s): time over which the speed reference ramps up to
            rated after a start
        params["overspeed_trip"] (float): trip speed as a multiple of Omega_ref
        params["Omega_ref_rad_s"] (float, rad/s): rated (reference) rotor speed Omega_ref
        params["Omega_cut_in_rad_s"] (float, rad/s): generator cut-in speed; below it the
            pitch floor follows the start schedule
        params["R_m"] (float, m): rotor radius R
        params["pitch_min_deg"] (float, deg): lowest pitch in operation
        params["rate_max_deg_s"] (float, deg/s): normal pitch rate
        params["shutdown_rate_deg_s"] (float, deg/s): pitch rate of a cut-out stop
        params["emergency_rate_deg_s"] (float, deg/s): pitch rate of an overspeed stop
        params["brake_speed_fraction"] (float): the brake closes below this fraction of
            Omega_ref

    Returns (from the interface table):
      A dict with the keys:
        mode (list of n ints): mode at each sample
        U_f_m_s (list of n floats, m/s): filtered wind
        brake_on (list of n ints): brake command
        generator_on (list of n ints): generator command
        override_on (list of n ints): override command
        pitch_target_deg (list of n floats, deg): pitch target or floor
        pitch_rate_deg_s (list of n floats, deg/s): pitch rate
        speed_ref_rad_s (list of n floats, rad/s): speed reference"""
    keys = ("mode", "U_f_m_s", "brake_on", "generator_on", "override_on", "pitch_target_deg",
            "pitch_rate_deg_s", "speed_ref_rad_s")
    out = {k: [] for k in keys}
    state = None
    for k, (U, W, b) in enumerate(zip(U_meas_m_s, Omega_rad_s, beta_deg)):
        o, state = supervisor_step(state, k * dt_s, float(U), float(W), float(b), dt_s, params)
        for key in keys:
            out[key].append(o[key])
    return out
