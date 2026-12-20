"""
beam_fe.py -- Beam Finite Elements and Tower Modes (M3: the small SG604x turbine).

Your name:

Write the five functions below: the stiffness and mass matrices of a beam element in
plane bending, Euler-Bernoulli (eb_element) and Timoshenko (timoshenko_element); the
assembly of a chain of elements into the beam's matrices (assemble); its natural
frequencies with some degrees of freedom held fixed (natural_modes); and the natural
frequencies of the small SG604x turbine's tower, a tapered beam clamped at its base with the
rotor and nacelle on top (tower_modes).  The rules are in your homework and in the
docstrings.  This file is a module of your package windpower: keep it in your windpower
folder (later assignments use it).  You may use numpy and scipy (scipy.linalg.eigh solves
the generalized eigenproblem).  Keep the function names and arguments exactly as given (the
hidden Gradescope cases pass other numbers).

Degrees of freedom: two per node, the deflection w (m) and the rotation theta (rad), in the
order [w_1, theta_1, w_2, theta_2, ...] from the first node (the base) to the last.
"""

import numpy as np
from scipy.linalg import eigh


def eb_element(EI_Nm2, m_kg_m, L_m):
    """Euler-Bernoulli beam element (Hermite cubic shape functions) of length L:
      K = EI / L^3 [[12, 6L, -12, 6L], [6L, 4L^2, -6L, 2L^2], [-12, -6L, 12, -6L],
                    [6L, 2L^2, -6L, 4L^2]]
      M = m L / 420 [[156, 22L, 54, -13L], [22L, 4L^2, 13L, -3L^2], [54, 13L, 156, -22L],
                     [-13L, -3L^2, -22L, 4L^2]]   (the consistent mass matrix)

    Inputs (from the interface table):
      EI_Nm2 (float, N m^2): bending stiffness EI of the element
      m_kg_m (float, kg/m): mass per unit length m
      L_m (float, m): element length L

    Returns (from the interface table):
      A dict with the keys:
        K (4 x 4 nested list or array, N/m, N, N m): stiffness matrix on the degrees of
            freedom (w_1, theta_1, w_2, theta_2): deflections in m, rotations in rad
        M (4 x 4 nested list or array, kg, kg m, kg m^2): consistent mass matrix on the same
            degrees of freedom"""
    raise NotImplementedError


def timoshenko_element(EI_Nm2, kGA_N, m_kg_m, rhoI_kg_m, L_m):
    """The simple Timoshenko element: w and theta interpolated linearly (they are
    independent: theta is no longer dw/dx), the shear strain gamma = dw/dx - theta taken at
    the element's middle (one-point integration: integrating it exactly makes a slender
    element lock),
      B_s = [-1/L, -1/2, 1/L, -1/2],
      K = EI / L [[0, 0, 0, 0], [0, 1, 0, -1], [0, 0, 0, 0], [0, -1, 0, 1]] + kGA L B_s^T B_s,
      M: m L / 6 [[2, 1], [1, 2]] on (w_1, w_2) and rhoI L / 6 [[2, 1], [1, 2]] on
         (theta_1, theta_2)

    Inputs (from the interface table):
      EI_Nm2 (float, N m^2): bending stiffness EI
      kGA_N (float, N): shear stiffness kappa GA
      m_kg_m (float, kg/m): mass per unit length m
      rhoI_kg_m (float, kg m): rotary inertia per unit length rho I
      L_m (float, m): element length L

    Returns (from the interface table):
      A dict with the keys:
        K (4 x 4 nested list or array, N/m, N, N m): stiffness matrix on (w_1, theta_1, w_2,
            theta_2), bending plus one-point shear
        M (4 x 4 nested list or array, kg, kg m^2): mass matrix: translational and rotary
            parts"""
    raise NotImplementedError


def assemble(K_elements, M_elements):
    """The matrices of a chain of elements (element e from node e to node e + 1):
    add each element's 4x4 K and M into the global matrices at rows and columns 2e .. 2e+3;
    neighboring elements share a node, so their blocks overlap by 2 x 2.

    Inputs (from the interface table):
      K_elements (list of E 4 x 4 matrices): stiffness matrix of each element, element e from
          node e to node e+1
      M_elements (list of E 4 x 4 matrices): mass matrix of each element

    Returns (from the interface table):
      A dict with the keys:
        K (N times N nested list or array): global stiffness matrix, N = 2(E+1)
        M (N times N nested list or array): global mass matrix"""
    raise NotImplementedError


def natural_modes(K, M, fixed_dofs, n_modes):
    """The lowest natural frequencies: remove the rows and columns of the fixed
    degrees of freedom, solve K phi = omega^2 M phi (scipy.linalg.eigh(K, M)), and convert:
    f = omega / (2 pi).

    Inputs (from the interface table):
      K (N times N nested list): global stiffness matrix
      M (N times N nested list): global mass matrix
      fixed_dofs (list of ints): indices of the degrees of freedom held at zero (the supports)
      n_modes (int): how many frequencies to return

    Returns (from the interface table):
      A dict with the keys:
        f_Hz (list of n_modes floats, Hz): lowest natural frequencies, ascending"""
    raise NotImplementedError


def tower_modes(z_m, EI_Nm2, m_kg_m, M_top_kg, J_top_kg_m2, n_per_segment, n_modes):
    """The tower's lowest natural frequencies.  z_m: heights of the stations above
    the base (m); EI_Nm2, m_kg_m: the bending stiffness and mass per length there.  Split
    each interval between stations into n_per_segment equal Euler-Bernoulli elements, each
    with EI and m interpolated linearly at its middle; assemble; add the rotor-nacelle mass
    M_top to the top node's deflection and its rotary inertia J_top to the top node's
    rotation; clamp the base (w = theta = 0).

    Inputs (from the interface table):
      z_m (list of s floats, m): height of each station above the tower base
      EI_Nm2 (list of s floats, N m^2): bending stiffness at each station
      m_kg_m (list of s floats, kg/m): mass per unit length at each station
      M_top_kg (float, kg): mass of the rotor-nacelle assembly on the top node
      J_top_kg_m2 (float, kg m^2): its rotary inertia, on the top node's rotation
      n_per_segment (int): Euler-Bernoulli elements between two stations
      n_modes (int): how many frequencies to return

    Returns (from the interface table):
      A dict with the keys:
        f_Hz (list of n_modes floats, Hz): lowest natural frequencies of the clamped tower
            with its top mass"""
    raise NotImplementedError
