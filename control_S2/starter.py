"""
ipc.py -- Individual Pitch Control (S2: IEA 15-MW).

Your name:

Write the six functions below for the IEA 15-MW: the Coleman transform of the
three blades' flap moments (coleman) and its inverse for pitch demands (inverse_coleman), the
blade's flap-moment sensitivity to pitch (flap_sensitivity), the loop's gains (ipc_gains), ONE
sample of the individual pitch controller (ipc_step), and the 1P amplitude and fatigue load of a
moment history (load_1p).  The GIVEN function ipc_controller runs your ipc_step over a whole
history, and the GIVEN function rainflow counts the cycles of a history: do not change them.
The rules are in your homework and in the docstrings.  This file is a module of your package
windpower: keep it in your windpower folder.  You may use numpy.

Azimuth: psi = 0 with the blade pointing UP; blade i (0, 1, 2) is at psi_1 + 2 pi i / 3.
"""

import numpy as np

_GIVEN = (np,)                    # numpy, for your use


def coleman(flap_Nm, psi1_rad):
    """The collective, tilt and yaw moments of three blades' flap moments.

    Inputs (from the interface table):
      flap_Nm (n times 3 list of floats, N m): blade-root flap moments of the three blades at
          each sample
      psi1_rad (list of n floats, rad): azimuth of blade 1 (psi = 0: blade up)

    Returns (from the interface table):
      A dict with the keys:
        M_0 (list of n floats, N m): collective moment
        M_tilt (list of n floats, N m): tilt moment
        M_yaw (list of n floats, N m): yaw moment"""
    raise NotImplementedError


def inverse_coleman(b_tilt_deg, b_yaw_deg, psi1_rad, psi_off_rad):
    """The three blades' pitch offsets from tilt and yaw demands.

    Inputs (from the interface table):
      b_tilt_deg (list of n floats, deg): tilt pitch demand
      b_yaw_deg (list of n floats, deg): yaw pitch demand
      psi1_rad (list of n floats, rad): azimuth of blade 1
      psi_off_rad (float, rad): azimuth offset added to every blade

    Returns (from the interface table):
      A dict with the keys:
        dbeta_deg (n times 3 list of floats, deg): pitch offset of each blade"""
    raise NotImplementedError


def flap_sensitivity(r_m, dr_m, dFn_dbeta_N_m_rad, r_hub_m):
    """dM_flap/dbeta of one blade about its root.

    Inputs (from the interface table):
      r_m (list of s floats, m): section radii from the rotor center
      dr_m (list of s floats, m): section widths
      dFn_dbeta_N_m_rad (list of s floats, N/(m rad)): section normal-force sensitivity to
          pitch
      r_hub_m (float, m): hub radius (the blade root)

    Returns (from the interface table):
      A dict with the keys:
        dM_dbeta_Nm_rad (float, N m/rad): flap-moment sensitivity of one blade about its root"""
    raise NotImplementedError


def ipc_gains(dM_dbeta_Nm_rad, Omega_rad_s, bandwidth_fraction, lowpass_fraction):
    """The integral gain, the loop bandwidth and the low-pass corner.

    Inputs (from the interface table):
      dM_dbeta_Nm_rad (float, N m/rad): flap-moment sensitivity
      Omega_rad_s (float, rad/s): rotor speed (1P)
      bandwidth_fraction (float): loop bandwidth as a fraction of 1P
      lowpass_fraction (float): low-pass corner as a fraction of 1P

    Returns (from the interface table):
      A dict with the keys:
        Ki_rad_per_Nms (float, rad/(N m s)): integral gain
        omega_ipc_rad_s (float, rad/s): loop bandwidth
        omega_lp_rad_s (float, rad/s): low-pass corner"""
    raise NotImplementedError


