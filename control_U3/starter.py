"""
yaw.py -- Yaw Control (U3: small SG2M turbine).

Your name:

Write the five functions below for the small SG2M turbine: the exponent of the power lost to
yaw misalignment (fit_cos_exponent), ONE sample of the industrial yaw controller (industrial_step)
and of the PI yaw controller (pi_step), the energy and yaw-activity measures of a run
(yaw_metrics), and a tail vane's yaw moment (tail_vane_moment).  The GIVEN function yaw_run runs
your controllers over a wind-direction history: do not change it.  The rules are in the module's PDF
and in the docstrings.  This file is part of your package windpower: keep it in your windpower
folder.  You may use numpy.

Angles in degrees; the wind direction and the heading in the same convention; errors wrapped to
(-180, 180].
"""

import numpy as np

_GIVEN = (np,)                    # numpy, for your use


def fit_cos_exponent(gamma_deg, ratio, max_deg):
    """The exponent p of ratio = cos^p(gamma).

    Inputs (from the interface table):
      gamma_deg (list of n floats, deg): yaw misalignments of the table
      ratio (list of n floats): power (or thrust) over its aligned value
      max_deg (float, deg): use only 0 < |gamma | le this

    Returns (from the interface table):
      A dict with the keys:
        p (float): the exponent of cos^p gamma"""
    raise NotImplementedError


def industrial_step(state, theta_deg, yaw_deg, dt_s, params):
    """One sample of the industrial yaw controller.

    Inputs (from the interface table):
      state (dict or None): None on the first sample, else the new_state you returned last
          time
      theta_deg (float, deg): measured wind direction theta_w
      yaw_deg (float, deg): nacelle heading psi_y
      dt_s (float, s): sample interval
      params (dict): the industrial controller's settings
        params["tau_f_s"] (float, s): time constant of the error filter
        params["e_start_deg"] (float, deg): start the drive above this filtered error
        params["e_stop_deg"] (float, deg): stop the drive below this filtered error
        params["rate_deg_s"] (float, deg/s): the drive's fixed yaw rate

    Returns (from the interface table):
      A tuple (outputs, new_state).
      Keys of outputs:
        rate_deg_s (float, deg/s): yaw rate command (0 or pm the fixed rate)
        error_f_deg (float, deg): filtered yaw error"""
    raise NotImplementedError


def pi_step(state, theta_deg, yaw_deg, dt_s, params):
    """One sample of the PI yaw controller.

    Inputs (from the interface table):
      state (dict or None): None on the first sample, else the new_state you returned last
          time
      theta_deg (float, deg): measured wind direction theta_w
      yaw_deg (float, deg): nacelle heading psi_y
      dt_s (float, s): sample interval
      params (dict): the PI controller's settings
        params["Kp"] (float, 1/s): proportional gain: yaw rate per degree of filtered error
        params["Ki"] (float, 1/s^2): integral gain
        params["tau_f_s"] (float, s): time constant of the error filter
        params["rate_deg_s"] (float, deg/s): the drive's largest yaw rate

    Returns (from the interface table):
      A tuple (outputs, new_state).
      Keys of outputs:
        rate_deg_s (float, deg/s): yaw rate command
        error_f_deg (float, deg): filtered yaw error"""
    raise NotImplementedError


def yaw_metrics(error_deg, rate_deg_s, dt_s, p):
    """Energy and yaw-activity measures of a run.

    Inputs (from the interface table):
      error_deg (list of n floats, deg): yaw error history
      rate_deg_s (list of n floats, deg/s): yaw rate history
      dt_s (float, s): sample interval
      p (float): power exponent

    Returns (from the interface table):
      A dict with the keys:
        power_ratio_mean (float): mean of cos^p e
        yaw_travel_deg (float, deg): total yaw travel
        n_starts (int): number of drive starts
        time_yawing_s (float, s): time the drive runs
        error_rms_deg (float, deg): rms yaw error"""
    raise NotImplementedError


def tail_vane_moment(psi_deg, theta_deg, U_m_s, A_v_m2, AR, L_v_m, k_w, rho_kg_m3):
    """A tail vane's yaw moment.

    Inputs (from the interface table):
      psi_deg (list of n floats, deg): nacelle heading psi_y
      theta_deg (list of n floats, deg): wind direction theta_w
      U_m_s (list of n floats, m/s): wind speed
      A_v_m2 (float, m^2): vane area
      AR (float): vane aspect ratio
      L_v_m (float, m): vane arm
      k_w (float): wind at the vane over the free wind
      rho_kg_m3 (float, kg/m^3): air density

    Returns (from the interface table):
      A dict with the keys:
        M_vane_Nm (list of n floats, N m): the vane's yaw moment"""
    raise NotImplementedError


def yaw_run(theta_deg, dt_s, controller, params, yaw0_deg):
    """GIVEN (do not change): a yaw controller over a whole wind-direction history; the heading
    moves by rate x dt after each sample.

    Inputs (from the interface table):
      theta_deg (list of n floats, deg): wind direction history theta_w
      dt_s (float, s): sample interval
      controller (string): 'industrial' or 'pi'
      params (dict): that controller's settings
      yaw0_deg (float, deg): heading at the start

    Returns (from the interface table):
      A dict with the keys:
        yaw_deg (list of n floats, deg): heading at each sample
        error_deg (list of n floats, deg): yaw error at each sample
        rate_deg_s (list of n floats, deg/s): yaw rate at each sample"""
    step = industrial_step if controller == "industrial" else pi_step
    yaw, state = float(yaw0_deg), None
    out = {"yaw_deg": [], "error_deg": [], "rate_deg_s": []}
    for th in theta_deg:
        o, state = step(state, th, yaw, dt_s, params)
        out["yaw_deg"].append(yaw)
        out["error_deg"].append(float(-((-(th - yaw) + 180.0) % 360.0 - 180.0)))
        out["rate_deg_s"].append(o["rate_deg_s"])
        yaw += o["rate_deg_s"] * dt_s
    return out
