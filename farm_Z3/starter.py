"""
steering.py -- Wake Steering and Induction Control (Z3: Horns Rev 1).

Your name:

Write the seven functions below, which steer the wakes of Horns Rev 1: the wake of a
yawed turbine by the top-hat model (jimenez_deflection) and by the Gaussian model
(bp2016_wake), what a yawed or derated turbine gives up (yawed_factors, derate_ratios), the flow
through the farm with yaw and pitch offsets (steered_flow), the search for the best offsets
(serial_refine), and the blade flap loads a yaw offset adds (flap_load_analysis).  The rules are
in the module's PDF and in the docstrings; each docstring lists every input and every returned key
with its unit.  This file is part of your package windpower: keep it in your windpower
folder.  You may use numpy.  Keep the function names and arguments exactly as given (the hidden
Gradescope cases pass other numbers).

Two functions at the end are GIVEN: given_disk_points (the points and weights that average a
deficit over a downstream rotor, as in module Y) and given_jensen (the top-hat deficit of family
X).  Use them; do not change them.

Directions: theta is the direction the wind COMES FROM, in degrees clockwise from north; x points
east and y north.  Looking downwind, s is the distance to the RIGHT of a turbine's axis, and a
positive yaw offset gamma pushes the wake to the right.  The deficit is 1 - U_wake / U_free.
"""

import numpy as np


def jimenez_deflection(x_m, D_m, CT, gamma_deg, k_d):
    """Lateral position of the center of a yawed turbine's top-hat wake (Jimenez et al.
    2010).

    Inputs (from the interface table):
      x_m (list of n floats, m): distances downstream of the yawed turbine
      D_m (float, m): rotor diameter
      CT (float): thrust coefficient of the YAWED rotor, C_T cos^q gamma
      gamma_deg (float, deg): yaw offset (positive deflects the wake to the right, looking
          downwind)
      k_d (float): wake-expansion constant (0.05)

    Returns (from the interface table):
      A dict with the keys:
        delta_m (list of n floats, m): lateral position of the wake center (0 for x le 0)"""
    raise NotImplementedError


def bp2016_wake(x_m, s_m, z_m, D_m, CT, gamma_deg, TI):
    """Deficit and wake-center position of a yawed turbine's Gaussian wake
    (Bastankhah and Porte-Agel 2016).

    Inputs (from the interface table):
      x_m (list of n floats, m): distances downstream
      s_m (list of n floats, m): distances to the right of the turbine's axis
      z_m (list of n floats, m): heights above hub height
      D_m (float, m): rotor diameter
      CT (float): thrust coefficient of the rotor ALIGNED with the wind
      gamma_deg (float, deg): yaw offset
      TI (float): ambient turbulence intensity

    Returns (from the interface table):
      A dict with the keys:
        deficit (list of n floats): velocity deficit 1 - U_wake/U at each point
        delta_m (list of n floats, m): lateral position of the wake center at each x
        x0_m (float, m): length of the near wake"""
    raise NotImplementedError


def yawed_factors(gamma_deg, p, q):
    """Power and thrust-coefficient factors of yaw offsets.

    Inputs (from the interface table):
      gamma_deg (list of n floats, deg): yaw offsets
      p (float): power exponent
      q (float): thrust exponent

    Returns (from the interface table):
      A dict with the keys:
        f_P (list of n floats): power factor cos^p gamma
        f_T (list of n floats): thrust-coefficient factor cos^q gamma"""
    raise NotImplementedError


def derate_ratios(lambda_tab, pitch_tab_deg, Cp_tab, CT_tab, dbeta_deg):
    """Power and thrust ratios of pitch offsets toward feather at the table's best point.

    Inputs (from the interface table):
      lambda_tab (list of a floats): tip-speed ratios of the table
      pitch_tab_deg (list of b floats, deg): pitch angles of the table
      Cp_tab (a times b list of floats): power coefficient, row i at lambda_i
      CT_tab (a times b list of floats): thrust coefficient
      dbeta_deg (list of n floats, deg): pitch offsets toward feather

    Returns (from the interface table):
      A dict with the keys:
        r_P (list of n floats): power ratio of each offset
        r_T (list of n floats): thrust ratio of each offset
        lambda_star (float): tip-speed ratio of the table's largest C_P
        beta0_deg (float, deg): pitch of the table's largest C_P"""
    raise NotImplementedError


