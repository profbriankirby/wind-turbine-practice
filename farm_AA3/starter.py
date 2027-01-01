"""
economics.py -- The Cost of Energy of a Wind Farm (AA3: Horns Rev 1).

Your name:

Write the seven functions below, which price the energy of Horns Rev 1: the capital cost
of a turbine from the NREL cost-and-scaling model (turbine_cost), a generic power curve
(power_curve), the annual energy of one turbine at its hub height (aep), the plant's levelized cost
of energy (plant_lcoe), the trade-offs of rotor diameter, rating and hub height (design_sweep) and
of spacing (spacing_lcoe), and how certain the result is (uncertainty).  The rules are in the module's
PDF and in the docstrings; each docstring lists every input and every returned key with its
unit.  This file is part of your package windpower: keep it in your windpower folder.  You may
use numpy (imported below).  Keep the function names and arguments exactly as given (the hidden Gradescope cases
pass other numbers).

COMPONENTS (GIVEN, at the end) is the order of the turbine's components in turbine_cost's lists.
Costs are in US dollars of 2023.
"""

import numpy as np

assert np  # numpy is imported for you


def turbine_cost(D_m, P_kW, H_m, Q_Nm, n_blades, direct_drive, factor):
    """Masses and capital cost of a turbine's components (NREL cost and scaling model, 2015).

    Inputs (from the interface table):
      D_m (float, m): rotor diameter
      P_kW (float, kW): rating
      H_m (float, m): hub height (tower length)
      Q_Nm (float, N m): rated rotor torque
      n_blades (int): number of blades
      direct_drive (bool): True: no gearbox and no high-speed shaft
      factor (float): calibration factor (times the offshore factor offshore)

    Returns (from the interface table):
      A dict with the keys:
        mass_kg (list of 19 floats, kg): mass of each component in the given order (blade: ONE
            blade)
        cost_usd (list of 19 floats, USD): cost of each component (blade: all blades)
        rotor_usd (float, USD): blades, hub, pitch system, spinner
        nacelle_usd (float, USD): all the others except the tower
        tower_usd (float, USD): the tower
        turbine_usd (float, USD): the whole turbine"""
    raise NotImplementedError


def power_curve(U_m_s, D_m, P_kW, Cp, eta, U_in_m_s, U_out_m_s, rho):
    """A generic power curve: constant Cp up to the rating.

    Inputs (from the interface table):
      U_m_s (list of n floats, m/s): wind speeds
      D_m (float, m): rotor diameter
      P_kW (float, kW): rating
      Cp (float): power coefficient below the rated speed
      eta (float): drivetrain and generator efficiency
      U_in_m_s (float, m/s): cut-in wind speed
      U_out_m_s (float, m/s): cut-out wind speed
      rho (float, kg/m^3): air density

    Returns (from the interface table):
      A dict with the keys:
        P_kW (list of n floats, kW): electrical power"""
    raise NotImplementedError


def aep(power_U_m_s, power_kW, rose_f, rose_A, rose_k, H_m, H_ref_m, alpha, wake_loss, other_loss, du_m_s):
    """Annual energy of one turbine at its hub height, with the losses.

    Inputs (from the interface table):
      power_U_m_s (list of m floats, m/s): wind speeds of the power table
      power_kW (list of m floats, kW): power table
      rose_f (list of s floats): sector frequencies
      rose_A (list of s floats, m/s): sector Weibull scales at the height H_ref_m
      rose_k (list of s floats): sector Weibull shapes
      H_m (float, m): hub height
      H_ref_m (float, m): height of the climate data
      alpha (float): power-law shear exponent alpha_s
      wake_loss (float): fraction lost to wakes
      other_loss (float): fraction lost otherwise (availability, electrical, other)
      du_m_s (float, m/s): wind-speed bin width (bins from 0 to 30 m/s)

    Returns (from the interface table):
      A dict with the keys:
        gross_MWh (float, MWh): annual energy of one turbine without losses
        net_MWh (float, MWh): annual energy with the losses
        CF (float): net capacity factor"""
    raise NotImplementedError


def plant_lcoe(N, P_kW, turbine_usd, bos_per_kW, soft_per_kW, cable_m, cable_usd_per_m, area_km2, area_usd_per_km2,
               fcr, opex_per_kW_yr, net_MWh_per_turbine):
    """Capital cost, annual cost and levelized cost of energy of a wind plant.

    Inputs (from the interface table):
      N (int): number of turbines
      P_kW (float, kW): rating of one turbine
      turbine_usd (float, USD): capital cost of one turbine
      bos_per_kW (float, USD/kW): balance of system without array cable and lease
      soft_per_kW (float, USD/kW): soft costs
      cable_m (float, m): array cable length
      cable_usd_per_m (float, USD/m): array cable cost
      area_km2 (float, km^2): lease area
      area_usd_per_km2 (float, USD/km^2): lease cost
      fcr (float): fixed charge rate (per year)
      opex_per_kW_yr (float, USD/(kW yr)): operating expenditure
      net_MWh_per_turbine (float, MWh): net annual energy of one turbine

    Returns (from the interface table):
      A dict with the keys:
        capex_usd (float, USD): capital expenditure of the plant
        capex_per_kW (float, USD/kW): per kW installed
        annual_cost_usd (float, USD): fixed charge on the capital plus operating expenditure,
            per year
        lcoe_usd_MWh (float, USD/MWh): levelized cost of energy"""
    raise NotImplementedError


