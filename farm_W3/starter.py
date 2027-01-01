"""
resource.py -- Wind Resource and Annual Energy (W3: Horns Rev 1).

Your name:

Write the seven functions below, which describe the wind at Horns Rev 1 and what one
turbine makes there: the Weibull distribution (weibull), its fit to measured winds by the method
of moments and by maximum likelihood (weibull_moments, weibull_mle), the sector wind rose
(sector_rose), power-law shear (shear), the annual energy and capacity factor of one turbine
without wakes (aep), and the levelized cost of energy (lcoe).  The rules are in the module's PDF and
in the docstrings; each docstring lists every input and every returned key with its unit.  This
file is a module of your package windpower: keep it in your windpower folder.  You may use numpy
and Python's math module (math.gamma).  Keep the function names and arguments exactly as given
(the hidden Gradescope cases pass other numbers).
"""

import math

import numpy as np


def weibull(U_m_s, A_m_s, k):
    """The Weibull probability density and cumulative probability.

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): wind speeds
      A_m_s (float, m/s): Weibull scale parameter
      k (float): Weibull shape parameter

    Returns (from the interface table):
      A dict with the keys:
        pdf (list of n floats, s/m): probability density f(U) (0 for U le 0)
        cdf (list of n floats): cumulative probability F(U) (0 for U le 0)"""
    raise NotImplementedError


def weibull_moments(U_m_s):
    """Weibull parameters by the method of moments.

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): measured wind speeds (NaN and U le 0 ignored)

    Returns (from the interface table):
      A dict with the keys:
        A_m_s (float, m/s): scale parameter by the method of moments
        k (float): shape parameter by the method of moments"""
    raise NotImplementedError


def weibull_mle(U_m_s):
    """Weibull parameters by maximum likelihood.

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): measured wind speeds (NaN and U le 0 ignored)

    Returns (from the interface table):
      A dict with the keys:
        A_m_s (float, m/s): scale parameter by maximum likelihood
        k (float): shape parameter by maximum likelihood"""
    raise NotImplementedError


def sector_rose(wd_deg, U_m_s, n_sectors):
    """The sector wind rose: frequency and Weibull parameters of each sector.

    Inputs (from the interface table):
      wd_deg (list of n floats, deg): wind direction theta_w (from which it blows, clockwise
          from north) of each record
      U_m_s (list of n floats, m/s): wind speed of each record
      n_sectors (int): number of direction sectors, centered on north

    Returns (from the interface table):
      A dict with the keys:
        f (list of s floats): frequency of each sector (they sum to 1)
        A_m_s (list of s floats, m/s): Weibull scale of each sector (NaN with fewer than 10
            records)
        k (list of s floats): Weibull shape of each sector (NaN with fewer than 10 records)"""
    raise NotImplementedError


def shear(U1_m_s, z1_m, U2_m_s, z2_m, z_m):
    """The power-law shear exponent and the wind at another height.

    Inputs (from the interface table):
      U1_m_s (float, m/s): mean wind speed at the lower height
      z1_m (float, m): lower height
      U2_m_s (float, m/s): mean wind speed at the upper height
      z2_m (float, m): upper height
      z_m (float, m): height to extrapolate to (the hub)

    Returns (from the interface table):
      A dict with the keys:
        alpha (float): power-law shear exponent alpha_s
        U_m_s (float, m/s): mean wind speed at height z"""
    raise NotImplementedError


def aep(power_U_m_s, power_kW, f, A_m_s, k, availability):
    """Annual energy and capacity factor of one turbine without wakes.

    Inputs (from the interface table):
      power_U_m_s (list of m floats, m/s): wind speeds of the power table (increasing)
      power_kW (list of m floats, kW): electrical power at those wind speeds
      f (list of s floats): sector frequencies
      A_m_s (list of s floats, m/s): sector Weibull scales (NaN: sector skipped)
      k (list of s floats): sector Weibull shapes
      availability (float): fraction of the time the turbine can run

    Returns (from the interface table):
      A dict with the keys:
        AEP_kWh (float, kWh): annual energy of one turbine without wakes
        CF (float): capacity factor"""
    raise NotImplementedError


def lcoe(capex_per_kW, fcr, opex_per_kW_yr, aep_MWh_per_MW):
    """The levelized cost of energy.

    Inputs (from the interface table):
      capex_per_kW (float, USD/kW): capital expenditure
      fcr (float): fixed charge rate (a fraction per year)
      opex_per_kW_yr (float, USD/kW/yr): operating expenditure
      aep_MWh_per_MW (float, MWh/MW/yr): net annual energy per MW of rating

    Returns (from the interface table):
      A dict with the keys:
        LCOE_per_MWh (float, USD/MWh): levelized cost of energy"""
    raise NotImplementedError