def steered_flow(x_m, y_m, D_m, U_m_s, theta_deg, power_U_m_s, power_kW, ct_U_m_s, CT_tab, gamma_deg, r_P, r_T,
                 model, param, superposition, p, q):
    """The wind and power of every turbine of a farm with yaw and pitch offsets.

    Inputs (from the interface table):
      x_m (list of n floats, m): turbine positions, east
      y_m (list of n floats, m): turbine positions, north
      D_m (float, m): rotor diameter
      U_m_s (float, m/s): free wind speed
      theta_deg (float, deg): wind direction theta_w (from which it blows, clockwise from
          north)
      power_U_m_s (list of m floats, m/s): wind speeds of the power table
      power_kW (list of m floats, kW): power table
      ct_U_m_s (list of m floats, m/s): wind speeds of the thrust table
      CT_tab (list of m floats): thrust coefficient table
      gamma_deg (list of n floats, deg): yaw offset of each turbine
      r_P (list of n floats): power ratio of each turbine (1 = not derated)
      r_T (list of n floats): thrust ratio of each turbine
      model (string): 'gaussian' (BP 2016) or 'jensen' (Jimenez)
      param (float): TI for 'gaussian', k_w for 'jensen'
      superposition (string): 'linear' or 'rss'
      p (float): power exponent
      q (float): thrust exponent

    Returns (from the interface table):
      A dict with the keys:
        U_m_s (list of n floats, m/s): wind speed at each turbine
        P_kW (list of n floats, kW): power of each turbine
        P_farm_kW (float, kW): power of the farm"""
    raise NotImplementedError


def serial_refine(x_m, y_m, D_m, U_m_s, theta_deg, power_U_m_s, power_kW, ct_U_m_s, CT_tab, kind, coarse, fine,
                  n_passes, lambda_tab, pitch_tab_deg, Cp_tab, CT_table, model, param, superposition, p, q):
    """Yaw or pitch offsets that raise the farm's power, found turbine by turbine.

    Inputs (from the interface table):
      x_m (list of n floats, m): turbine positions, east
      y_m (list of n floats, m): turbine positions, north
      D_m (float, m): rotor diameter
      U_m_s (float, m/s): free wind speed
      theta_deg (float, deg): wind direction theta_w
      power_U_m_s (list of m floats, m/s): wind speeds of the power table
      power_kW (list of m floats, kW): power table
      ct_U_m_s (list of m floats, m/s): wind speeds of the thrust table
      CT_tab (list of m floats): thrust coefficient table
      kind (string): 'yaw' or 'pitch'
      coarse (list of floats, deg): coarse grid of offsets
      fine (list of floats, deg): fine steps added to the current offset
      n_passes (int): passes over the turbines
      lambda_tab (list of a floats): tip-speed ratios of the C_P/C_T table (for 'pitch')
      pitch_tab_deg (list of b floats, deg): its pitch angles
      Cp_tab (a times b list of floats): its power coefficients
      CT_table (a times b list of floats): its thrust coefficients
      model (string): 'gaussian' or 'jensen'
      param (float): TI or k_w
      superposition (string): 'linear' or 'rss'
      p (float): power exponent
      q (float): thrust exponent

    Returns (from the interface table):
      A dict with the keys:
        offsets_deg (list of n floats, deg): best offset of each turbine
        P0_kW (float, kW): farm power with no offsets
        P_kW (float, kW): farm power with the best offsets
        gain (float): P/P_0 - 1"""
    raise NotImplementedError


def flap_load_analysis(psi_deg, M_flap_MNm):
    """Mean, 1P amplitude and half-ranges of blade-root flap moments over one revolution.

    Inputs (from the interface table):
      psi_deg (list of N floats, deg): blade azimuths over one revolution, evenly spaced
      M_flap_MNm (c times N list of floats, MN m): root flap moment over the revolution, one
          row per case

    Returns (from the interface table):
      A dict with the keys:
        mean_MNm (list of c floats, MN m): mean of each row
        amp_1P_MNm (list of c floats, MN m): 1P amplitude 2|X_1|
        half_range_MNm (list of c floats, MN m): half the range per revolution
        half_range_no1P_MNm (list of c floats, MN m): half the range with the 1P part removed"""
    raise NotImplementedError


# ---------------------------------------------------------------------------
# GIVEN -- do not change
# ---------------------------------------------------------------------------
def given_disk_points(D_m):
    """GIVEN.  Points on a rotor disk of diameter D_m and their area weights (8 rings x 16
    angles; the weights add up to 1).  Returns (py, pz, w): py the lateral and pz the vertical
    position of each point from the disk's center (m), w its weight.  The deficit averaged over a
    downstream rotor whose center is s to the right of the wake's axis is
    sum(w * deficit(s + py, pz))."""
    rr = (np.arange(8) + 0.5) / 8 * D_m / 2
    tt = 2 * np.pi * np.arange(16) / 16
    R, T = np.meshgrid(rr, tt, indexing="ij")
    w = np.repeat(rr[:, None], 16, axis=1)
    return (R * np.cos(T)).ravel(), (R * np.sin(T)).ravel(), (w / w.sum()).ravel()


def given_jensen(x_m, r_m, D_m, CT, k_w):
    """GIVEN.  Top-hat (Jensen) deficit x_m downstream at r_m from the wake's center (arrays
    allowed): (1 - sqrt(1 - CT)) / (1 + 2 k_w x / D)^2 inside the radius D/2 + k_w x, 0 outside
    and upstream."""
    x, r = np.asarray(x_m, float), np.asarray(r_m, float)
    d = (1.0 - np.sqrt(1.0 - CT)) / (1.0 + 2.0 * k_w * x / D_m) ** 2
    return np.where((x > 0) & (np.abs(r) <= D_m / 2 + k_w * x), d, 0.0)
