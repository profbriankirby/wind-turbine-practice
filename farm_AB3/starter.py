"""
storage.py -- Storage, Curtailment and the Grid (AB3: Horns Rev 1).

Your name:

Write the seven functions below, which follow a year of Horns Rev 1's hourly output into
the electricity market: what it earns (revenue), what an export limit costs (curtail), how a store
would charge and discharge (storage_dispatch) and whether it pays (storage_economics), the store
that would make the output flat (firming), how much the farm counts when power is scarce
(capacity_value), and the reactive power the grid code asks for (reactive).  The rules are in the module's
PDF and in the docstrings; each docstring lists every input and every returned key with its
unit.  This file is part of your package windpower: keep it in your windpower folder.  You may
use numpy (imported below).  Keep the function names and arguments exactly as given (the hidden
Gradescope cases pass other numbers, other step lengths and synthetic years).

Prices and money are in US dollars; return lists as Python lists or numpy arrays.
"""

import numpy as np

assert np  # numpy is imported for you


def revenue(P_MW, price_usd_MWh, dt_h):
    """The farm's energy, revenue, capture price and value factor over the steps given.

    Inputs (from the interface table):
      P_MW (list of n floats, MW): the farm's mean output in each step
      price_usd_MWh (list of n floats, USD/MWh): the market price in each step
      dt_h (float, h): length of a step

    Returns (from the interface table):
      A dict with the keys:
        energy_MWh (float, MWh): energy produced
        revenue_usd (float, USD): the energy sold at the market price
        capture_price (float, USD/MWh): revenue / energy (the energy-weighted mean price)
        baseload_price (float, USD/MWh): the time-weighted mean price
        value_factor (float): capture price / baseload price
        negative_MWh (float, MWh): energy produced while the price was below zero"""
    raise NotImplementedError


def curtail(P_MW, price_usd_MWh, limit_MW, dt_h, curtail_negative):
    """The output exported through a connection with an export limit (and optionally none at
    negative prices), and what that costs.

    Inputs (from the interface table):
      P_MW (list of n floats, MW): the farm's output
      price_usd_MWh (list of n floats, USD/MWh): the market price
      limit_MW (float, MW): export limit of the grid connection
      dt_h (float, h): length of a step
      curtail_negative (bool): True: also stop exporting while the price is below zero

    Returns (from the interface table):
      A dict with the keys:
        delivered_MW (list of n floats, MW): the output exported
        curtailed_MWh (float, MWh): energy not exported
        curtailed_fraction (float): curtailed / energy produced
        revenue_usd (float, USD): revenue of the exported energy
        revenue_change_usd (float, USD): that revenue minus the revenue of exporting
            everything"""
    raise NotImplementedError


def storage_dispatch(P_MW, price_usd_MWh, dt_h, limit_MW, P_store_MW, E_store_MWh, eta_rt, p_low, p_high, soc0_frac):
    """A store beside the farm, run by the rule in the module's PDF, step by step: capture
    what the limit would curtail, charge at low prices, discharge at high ones.

    Inputs (from the interface table):
      P_MW (list of n floats, MW): the farm's output
      price_usd_MWh (list of n floats, USD/MWh): the market price
      dt_h (float, h): length of a step
      limit_MW (float, MW): export limit
      P_store_MW (float, MW): storage power rating (charge and discharge)
      E_store_MWh (float, MWh): storage energy capacity
      eta_rt (float): round-trip efficiency
      p_low (float, USD/MWh): charge from the farm at or below this price
      p_high (float, USD/MWh): discharge at or above this price
      soc0_frac (float): state of charge at the start, as a fraction of the capacity

    Returns (from the interface table):
      A dict with the keys:
        soc_MWh (list of n floats, MWh): state of charge at the end of each step
        export_MW (list of n floats, MW): the plant's export
        revenue_usd (float, USD): revenue of the export
        revenue_gain_usd (float, USD): that minus the revenue with the limit and no storage
        discharged_MWh (float, MWh): energy taken out of the store
        captured_MWh (float, MWh): output above the limit put into the store
        cycles (float): discharged / capacity"""
    raise NotImplementedError


