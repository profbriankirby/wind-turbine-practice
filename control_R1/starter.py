"""
tower_damping.py -- Active Tower Damping (R1: NREL 5-MW).

Your name:

Write the six functions below for the NREL 5-MW: the tower-mode equations
(tower_rhs), the thrust's sensitivity to pitch along the rated-power line (thrust_slope), the
dampers' gains (damper_gains), one sample of the notch filter on the rotor speed (notch_step),
and one sample of the fore-aft damper (fa_damper_step) and of the side-side damper
(ss_damper_step).  Three GIVEN functions run your step functions over whole histories
(notch_filter, fa_damper, ss_damper): do not change them.  The rules are in your homework and
in the docstrings.  This file is a module of your package windpower: keep it in your windpower
folder.  You may use numpy; windpower.given.table_value reads the performance table.
"""

import numpy as np

_GIVEN = (np,)                    # numpy, for your use


def tower_rhs(x_fa_m, v_fa_m_s, x_ss_m, v_ss_m_s, T_N, Q_gen_Nm, tower):
    """The time derivatives of the two tower modes.

    Inputs (from the interface table):
      x_fa_m (list of n floats, m): tower-top fore-aft displacement x_fa (downwind positive)
      v_fa_m_s (list of n floats, m/s): fore-aft velocity dot x_fa
      x_ss_m (list of n floats, m): tower-top side-side displacement x_ss
      v_ss_m_s (list of n floats, m/s): side-side velocity dot x_ss
      T_N (list of n floats, N): rotor thrust T
      Q_gen_Nm (list of n floats, N m): generator torque on the rotor (le 0 when generating)
      tower (dict): the turbine sheet's tower block: fore_aft f_Hz, m_kg, zeta, phi_hub,
          side_side f_Hz, m_kg, zeta, phi_roll_rad_m

    Returns (from the interface table):
      A dict with the keys:
        dx_fa (list of n floats, m/s): dot x_fa
        dv_fa (list of n floats, m/s^2): fore-aft acceleration ddot x_fa
        dx_ss (list of n floats, m/s): dot x_ss
        dv_ss (list of n floats, m/s^2): side-side acceleration ddot x_ss"""
    raise NotImplementedError


def thrust_slope(U_m_s, pitch_deg, Omega_rad_s, R_m, rho_kg_m3, table):
    """dT/dbeta along the rated-power line.

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): wind speeds above rated
      pitch_deg (list of n floats, deg): the pitch that holds rated power at each wind speed
      Omega_rad_s (float, rad/s): rated rotor speed
      R_m (float, m): rotor radius
      rho_kg_m3 (float, kg/m^3): air density
      table (dict): the performance table (lambda, pitch_deg, CT,...)

    Returns (from the interface table):
      A dict with the keys:
        dT_dbeta_N_rad (list of n floats, N/rad): thrust sensitivity to pitch partial
            T/partial beta"""
    raise NotImplementedError


def damper_gains(tower, dT_dbeta_N_rad, zeta_add_fa, zeta_add_ss):
    """The two dampers' gains for target added damping ratios.

    Inputs (from the interface table):
      tower (dict): the sheet's tower block
      dT_dbeta_N_rad (list of n floats, N/rad): thrust sensitivity along the pitch schedule
      zeta_add_fa (float): target added damping ratio, fore-aft
      zeta_add_ss (float): target added damping ratio, side-side

    Returns (from the interface table):
      A dict with the keys:
        G_fa_deg_per_m_s (list of n floats, deg/(m/s)): fore-aft gain at each point of the
            schedule
        G_ss_Nm_per_m_s (float, N m/(m/s)): side-side gain (signed)"""
    raise NotImplementedError


def notch_step(state, x, dt_s, omega_n_rad_s):
    """One sample of the notch filter.

    Inputs (from the interface table):
      state (dict or None): None on the first sample, else the new_state you returned last
          time
      x (float): input sample (the measured rotor speed)
      dt_s (float, s): sample interval Delta t
      omega_n_rad_s (float, rad/s): notch frequency omega_n

    Returns (from the interface table):
      A tuple (outputs, new_state): outputs is a dict with the key below.
      Keys of outputs:
        y (float): filtered sample"""
    raise NotImplementedError