def ipc_step(state, flap_Nm, psi1_rad, dt_s, params):
    """One sample of the individual pitch controller.

    Inputs (from the interface table):
      state (dict or None): None on the first sample, else the new_state you returned last
          time
      flap_Nm (list of 3 floats, N m): the blades' flap moments now
      psi1_rad (float, rad): azimuth of blade 1 now
      dt_s (float, s): sample interval
      params (dict): the controller's settings
        params["Ki_rad_per_Nms"] (float, rad/(N m s)): integral gain
        params["omega_lp_rad_s"] (float, rad/s): low-pass corner
        params["psi_off_rad"] (float, rad): azimuth offset of the inverse transform
        params["dbeta_max_deg"] (float, deg): largest amplitude of the offsets
        params["rate_max_deg_s"] (float, deg/s): largest rate of each blade's offset

    Returns (from the interface table):
      A tuple (outputs, new_state).
      Keys of outputs:
        dbeta_deg (list of 3 floats, deg): pitch offsets of the blades
        M_tilt_f_Nm (float, N m): low-passed tilt moment
        M_yaw_f_Nm (float, N m): low-passed yaw moment"""
    raise NotImplementedError


def load_1p(t_s, M_Nm, Omega_rad_s, m_slope, n_eq):
    """The 1P amplitude, the mean and the damage-equivalent range of a moment history.

    Inputs (from the interface table):
      t_s (list of n floats, s): times
      M_Nm (list of n floats, N m): moment history
      Omega_rad_s (float, rad/s): rotor speed
      m_slope (float): Woehler slope
      n_eq (float): equivalent number of cycles

    Returns (from the interface table):
      A dict with the keys:
        amp_1P_Nm (float, N m): amplitude of the 1P harmonic
        mean_Nm (float, N m): mean of the fit
        DEL_Nm (float, N m): damage-equivalent range"""
    raise NotImplementedError


def ipc_controller(flap_Nm, psi1_rad, dt_s, params):
    """GIVEN (do not change): the controller over a whole history, one call of ipc_step per sample.

    Inputs (from the interface table):
      flap_Nm (n times 3 list of floats, N m): flap moment history
      psi1_rad (list of n floats, rad): azimuth history
      dt_s (float, s): sample interval
      params (dict): the controller's settings
        params["Ki_rad_per_Nms"] (float, rad/(N m s)): integral gain
        params["omega_lp_rad_s"] (float, rad/s): low-pass corner
        params["psi_off_rad"] (float, rad): azimuth offset of the inverse transform
        params["dbeta_max_deg"] (float, deg): largest amplitude of the offsets
        params["rate_max_deg_s"] (float, deg/s): largest rate of each blade's offset

    Returns (from the interface table):
      A dict with the keys:
        dbeta_deg (n times 3 list of floats, deg): pitch offsets
        M_tilt_f_Nm (list of n floats, N m): low-passed tilt moment
        M_yaw_f_Nm (list of n floats, N m): low-passed yaw moment"""
    out, state = {"dbeta_deg": [], "M_tilt_f_Nm": [], "M_yaw_f_Nm": []}, None
    for f, p in zip(flap_Nm, psi1_rad):
        o, state = ipc_step(state, f, p, dt_s, params)
        for k in out:
            out[k].append(o[k])
    return out


def rainflow(x):
    """GIVEN (do not change): rainflow cycles of the history x (ASTM E1049 three-point method).
    Returns (ranges, counts): numpy arrays, counts 1.0 for full cycles and 0.5 for half cycles."""
    x = np.asarray(x, dtype=float)
    tp = [x[0]] + [x[i] for i in range(1, len(x) - 1) if (x[i] - x[i - 1]) * (x[i + 1] - x[i]) < 0] + [x[-1]]
    rng, cnt, st = [], [], []
    for p in tp:
        st.append(float(p))
        while len(st) >= 3:
            X, Y = abs(st[-1] - st[-2]), abs(st[-2] - st[-3])
            if X < Y:
                break
            if len(st) == 3:
                rng.append(Y)
                cnt.append(0.5)
                st.pop(0)
            else:
                rng.append(Y)
                cnt.append(1.0)
                last = st.pop()
                st.pop()
                st.pop()
                st.append(last)
    for a, b in zip(st[:-1], st[1:]):
        rng.append(abs(b - a))
        cnt.append(0.5)
    return np.asarray(rng), np.asarray(cnt)