def storage_economics(P_store_MW, E_store_MWh, usd_per_kW, usd_per_kWh, fom_usd_per_kW_yr, rate, life_yr,
                      discharged_MWh_yr, revenue_gain_usd_yr):
    """Capital cost, annual cost and break-even of a store.

    Inputs (from the interface table):
      P_store_MW (float, MW): power rating
      E_store_MWh (float, MWh): energy capacity
      usd_per_kW (float, USD/kW): cost per kW of power
      usd_per_kWh (float, USD/kWh): cost per kWh of capacity
      fom_usd_per_kW_yr (float, USD/(kW yr)): fixed operation and maintenance
      rate (float): real discount rate (per year)
      life_yr (float, yr): economic life
      discharged_MWh_yr (float, MWh): energy discharged per year
      revenue_gain_usd_yr (float, USD): revenue gained per year

    Returns (from the interface table):
      A dict with the keys:
        capex_usd (float, USD): capital expenditure
        crf (float): capital recovery factor
        annual_cost_usd (float, USD): CRF CapEx + fixed O&M, per year
        net_annual_usd (float, USD): revenue gain minus annual cost
        cost_per_MWh (float, USD/MWh): annual cost / energy discharged
        breakeven_capex_usd (float, USD): the CapEx at which the gain would pay"""
    raise NotImplementedError


def firming(P_MW, dt_h, target_MW, eta_rt):
    """The store that turns the farm's output into a flat target (the sequent-peak rule).

    Inputs (from the interface table):
      P_MW (list of n floats, MW): the farm's output
      dt_h (float, h): length of a step
      target_MW (float, MW): the flat output to deliver
      eta_rt (float): round-trip efficiency

    Returns (from the interface table):
      A dict with the keys:
        energy_MWh (float, MWh): storage capacity needed (largest drawdown of the stored
            energy)
        charge_MW (float, MW): largest charging power
        discharge_MW (float, MW): largest discharging power
        spilled_MWh (float, MWh): surplus output that finds the store full
        end_deficit_MWh (float, MWh): how far below full the store ends"""
    raise NotImplementedError


def capacity_value(P_MW, price_usd_MWh, rated_MW, top_hours):
    """The farm's mean output in the highest-price steps, as a share of its rating.

    Inputs (from the interface table):
      P_MW (list of n floats, MW): the farm's output
      price_usd_MWh (list of n floats, USD/MWh): the market price (high price = scarcity)
      rated_MW (float, MW): the farm's rating
      top_hours (int): number of highest-price steps

    Returns (from the interface table):
      A dict with the keys:
        mean_top_MW (float, MW): mean output in the highest-price steps
        credit (float): that / rating
        CF (float): capacity factor
        exceeded_95_MW (float, MW): output exceeded in 95 % of the steps"""
    raise NotImplementedError


def reactive(P_MW, S_MVA, q_frac, rated_MW):
    """The reactive power the converters can give at each active power, against the grid
    code's requirement.

    Inputs (from the interface table):
      P_MW (list of m floats, MW): active powers
      S_MVA (float, MVA): apparent-power rating of the converters
      q_frac (float): reactive power required, as a fraction of the rating
      rated_MW (float, MW): the farm's rating

    Returns (from the interface table):
      A dict with the keys:
        Q_avail_Mvar (list of m floats, Mvar): reactive power available at each active power
        Q_req_Mvar (float, Mvar): reactive power required
        margin_Mvar (list of m floats, Mvar): available minus required
        ok_fraction (float): fraction of the powers with a margin of zero or more
        S_needed_MVA (float, MVA): apparent-power rating that meets the requirement at full
            power
        power_factor (float): rating / that"""
    raise NotImplementedError