def fa_damper_step(state, a_fa_m_s2, pitch_deg, dt_s, params):
    """One sample of the fore-aft damper.

    Inputs (from the interface table):
      state (dict or None): None on the first sample, else the new_state you returned last
          time
      a_fa_m_s2 (float, m/s^2): measured tower-top fore-aft acceleration
      pitch_deg (float, deg): measured pitch
      dt_s (float, s): sample interval
      params (dict): the fore-aft damper's settings
        params["pitch_deg"] (list of floats, deg): pitch schedule of the gain
        params["gain_deg_per_m_s"] (list of floats, deg/(m/s)): gain at each schedule pitch
        params["on_deg"] (float, deg): the damper acts only above this pitch (above rated)
        params["corner_rad_s"] (float, rad/s): corner omega_c of the leaky integrator

    Returns (from the interface table):
      A tuple (outputs, new_state).
      Keys of outputs:
        v_est_m_s (float, m/s): estimated fore-aft velocity
        dbeta_deg (float, deg): pitch increment added to the speed controller's demand"""
    raise NotImplementedError


def ss_damper_step(state, a_ss_m_s2, generating, dt_s, params):
    """One sample of the side-side damper.

    Inputs (from the interface table):
      state (dict or None): None on the first sample, else the new_state you returned last
          time
      a_ss_m_s2 (float, m/s^2): measured tower-top side-side acceleration
      generating (bool): True when the generator is producing (the damper acts)
      dt_s (float, s): sample interval
      params (dict): the side-side damper's settings
        params["gain_Nm_per_m_s"] (float, N m/(m/s)): gain (signed)
        params["limit_Nm"] (float, N m): largest torque increment
        params["corner_rad_s"] (float, rad/s): corner of the leaky integrator

    Returns (from the interface table):
      A tuple (outputs, new_state).
      Keys of outputs:
        v_est_m_s (float, m/s): estimated side-side velocity
        dQ_Nm (float, N m): generator torque increment on the rotor"""
    raise NotImplementedError


def notch_filter(x, dt_s, omega_n_rad_s):
    """GIVEN (do not change): the notch over a whole history, one call of notch_step per sample.

    Inputs (from the interface table):
      x (list of n floats): input history
      dt_s (float, s): sample interval
      omega_n_rad_s (float, rad/s): notch frequency

    Returns (from the interface table):
      A dict with the keys:
        y (list of n floats): filtered history"""
    out, state = {"y": []}, None
    for xk in x:
        o, state = notch_step(state, xk, dt_s, omega_n_rad_s)
        out["y"].append(o["y"])
    return out


def fa_damper(a_fa_m_s2, pitch_deg, dt_s, params):
    """GIVEN (do not change): the fore-aft damper over a whole history.

    Inputs (from the interface table):
      a_fa_m_s2 (list of n floats, m/s^2): acceleration history
      pitch_deg (list of n floats, deg): pitch history
      dt_s (float, s): sample interval
      params (dict): the fore-aft damper's settings
        params["pitch_deg"] (list of floats, deg): pitch schedule of the gain
        params["gain_deg_per_m_s"] (list of floats, deg/(m/s)): gain at each schedule pitch
        params["on_deg"] (float, deg): the damper acts only above this pitch (above rated)
        params["corner_rad_s"] (float, rad/s): corner omega_c of the leaky integrator

    Returns (from the interface table):
      A dict with the keys:
        v_est_m_s (list of n floats, m/s): estimated velocity
        dbeta_deg (list of n floats, deg): pitch increments"""
    out, state = {"v_est_m_s": [], "dbeta_deg": []}, None
    for a, b in zip(a_fa_m_s2, pitch_deg):
        o, state = fa_damper_step(state, a, b, dt_s, params)
        out["v_est_m_s"].append(o["v_est_m_s"])
        out["dbeta_deg"].append(o["dbeta_deg"])
    return out


def ss_damper(a_ss_m_s2, generating, dt_s, params):
    """GIVEN (do not change): the side-side damper over a whole history.

    Inputs (from the interface table):
      a_ss_m_s2 (list of n floats, m/s^2): acceleration history
      generating (list of n bools): generating flags
      dt_s (float, s): sample interval
      params (dict): the side-side damper's settings
        params["gain_Nm_per_m_s"] (float, N m/(m/s)): gain (signed)
        params["limit_Nm"] (float, N m): largest torque increment
        params["corner_rad_s"] (float, rad/s): corner of the leaky integrator

    Returns (from the interface table):
      A dict with the keys:
        v_est_m_s (list of n floats, m/s): estimated velocity
        dQ_Nm (list of n floats, N m): torque increments"""
    out, state = {"v_est_m_s": [], "dQ_Nm": []}, None
    for a, g in zip(a_ss_m_s2, generating):
        o, state = ss_damper_step(state, a, g, dt_s, params)
        out["v_est_m_s"].append(o["v_est_m_s"])
        out["dQ_Nm"].append(o["dQ_Nm"])
    return out
