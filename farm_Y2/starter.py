"""
farm.py -- The Flow Through a Wind Farm (Y2: Penmanshiel).

Your name:

Write the six functions below, which compute the flow through Penmanshiel: the
superposition of wakes (superpose), the wind and power of every turbine for one wind speed and
direction (farm_flow), the turbulence each turbine sees (effective_ti), the farm's annual energy
with and without wakes (annual_energy), the length of cable that connects the turbines
(mst_length), and the comparison of candidate layouts (layout_search).  The rules are in the module's
PDF and in the docstrings; each docstring lists every input and every returned key with
its unit.  This file is part of your package windpower: keep it in your windpower folder.
You may use numpy.  Keep the function names and arguments exactly as given (the hidden
Gradescope cases pass other numbers).

Two functions at the end are GIVEN (the wake model of module X): given_rotor_average and
given_added_ti.  Use them; do not change them.

Directions: theta is the direction the wind COMES FROM, in degrees clockwise from north; x
points east and y north.  The deficit is delta = 1 - U_wake / U_free.
"""

import numpy as np


def superpose(delta_ij, method):
    """Combine the deficits that several upwind wakes cast on each turbine.

    Inputs (from the interface table):
      delta_ij (n times n list of floats): deficit at turbine i (row) from the wake of turbine
          j
      method (string): 'linear' or 'rss'

    Returns (from the interface table):
      A dict with the keys:
        delta (list of n floats): combined deficit at each turbine"""
    raise NotImplementedError


def farm_flow(x_m, y_m, D_m, U_m_s, theta_deg, power_U_m_s, power_kW, ct_U_m_s, CT_tab, model, param,
              superposition):
    """The wind and power of every turbine for one free wind speed and direction.

    Inputs (from the interface table):
      x_m (list of n floats, m): turbine positions, east
      y_m (list of n floats, m): turbine positions, north
      D_m (float, m): rotor diameter
      U_m_s (float, m/s): free wind speed
      theta_deg (float, deg): wind direction theta_w (from which it blows, clockwise from
          north)
      power_U_m_s (list of m floats, m/s): wind speeds of the power table
      power_kW (list of m floats, kW): power table
      ct_U_m_s (list of q floats, m/s): wind speeds of the thrust table
      CT_tab (list of q floats): thrust coefficient table
      model (string): 'jensen' or 'gaussian'
      param (float): k_w for 'jensen', TI for 'gaussian'
      superposition (string): 'linear' or 'rss'

    Returns (from the interface table):
      A dict with the keys:
        U_m_s (list of n floats, m/s): wind speed at each turbine
        P_kW (list of n floats, kW): power of each turbine
        wake_loss (float): 1 - farm power / (n x the power in free wind)"""
    raise NotImplementedError


def effective_ti(x_m, y_m, D_m, theta_deg, CT, TI_amb):
    """The turbulence intensity each turbine sees.

    Inputs (from the interface table):
      x_m (list of n floats, m): turbine positions, east
      y_m (list of n floats, m): turbine positions, north
      D_m (float, m): rotor diameter
      theta_deg (float, deg): wind direction theta_w
      CT (list of n floats): thrust coefficient of each turbine
      TI_amb (float): ambient turbulence intensity

    Returns (from the interface table):
      A dict with the keys:
        TI (list of n floats): effective turbulence intensity at each turbine"""
    raise NotImplementedError


def annual_energy(x_m, y_m, D_m, power_U_m_s, power_kW, ct_U_m_s, CT_tab, rose_f, rose_A, rose_k,
                  dtheta_deg, du_m_s, model, param, superposition):
    """The farm's annual energy with and without wakes.

    Inputs (from the interface table):
      x_m (list of n floats, m): turbine positions, east
      y_m (list of n floats, m): turbine positions, north
      D_m (float, m): rotor diameter
      power_U_m_s (list of m floats, m/s): wind speeds of the power table
      power_kW (list of m floats, kW): power table
      ct_U_m_s (list of q floats, m/s): wind speeds of the thrust table
      CT_tab (list of q floats): thrust coefficient table
      rose_f (list of s floats): frequency of each direction sector (sector 0 centered on
          north)
      rose_A (list of s floats, m/s): Weibull scale of each sector
      rose_k (list of s floats): Weibull shape of each sector
      dtheta_deg (float, deg): direction step
      du_m_s (float, m/s): wind-speed bin width (bins from 0 to 25 m/s)
      model (string): 'jensen' or 'gaussian'
      param (float): k_w or TI
      superposition (string): 'linear' or 'rss'

    Returns (from the interface table):
      A dict with the keys:
        net_MWh (float, MWh): annual energy with wakes
        gross_MWh (float, MWh): annual energy without wakes
        wake_loss (float): 1 - net / gross"""
    raise NotImplementedError


