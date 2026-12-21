"""
wake.py -- The Wake of a Wind Turbine (X2: Penmanshiel).

Your name:

Write the five functions below, which describe the wake behind one turbine of
Penmanshiel: Jensen's top-hat velocity deficit (jensen), Bastankhah's Gaussian deficit
(gaussian), the deficit averaged over a downstream rotor (rotor_average), the turbulence a wake
adds (added_ti), and the power ratio of a downstream to an upstream turbine against the wind
direction (pair_ratio).  The rules are in your homework and in the docstrings; each docstring lists
every input and every returned key with its unit.  This file is a module of your package
windpower: keep it in your windpower folder.  You may use numpy.  Keep the function names and
arguments exactly as given (the hidden Gradescope cases pass other numbers).

The deficit is delta = 1 - U_wake / U_free: 0 means no wake.
"""

import numpy as np


def jensen(x_m, r_m, D_m, CT, k_w):
    """Jensen's top-hat velocity deficit.

    Inputs (from the interface table):
      x_m (list of n floats, m): distance downstream of the rotor
      r_m (list of n floats, m): distance from the wake axis
      D_m (float, m): rotor diameter
      CT (float): thrust coefficient of the upstream rotor
      k_w (float): wake growth rate

    Returns (from the interface table):
      A dict with the keys:
        delta (list of n floats): velocity deficit 1 - U_w/U at each point"""
    raise NotImplementedError


def gaussian(x_m, r_m, D_m, CT, TI):
    """Bastankhah's Gaussian velocity deficit.

    Inputs (from the interface table):
      x_m (list of n floats, m): distance downstream of the rotor
      r_m (list of n floats, m): distance from the wake axis
      D_m (float, m): rotor diameter
      CT (float): thrust coefficient of the upstream rotor
      TI (float): ambient turbulence intensity

    Returns (from the interface table):
      A dict with the keys:
        delta (list of n floats): velocity deficit (NaN too close behind the rotor)"""
    raise NotImplementedError


def rotor_average(model, x_m, y_c_m, D_m, CT, D_down_m, param, n_r, n_t):
    """The deficit averaged over a downstream rotor.

    Inputs (from the interface table):
      model (string): 'jensen' or 'gaussian'
      x_m (float, m): distance downstream
      y_c_m (float, m): lateral offset of the downstream rotor's center from the wake axis
      D_m (float, m): upstream rotor diameter
      CT (float): upstream thrust coefficient
      D_down_m (float, m): downstream rotor diameter
      param (float): k_w for 'jensen', TI for 'gaussian'
      n_r (int): rings of the averaging rule
      n_t (int): angles of the averaging rule

    Returns (from the interface table):
      A dict with the keys:
        delta_avg (float): the deficit averaged over the downstream rotor"""
    raise NotImplementedError


def added_ti(x_m, D_m, CT, TI_amb):
    """The turbulence a wake adds (Crespo-Hernandez).

    Inputs (from the interface table):
      x_m (list of n floats, m): distances downstream
      D_m (float, m): rotor diameter
      CT (float): thrust coefficient
      TI_amb (float): ambient turbulence intensity

    Returns (from the interface table):
      A dict with the keys:
        TI_add (list of n floats): turbulence intensity added by the wake
        TI (list of n floats): total turbulence intensity in the wake"""
    raise NotImplementedError


def pair_ratio(theta_deg, L_m, D_m, U_m_s, power_U_m_s, power_kW, ct_U_m_s, CT_tab, model, param):
    """Power of a downstream turbine over its upstream neighbor's, against the wind angle.

    Inputs (from the interface table):
      theta_deg (list of n floats, deg): wind angle from the line joining the pair
      L_m (float, m): distance between the two turbines
      D_m (float, m): rotor diameter (both turbines)
      U_m_s (float, m/s): free wind speed
      power_U_m_s (list of m floats, m/s): wind speeds of the power table
      power_kW (list of m floats, kW): power table
      ct_U_m_s (list of q floats, m/s): wind speeds of the thrust table
      CT_tab (list of q floats): thrust coefficient table
      model (string): 'jensen' or 'gaussian'
      param (float): k_w or TI

    Returns (from the interface table):
      A dict with the keys:
        ratio (list of n floats): power of the downstream turbine over the upstream one's"""
    raise NotImplementedError
