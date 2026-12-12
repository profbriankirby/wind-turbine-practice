"""
torque_law.py -- Control E1: generator torque law of the NREL 5-MW.

Your name:

Write the two functions below: the generator torque law of the NREL 5-MW
(generator_torque, a function of the filtered rotor speed and the pitch) and the sampled
torque controller that filters the measured speed, applies the law and limits the torque's
rate of change (torque_controller).  The rules are in your homework and in the docstrings.
You may use numpy.  Keep the function names and arguments exactly as given: the grader calls
them, and passes the law's parameters as a dict (the hidden Gradescope cases pass other
numbers, so do not hard-code any).
"""

import numpy as np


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


def torque_controller(Omega_meas_rad_s, pitch_deg, dt_s, params):
    """The sampled torque controller: one sample per measured rotor speed
    Omega_meas_rad_s[i] (rad/s) and pitch pitch_deg[i] (deg), every dt_s seconds.

      first sample:  Omega_f = Omega_meas;  Q = generator_torque at Omega_f
      later samples: Omega_f = (1 - a) Omega_meas + a Omega_f_previous,  a = exp(-omega_c dt)
                     Q_cmd = generator_torque at Omega_f and the pitch
                     Q = Q_previous + (Q_cmd - Q_previous) limited to +/- rate_max_Nm_s dt

    Returns a dict of three lists, one entry per sample:
      Omega_f_rad_s, Q_gen_Nm, region (the region of the law at the filtered speed).
    """
    n = len(Omega_meas_rad_s)
    out = {"Omega_f_rad_s": np.zeros(n).tolist(), "Q_gen_Nm": [0.0] * n, "region": [0.0] * n}
    # replace: filter, law, rate limit, sample by sample
    return out
