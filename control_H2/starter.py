"""
controller.py -- Complete Wind Turbine Controller: Torque, Pitch, and Supervision (H2: the IEA 15-MW).

Your name:

Write the two functions below: the parameters of your controller (controller_params)
and ONE time step of the IEA 15-MW's whole controller (controller_step), built from your
own modules: torque_law.torque_step (control E), pitch_control.pitch_step and start_pitch
(control F), supervisor.supervisor_step and feather_pitch (control G).  The grader runs your
controller_step in the course's turbine, every 0.05 s, through each case's wind, and checks
it against the reference controller in the same wind.  This file is a module of your package
windpower: keep it in your windpower folder, next to your other modules.  You may use numpy,
and you may tune the parameters (gains, filters, margins) to do better than the reference --
the turbine's own limits (pitch rate, torque, trip speed) are enforced by the plant.
"""

import numpy as np

from windpower import pitch_control as pc
from windpower import supervisor as sv
from windpower import torque_law as tq

_GIVEN = (np, pc, sv, tq)          # your modules, for your use


def controller_params(sheet, table):
    """Your controller's parameters (plain data: dicts, lists, numbers), computed
    once before the run from the turbine data sheet `sheet` (windpower/data/turbines) and its
    coefficient table `table` (windpower/data/tables).

    Inputs (from the interface table):
      sheet (dict): the turbine data sheet (windpower/data/turbines/<turbine>.json): rotor,
          drivetrain, operation, torque_law, pitch_control, supervisor and reference blocks
      table (dict): the turbine's performance table (windpower/data/tables/<turbine>.json):
          lambda, pitch_deg, Cp, CQ, CT

    Suggested layout: {"torque": the torque law's params (sheet["torque_law"]),
    "pitch": the pitch controller's params (J, Omega_ref, dP/dbeta_0, theta_K, w_n, zeta,
    schedule range, pitch limits, rate: from the sheet's drivetrain, operation, reference and
    pitch_control blocks), "supervisor": the supervisor's params (sheet["supervisor"] and
    sheet["operation"], with the start schedule from your start_pitch on the table's
    tip-speed ratios and the feather pitch from your feather_pitch)}.

    Returns (from the interface table):
      A dict of plain data (dicts, lists, numbers): your controller's parameters, computed
        once before the run and passed to every controller_step; suggested keys torque, pitch
        and supervisor, each the params of your control E, F and G step functions."""
    # replace
    return {}


def controller_step(state, meas, params):
    """ONE time step of the controller.

    Inputs (from the interface table):
      state (dict or None): None at the first step, else the new_state you returned last time
          (keep the states of your torque, pitch and supervisor steps in it)
      meas (dict): the measurements of this step (exact)
        meas["t_s"] (float, s): time t
        meas["dt_s"] (float, s): time step Delta t
        meas["Omega_rad_s"] (float, rad/s): rotor speed Omega
        meas["pitch_deg"] (float, deg): actual pitch beta
        meas["U_m_s"] (float, m/s): wind speed at the nacelle (the hub point, not the rotor
            average)
      params (dict): what your controller_params returned

    The rules of the reference controller (your homework explains why each is needed):
      1. supervisor_step decides the mode and its commands.
      2. torque_step filters the speed and applies the law; give the law the actual pitch
         only once the rotor has reached rated speed since the generator connected (else
         0: a latch); connect the generator only when the supervisor allows it AND the
         filtered speed is above the law's cut-in speed (Q_gen = 0 otherwise); restart the
         torque controller (state None) when the generator connects.
      3. pitch: when the supervisor overrides, move the demand toward its target by at most
         its pitch rate x dt (and restart the pitch controller); else pitch_step with
         Omega_set_rad_s = the supervisor's speed reference and pitch_min_deg = its pitch
         floor.

    Returns (from the interface table):
      A tuple (commands, new_state): commands is a dict with the keys below.
      Keys of outputs:
        Q_gen_Nm (float, N m): generator torque command on the rotor (le 0: it brakes the
            rotor)
        pitch_dem_deg (float, deg): pitch demand beta_dem (the plant's actuator moves the
            pitch toward it at its rate limit)
        brake_on (bool): True to apply the mechanical brake
        mode (optional int): supervisor mode, for the figures only"""
    # replace
    return {"Q_gen_Nm": 0.0, "pitch_dem_deg": 90.0, "brake_on": True}, state
