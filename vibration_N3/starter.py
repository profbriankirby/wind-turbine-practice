"""
blade_modes.py -- Blade Sections and Blade Modes (N3: the small SG604x turbine).

Your name:

Write the three functions below: the mass and stiffness of a blade's cross section
from its thin wall (section_properties); the blade's flap and edge natural frequencies,
clamped at the root and not rotating (blade_modes); and the polynomial OpenFAST's ElastoDyn
uses for a mode shape (mode_shape_poly).  The rules are in your homework and in the
docstrings.  This file is a module of your package windpower: keep it in your windpower
folder.  You may use numpy and scipy, and your own beam elements from beam_fe.py (family M):
copy the functions you need into this file, so that Gradescope finds them.  Keep the function
names and arguments exactly as given (the hidden Gradescope cases pass other numbers).

Section frame: x1 flapwise (normal to the chord), x2 edgewise (along the chord), in m.  The
wall is a set of straight segments on its midline, segment k from node i[k] to node j[k],
with thickness t[k] (m), moduli E[k], G[k] along the blade (Pa), density rho[k] (kg/m^3),
web[k] = 1 for a shear web and 0 for the outer shell.
"""

import numpy as np
from scipy.linalg import eigh


def section_properties(x1_m, x2_m, i, j, t_m, E_Pa, G_Pa, rho_kg_m3, web):
    """For each segment: length L, midpoint p, direction d = (node j - node i) / L.
      mass per length   m  = sum rho t L                (kg/m)
      axial stiffness   EA = sum E t L                  (N)
      tension center    c  = sum E t L p / EA           ([x1, x2], m)
      EI_flap = sum E t [ L y1^2 + L^3 d1^2 / 12 ],  EI_edge = sum E t [ L y2^2 + L^3 d2^2 / 12 ]
                with y = p - c                          (N m^2)
      GJ = 4 A^2 / sum L / (G t), the sum over the SHELL segments only (web = 0), A the area
           the shell's midline encloses (the shoelace formula)   (Bredt-Batho, N m^2)
    Returns {"m_kg_m", "EA_N", "center_m": [x1, x2], "EI_flap_Nm2", "EI_edge_Nm2", "GJ_Nm2"}."""
    raise NotImplementedError


def blade_modes(r_m, m_kg_m, EI_flap_Nm2, EI_edge_Nm2, n_modes):
    """The blade, clamped at r_m[0], as a chain of Euler-Bernoulli elements, one per
    interval between stations, each with the MEAN of its two stations' m and EI.  Flap and edge
    separately (uncoupled, untwisted, not rotating): K phi = omega^2 M phi with the root's
    deflection and rotation removed; f = omega / (2 pi).
    Returns {"mass_kg": trapezoidal integral of m over r,
             "f_flap_Hz": [lowest n_modes], "f_edge_Hz": [lowest n_modes]}."""
    raise NotImplementedError


def mode_shape_poly(x, phi):
    """ElastoDyn's mode-shape polynomial phi(x) = c2 x^2 + c3 x^3 + ... + c6 x^6,
    x = (r - r_root) / blade length.  Divide phi by its value at the tip (x = 1), then find
    the least-squares c2 .. c6 with c2 + c3 + c4 + c5 + c6 = 1 (substitute c6 = 1 - c2 - c3 -
    c4 - c5 and solve for c2 .. c5).  Returns {"coeffs": [c2, c3, c4, c5, c6]}."""
    raise NotImplementedError
