"""
torque_law.py -- Wind Turbine Generator Torque Controller Law (E2: the IEA 15-MW).

Your name:

Write the two functions below: the generator torque law of the IEA 15-MW
(generator_torque, a function of the filtered rotor speed and the pitch) and one sample of
the torque controller that filters the measured speed, applies the law and limits the
torque's rate of change (torque_step).  torque_controller, given, runs torque_step over a
whole history; the grader calls it, and the capstone (control H) calls torque_step.  The rules are in your homework and in the docstrings.
This file is a module of your package windpower: keep it in your windpower folder.
You may use numpy.  Keep the function names and arguments exactly as given: the grader calls
them, and passes the law's parameters as a dict (the hidden Gradescope cases pass other
numbers, so do not hard-code any).
"""

import numpy as np

_GIVEN = (np,)                    # numpy, for your use


def generator_torque(Omega_f_rad_s, pitch_deg, params):
    """The generator torque on the rotor and the control region at each pair
    (Omega_f_rad_s[i], pitch_deg[i]) of filtered rotor speed (rad/s) and pitch (deg).

    params (dict), all on the rotor (low-speed) shaft:
      Omega_cutin_rad_s  Omega_c, the generator's cut-in speed
      Omega_rgn2_rad_s   Omega_2, where region 2 starts
      Omega_rated_rad_s  Omega_r, where region 3 starts by speed
      k_Nms2             k, the region-2 gain (N m s^2/rad^2)
      slip               the induction generator's slip in region 2.5 (-)
      P_mech_W           P, the rated mechanical power (W)
      Q_max_Nm           T_max, the torque limit (N m)
      rate_max_Nm_s      the torque rate limit (N m/s; used by torque_controller)
      pitch_rgn3_deg     pitch_3, the pitch above which region 3 holds at any speed
      filter_corner_rad_s  omega_c, the speed filter's corner (rad/s; torque_controller)

    Derived constants: Omega_s = Omega_r / (1 + slip);  s15 = k Omega_2^2 / (Omega_2 - Omega_c);
      s25 = (P / Omega_r) / (Omega_r - Omega_s);
      Omega_t = (s25 - sqrt(s25 (s25 - 4 k Omega_s))) / (2 k)   (where k Omega^2 meets the
      region-2.5 line)
    Torque magnitude T, tested in this order:
      region 3    Omega_f >= Omega_r  or  pitch >= pitch_3:  T = P / Omega_f
      region 1    Omega_f <= Omega_c:                        T = 0
      region 1.5  Omega_f <  Omega_2:                        T = s15 (Omega_f - Omega_c)
      region 2    Omega_f <  Omega_t:                        T = k Omega_f^2
      region 2.5  otherwise:                                 T = s25 (Omega_f - Omega_s)
    then 0 <= T <= T_max.  The torque on the rotor is Q_gen = -T (it brakes the rotor).

    Returns a dict of two lists, one entry per pair: Q_gen_Nm, region (1, 1.5, 2, 2.5, 3).
    """
    n = len(Omega_f_rad_s)
    out = {"Q_gen_Nm": [0.0] * n, "region": [0.0] * n}
    # replace: fill each entry by the rules above
    return out


def torque_step(state, Omega_meas_rad_s, pitch_deg, dt_s, params):
    """ONE sample of the torque controller: the measured rotor speed
    Omega_meas_rad_s (rad/s) and the pitch pitch_deg (deg) of this sample, every dt_s
    seconds.  state is None on the first sample, else the dict you returned last time.

      first sample:  Omega_f = Omega_meas;  Q = generator_torque at Omega_f
      later samples: Omega_f = (1 - a) Omega_meas + a Omega_f_previous,  a = exp(-omega_c dt)
                     Q_cmd = generator_torque at Omega_f and the pitch
                     Q = Q_previous + (Q_cmd - Q_previous) limited to +/- rate_max_Nm_s dt

    Returns (outputs, new_state): outputs is a dict with Omega_f_rad_s, Q_gen_Nm, region (of
    the law at the filtered speed); new_state is any dict you need next time (e.g. the
    filtered speed and the torque).  The capstone (control H) calls this function once per
    time step of the turbine simulation.
    """
    out = {"Omega_f_rad_s": 0.0, "Q_gen_Nm": 0.0, "region": 0.0}
    # replace: filter, law, rate limit
    return out, {}


def torque_controller(Omega_meas_rad_s, pitch_deg, dt_s, params):
    """GIVEN (do not change): the torque controller over a whole history, one call of
    torque_step per sample.  Returns a dict of three lists, one entry per sample:
    Omega_f_rad_s, Q_gen_Nm, region."""
    out = {"Omega_f_rad_s": [], "Q_gen_Nm": [], "region": []}
    state = None
    for Wm, b in zip(Omega_meas_rad_s, pitch_deg):
        o, state = torque_step(state, float(Wm), float(b), dt_s, params)
        for k in out:
            out[k].append(o[k])
    return out