def design_sweep(D_m, P_kW, H_m, site, plant):
    """Turbine cost, energy and cost of energy of candidate turbine designs.

    Inputs (from the interface table):
      D_m (list of c floats, m): rotor diameter of each candidate
      P_kW (list of c floats, kW): rating of each candidate
      H_m (list of c floats, m): hub height of each candidate
      site (dict): the site and the power-curve constants: V_tip_m_s, Cp, eta, U_in_m_s,
          U_out_m_s, rho, H_ref_m, alpha, wake_loss, other_loss, du_m_s, rose_f, rose_A,
          rose_k
      plant (dict): the plant: N, spacing_D, bos_per_kW, soft_per_kW, cable_usd_per_m,
          area_usd_per_km2, fcr, opex_per_kW_yr, n_blades, direct_drive, factor

    Returns (from the interface table):
      A dict with the keys:
        turbine_usd (list of c floats, USD): turbine capital cost of each candidate
        net_MWh (list of c floats, MWh): net annual energy of one turbine
        lcoe_usd_MWh (list of c floats, USD/MWh): levelized cost of energy
        best (int): index of the lowest cost of energy"""
    raise NotImplementedError


def spacing_lcoe(spacings_D, wake_loss, D_m, P_kW, N, turbine_usd, gross_MWh, other_loss, bos_per_kW, soft_per_kW,
                 cable_usd_per_m, area_usd_per_km2, fcr, opex_per_kW_yr):
    """Cost of energy of a square-grid plant against its spacing.

    Inputs (from the interface table):
      spacings_D (list of c floats): grid spacings in rotor diameters
      wake_loss (list of c floats): annual wake loss at each spacing
      D_m (float, m): rotor diameter
      P_kW (float, kW): rating
      N (int): number of turbines
      turbine_usd (float, USD): capital cost of one turbine
      gross_MWh (float, MWh): gross annual energy of one turbine
      other_loss (float): losses other than wakes
      bos_per_kW (float, USD/kW): balance of system without array cable and lease
      soft_per_kW (float, USD/kW): soft costs
      cable_usd_per_m (float, USD/m): array cable cost
      area_usd_per_km2 (float, USD/km^2): lease cost
      fcr (float): fixed charge rate
      opex_per_kW_yr (float, USD/(kW yr)): operating expenditure

    Returns (from the interface table):
      A dict with the keys:
        lcoe_usd_MWh (list of c floats, USD/MWh): levelized cost of energy at each spacing
        best_spacing_D (float): spacing of the lowest cost of energy"""
    raise NotImplementedError


def uncertainty(net_MWh, sigmas, capex_usd, fcr, opex_usd_yr, delta):
    """P90 energy, the cost of energy at P50 and P90, and a tornado of the cost of energy.

    Inputs (from the interface table):
      net_MWh (float, MWh): P50 annual energy
      sigmas (list of floats): independent fractional uncertainties of the energy
      capex_usd (float, USD): capital expenditure
      fcr (float): fixed charge rate
      opex_usd_yr (float, USD): operating expenditure per year
      delta (float): fractional change of each input for the tornado

    Returns (from the interface table):
      A dict with the keys:
        sigma (float): combined fractional uncertainty
        P90_MWh (float, MWh): energy exceeded with 90 % probability
        lcoe_P50 (float, USD/MWh): cost of energy at P50
        lcoe_P90 (float, USD/MWh): cost of energy at P90
        tornado_low (list of 4 floats, USD/MWh): cost of energy with CapEx, FCR, OpEx, energy
            each lowered by delta
        tornado_high (list of 4 floats, USD/MWh): the same, each raised by delta"""
    raise NotImplementedError


# ---------------------------------------------------------------------------
# GIVEN -- do not change
# ---------------------------------------------------------------------------
COMPONENTS = ["blade", "hub", "pitch_system", "spinner", "low_speed_shaft", "main_bearings", "gearbox",
              "brake", "high_speed_shaft", "generator", "bedplate", "yaw_system", "cooling", "transformer",
              "nacelle_cover", "platforms", "tower", "electrical_connections", "controls"]
