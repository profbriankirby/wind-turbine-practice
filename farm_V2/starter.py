"""
scada.py -- SCADA Data and Power Curves (V2: Penmanshiel).

Your name:

Write the ten functions below, which turn a wind farm's 10-minute SCADA records into a
power curve: which records are normal operation (operating); angles and their mean (wrap,
circ_mean); each turbine's yaw-sensor offset from the farm (relative_offsets); which turbines
see undisturbed wind (free_stream); air density and density-normalized wind (air_density,
normalized_wind); the power curve by the method of bins (bin_curve); the power coefficient
(power_coefficient); and a thrust curve estimated from it (thrust_from_power).  The rules are in
the module's PDF and in the docstrings; each docstring lists every input and every returned key
with its unit.  This file is part of your package windpower: keep it in your windpower
folder.  You may use numpy.  Keep the function names and arguments exactly as given (the hidden
Gradescope cases pass other records).

SCADA arrays are T x N: one row per 10-minute record, one column per turbine of Penmanshiel;
missing values are NaN (numpy.nan), and any comparison with NaN is false.
"""

import numpy as np


def operating(P_kW, avail, nac_deg, p_min_kW, avail_min):
    """Flags of normal operation.

    Inputs (from the interface table):
      P_kW (T lists of N floats, kW): power of each turbine (columns) in each 10-minute record
          (rows); NaN where not logged
      avail (T lists of N floats): time-based availability of each record (1 = available the
          whole 10 minutes)
      nac_deg (T lists of N floats, deg): nacelle position (yaw) of each record; NaN where not
          logged
      p_min_kW (float, kW): smallest power counted as producing
      avail_min (float): smallest availability counted as available

    Returns (from the interface table):
      A dict with the keys:
        op (T lists of N ints): 1 for a record of normal operation, else 0"""
    raise NotImplementedError


def wrap(a_deg):
    """Angle differences wrapped into (-180, 180].

    Inputs (from the interface table):
      a_deg (list of n floats, deg): angle differences

    Returns (from the interface table):
      A dict with the keys:
        a_deg (list of n floats, deg): the same angles wrapped into (-180, 180]"""
    raise NotImplementedError


def circ_mean(deg):
    """Circular mean of each row of angles.

    Inputs (from the interface table):
      deg (T lists of N floats, deg): angles; NaN entries are skipped

    Returns (from the interface table):
      A dict with the keys:
        mean_deg (list of T floats, deg): circular mean of each row in [0, 360); NaN for a row
            without angles"""
    raise NotImplementedError


def relative_offsets(nac_deg, op, period, n_iter, min_rec, max_resid):
    """Each turbine's yaw-sensor offset from the farm, period by period.

    Inputs (from the interface table):
      nac_deg (T lists of N floats, deg): nacelle positions
      op (T lists of N ints): operating flags (from operating)
      period (list of T ints): period (e.g. week) of each record
      n_iter (int): passes of the calibration
      min_rec (int): records a turbine needs in a period for its own offset
      max_resid (float, deg): largest difference from the consensus of a trusted record

    Returns (from the interface table):
      A dict with the keys:
        offsets_deg (P lists of N floats, deg): offset of each turbine's yaw sensor in each
            period (median over the turbines 0)
        consensus_deg (list of T floats, deg): farm wind direction of each record (corrected
            positions of the trusted records)"""
    raise NotImplementedError


def free_stream(wd_deg, x_m, y_m, D_m, max_LD):
    """Flags of turbines outside every neighbor's disturbed sector.

    Inputs (from the interface table):
      wd_deg (list of T floats, deg): wind direction theta_w (from which it blows, clockwise
          from north) of each record
      x_m (list of N floats, m): east coordinates of the turbines
      y_m (list of N floats, m): north coordinates of the turbines
      D_m (float, m): rotor diameter
      max_LD (float): neighbors farther than this many diameters are ignored

    Returns (from the interface table):
      A dict with the keys:
        free (T lists of N ints): 1 where the turbine sees undisturbed wind, else 0"""
    raise NotImplementedError


def air_density(Tamb_C, z_m):
    """Air density from the ambient temperature and height.

    Inputs (from the interface table):
      Tamb_C (T lists of N floats, C): ambient temperature at each turbine; NaN where not
          logged (taken as 10 C)
      z_m (list of N floats, m): hub height above sea level of each turbine

    Returns (from the interface table):
      A dict with the keys:
        rho (T lists of N floats, kg/m^3): air density"""
    raise NotImplementedError


def normalized_wind(U_m_s, rho):
    """Wind speed normalized to the standard air density.

    Inputs (from the interface table):
      U_m_s (T lists of N floats, m/s): wind speed
      rho (T lists of N floats, kg/m^3): air density

    Returns (from the interface table):
      A dict with the keys:
        Un_m_s (T lists of N floats, m/s): wind speed normalized to 1.225 kg/m^3"""
    raise NotImplementedError


def bin_curve(U_m_s, P_kW, edges, min_pts):
    """The power curve by the method of bins.

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): wind speed of each record used
      P_kW (list of n floats, kW): power of each record used
      edges (list of b+1 floats, m/s): bin edges
      min_pts (int): fewest records a bin needs

    Returns (from the interface table):
      A dict with the keys:
        U_bin_m_s (list of b floats, m/s): mean wind speed of each bin (NaN for an empty bin)
        P_bin_kW (list of b floats, kW): mean power of each bin (NaN for an empty bin)
        n (list of b ints): records used in each bin"""
    raise NotImplementedError


def power_coefficient(U_m_s, P_kW, D_m):
    """The electrical power coefficient.

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): wind speeds
      P_kW (list of n floats, kW): electrical powers
      D_m (float, m): rotor diameter

    Returns (from the interface table):
      A dict with the keys:
        Cp (list of n floats): electrical power coefficient at 1.225 kg/m^3 (NaN below 3 m/s)"""
    raise NotImplementedError


def thrust_from_power(U_m_s, Cp, ct_region2):
    """A thrust curve estimated from the power coefficient by momentum theory.

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): wind speeds (increasing)
      Cp (list of n floats): power coefficients
      ct_region2 (float): thrust coefficient up to the wind speed of the best C_P

    Returns (from the interface table):
      A dict with the keys:
        CT (list of n floats): estimated thrust coefficient"""
    raise NotImplementedError
