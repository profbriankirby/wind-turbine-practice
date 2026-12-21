"""
courseware.cost -- GIVEN, UNGRADED cost helper of the sizing practice pages (J, K, L; decision
29): what the component a student sized would cost.  Not graded; the graded cost of energy
starts with family W.

Method
------
Component capital cost from mass,  C = f c m  ($), with the per-kg rates c of the NREL cost and
scaling model, 2015 update (WISDEM nrel_csm_cost_2015.py, Apache-2.0) and one calibration
factor f = 0.972 that brings the model's turbine for the 2024 Cost of Wind Energy Review's
land-based reference (3.3 MW, 148 m rotor, 100 m hub) to the review's 1,091 $/kW (2023 dollars;
turbine_dynamics step 11h, outputs/11h_cost/cost.json).  Masses from the sized geometry:
    spar caps     m = integral of 2 w t rho ds   (two caps, width w, thickness t, along s)
    main shaft    m = rho pi d^2 / 4 L            (solid shaft of diameter d, length L)
    tower         m = sum of rho pi D t l         (thin-walled cans of diameter D, wall t,
                                                   length l)
    gearbox       priced by rated rotor torque: 50 $ per kN m (= 10 $/kg at 200 N m/kg)
    generator     m = 2.3 P + 3400 (P in kW; the model's regression), 12.4 $/kg
    brake         m = 0.00122 Q (Q rated rotor torque, N m), 3.6254 $/kg
Spar-cap MATERIAL cost (fiber + resin; no labor) from NREL's detailed blade cost model
(Bortolotti et al. 2019, NREL/TP-5000-73585; 2019 dollars):
    C_cap = m [w_f p_fiber (1 + waste) + (1 - w_f) p_resin]
    carbon UD 30.00 $/kg, glass UD 1.87 $/kg, resin 3.63 $/kg, waste 0.05, fiber mass
    fraction w_f: glass 0.745, carbon 0.65 (assumed); laminate densities of the course
    layups: carbon 1220, glass 1940 kg/m^3.
Valid for megawatt turbines; for a small turbine the model is outside its range (the 2024
review's distributed wind: about 8,665 $/kW installed for a 20 kW turbine).
Units: kg, m, N m, kW, US dollars.  Packages: numpy.
"""

import numpy as np

# ---------------------------------------------------------------------------
# 1. Constants (sources in the module docstring)
# ---------------------------------------------------------------------------
F_CAL = 0.972                 # calibration factor to 2023 dollars (turbine_dynamics step 11h)
RATE = {"blade": 14.6, "low_speed_shaft": 11.9, "generator": 12.4, "brake": 3.6254,
        "tower": 2.9}         # $/kg, 2015 model
GEARBOX_PER_KNM = 50.0        # $ per kN m of rated rotor torque
CAP = {"carbon": {"rho": 1220.0, "price": 30.00, "wf": 0.65},
       "glass": {"rho": 1940.0, "price": 1.87, "wf": 0.745}}
RESIN_PRICE, WASTE = 3.63, 0.05
SMALL_PER_KW = 8665.0         # $/kW installed, 2024 review, 20 kW residential turbine
MW_RANGE_KW = 500.0           # below this rating the per-kg model is outside its range


def cap_material(E_Pa):
    """'carbon' for a cap laminate modulus above 80 GPa, else 'glass'."""
    return "carbon" if float(E_Pa) > 80e9 else "glass"


def cap_cost(s_m, w_m, t_m, material):
    """Mass (kg) and material cost ($, 2019) of the two spar caps of one blade.

    m = integral of 2 w t rho ds (trapezoid rule over the stations s);
    C = m [w_f p_fiber (1 + waste) + (1 - w_f) p_resin]."""
    p = CAP[material]
    s = np.asarray(s_m, float)
    a = 2.0 * np.nan_to_num(np.asarray(w_m, float)) * np.nan_to_num(np.asarray(t_m, float))
    m = float(np.sum(0.5 * (a[1:] + a[:-1]) * np.diff(s))) * p["rho"]   # trapezoid rule
    c = m * (p["wf"] * p["price"] * (1 + WASTE) + (1 - p["wf"]) * RESIN_PRICE)
    return {"mass_kg": m, "cost": c}


def blade_cost(mass_kg):
    """Cost ($, 2023) of one blade of the given mass from the calibrated model: f 14.6 m."""
    return F_CAL * RATE["blade"] * float(mass_kg)


def shaft_cost(d_m, L_m, rho=7850.0):
    """Mass (kg) and cost ($, 2023) of a solid main shaft: m = rho pi d^2 / 4 L, C = f 11.9 m."""
    m = rho * np.pi * float(d_m) ** 2 / 4.0 * float(L_m)
    return {"mass_kg": float(m), "cost": F_CAL * RATE["low_speed_shaft"] * m}


def gearbox_cost(Q_rotor_Nm, ratio):
    """Cost ($, 2023) of a gearbox for rated rotor torque Q: f 50 $ per kN m; 0 for direct
    drive (ratio 1)."""
    return 0.0 if float(ratio) <= 1.0 else F_CAL * GEARBOX_PER_KNM * float(Q_rotor_Nm) * 1e-3


def generator_cost(P_kW):
    """Mass (kg) and cost ($, 2023) of a generator of rating P from the model's regression
    m = 2.3 P + 3400 (the 15-MW's direct-drive generator is far heavier: step 11h uses its
    published 369 t)."""
    m = 2.3 * float(P_kW) + 3400.0
    return {"mass_kg": m, "cost": F_CAL * RATE["generator"] * m}


def brake_cost(Q_rotor_Nm):
    """Mass (kg) and cost ($, 2023) of the brake: m = 0.00122 Q, C = f 3.6254 m."""
    m = 0.00122 * float(Q_rotor_Nm)
    return {"mass_kg": m, "cost": F_CAL * RATE["brake"] * m}


def tower_cost(D_m, t_m, l_m, rho):
    """Mass (kg) and cost ($, 2023) of a tower of thin-walled cans: m = sum rho pi D t l,
    C = f 2.9 m.  D, t: outer diameter and wall of each can (m); l: can lengths (m)."""
    D, t = np.asarray(D_m, float), np.asarray(t_m, float)
    lseg = np.broadcast_to(np.asarray(l_m, float), D.shape)
    m = float(np.sum(rho * np.pi * D * t * lseg))
    return {"mass_kg": m, "cost": F_CAL * RATE["tower"] * m}