def mst_length(x_m, y_m):
    """Length of the minimum spanning tree of the turbines (the shortest cable network).

    Inputs (from the interface table):
      x_m (list of n floats, m): turbine positions, east
      y_m (list of n floats, m): turbine positions, north

    Returns (from the interface table):
      A dict with the keys:
        length_m (float, m): total length of the minimum spanning tree"""
    raise NotImplementedError


def layout_search(layouts_x_m, layouts_y_m, D_m, power_U_m_s, power_kW, ct_U_m_s, CT_tab, rose_f, rose_A,
                  rose_k, dtheta_deg, du_m_s, model, param, superposition):
    """Annual energy and cable length of candidate layouts, and the best of them.

    Inputs (from the interface table):
      layouts_x_m (list of c lists of floats, m): east positions of each candidate layout
      layouts_y_m (list of c lists of floats, m): north positions of each candidate layout
      D_m (float, m): rotor diameter
      power_U_m_s (list of m floats, m/s): wind speeds of the power table
      power_kW (list of m floats, kW): power table
      ct_U_m_s (list of q floats, m/s): wind speeds of the thrust table
      CT_tab (list of q floats): thrust coefficient table
      rose_f (list of s floats): sector frequencies
      rose_A (list of s floats, m/s): Weibull scales
      rose_k (list of s floats): Weibull shapes
      dtheta_deg (float, deg): direction step
      du_m_s (float, m/s): wind-speed bin width
      model (string): 'jensen' or 'gaussian'
      param (float): k_w or TI
      superposition (string): 'linear' or 'rss'

    Returns (from the interface table):
      A dict with the keys:
        net_MWh (list of c floats, MWh): annual energy with wakes of each layout
        cable_m (list of c floats, m): cable length (minimum spanning tree) of each layout
        best (int): index of the layout of largest net energy"""
    raise NotImplementedError


# ---------------------------------------------------------------------------
# GIVEN: the wake model of module X.  Use these; do not change them.
# ---------------------------------------------------------------------------
def given_rotor_average(model, x_m, y_c_m, D_m, CT, param):
    """GIVEN.  Deficit of an upstream rotor's wake averaged over a downstream rotor of the same
    diameter D_m, x_m downstream and y_c_m to the side of the wake axis (floats or numpy arrays
    of the same shape; returns the same shape).  model 'jensen' (param = k_w) or 'gaussian'
    (param = TI); 0 upstream and where the Gaussian far-wake model has no solution."""
    x = np.asarray(x_m, dtype=float)[..., None]
    yc = np.asarray(y_c_m, dtype=float)[..., None]
    rr = (np.arange(8) + 0.5) / 8 * D_m / 2                      # 8 rings
    tt = 2 * np.pi * np.arange(16) / 16                          # 16 angles
    R, T = (q.ravel() for q in np.meshgrid(rr, tt, indexing="ij"))
    w = R / R.sum()                                              # weights: area of each element
    r = np.hypot(yc + R * np.cos(T), R * np.sin(T))
    if model == "jensen":
        d = (1.0 - np.sqrt(1.0 - CT)) / (1.0 + 2.0 * param * x / D_m) ** 2
        d = np.where((x > 0) & (r <= D_m / 2 + param * x), d, 0.0)
    else:
        beta = 0.5 * (1 + np.sqrt(1 - CT)) / np.sqrt(1 - CT)
        s = (0.3837 * param + 0.003678) * x / D_m + 0.2 * np.sqrt(beta)
        arg = 1.0 - CT / (8.0 * s ** 2)
        with np.errstate(invalid="ignore"):
            d = (1.0 - np.sqrt(arg)) * np.exp(-r ** 2 / (2 * (s * D_m) ** 2))
        d = np.where(arg < 0, np.nan, d)
        d = np.where(x > 0, d, 0.0)
    out = np.sum(w * d, axis=-1)
    return np.where(np.isfinite(out), out, 0.0)


def given_added_ti(x_m, D_m, CT, TI_amb):
    """GIVEN.  Turbulence intensity added by a wake x_m downstream (Crespo and Hernandez 1996):
    0.73 a^0.8325 TI_amb^0.0325 (x/D)^-0.32 with the induction a = (1 - sqrt(1 - CT))/2.  x_m and
    CT may be numpy arrays (broadcast); use it only where x_m > 0."""
    a = 0.5 * (1.0 - np.sqrt(1.0 - np.asarray(CT, dtype=float)))
    x = np.maximum(np.asarray(x_m, dtype=float), 1e-9)
    return 0.73 * a ** 0.8325 * TI_amb ** 0.0325 * (x / D_m) ** -0.32
