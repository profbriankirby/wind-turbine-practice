"""
support_structure.py -- Tower, Rotor-Nacelle Assembly and Foundation (O3: the small SG604x turbine).

Your name:

Write the six functions below: the 3-D beam element of the tower (frame_element); the
rotor-nacelle assembly as a rigid body on the tower top (rna_rigid_body); the springs of an
embedded footing (footing_springs); the natural modes of the whole support structure
(support_modes); where its first frequency sits relative to the rotor's excitation
(soft_stiff_window); and how much a design parameter moves it (frequency_sensitivity).  The
rules are in your homework and in the docstrings.  This file is a module of your package
windpower: keep it in your windpower folder.  You may use numpy and scipy, and your own code
from beam_fe.py (family M): copy the functions you need into this file, so that Gradescope
finds them.  Keep the function names and arguments exactly as given (the hidden Gradescope
cases pass other numbers).

Axes: x3 up the tower, x1 downwind (fore-aft), x2 to the side (side-side).  Each node has 6
degrees of freedom in the order (u1, u2, u3, th1, th2, th3): displacements (m) and small
rotations about x1, x2, x3 (rad), with th2 = +du1/dx3 and th1 = -du2/dx3 (right-hand rule).
A 12x12 element matrix lists node a's 6 DOFs, then node b's.
"""

import numpy as np
from scipy.linalg import eigh


def frame_element(EA_N, EI_Nm2, GJ_Nm2, m_kg_m, Ip_kg_m, L_m):
    """The Euler-Bernoulli frame element of an axisymmetric section, length L:
      bending in each plane (u1, th2) and (u2, -th1):
          K_b = EI / L^3 [[12, 6L, -12, 6L], [6L, 4L^2, -6L, 2L^2],
                          [-12, -6L, 12, -6L], [6L, 2L^2, -6L, 4L^2]]
          M_b = m L / 420 [[156, 22L, 54, -13L], [22L, 4L^2, 13L, -3L^2],
                           [54, 13L, 156, -22L], [-13L, -3L^2, -22L, 4L^2]]
      axial (u3):    EA / L [[1, -1], [-1, 1]],   m L / 6 [[2, 1], [1, 2]]
      torsion (th3): GJ / L [[1, -1], [-1, 1]],   Ip L / 6 [[2, 1], [1, 2]]
    (m: mass per length, kg/m; Ip: torsional mass moment of inertia per length, kg m).

    Inputs (from the interface table):
      EA_N (float, N): axial stiffness EA
      EI_Nm2 (float, N m^2): bending stiffness EI (the same in both planes)
      GJ_Nm2 (float, N m^2): torsional stiffness GJ
      m_kg_m (float, kg/m): mass per unit length m
      Ip_kg_m (float, kg m): torsional mass moment of inertia per unit length I_p
      L_m (float, m): element length L

    Returns (from the interface table):
      A dict with the keys:
        K (12 x 12 nested list): stiffness matrix on (u_1, u_2, u_3, theta_1, theta_2,
            theta_3) of node 1, then of node 2 (displacements in m, rotations in rad)
        M (12 x 12 nested list): consistent mass matrix on the same degrees of freedom"""
    raise NotImplementedError


def rna_rigid_body(m_kg, c_m, J_c_kgm2):
    """6x6 mass matrix about the tower-top node of the rotor-nacelle assembly (rotor
    locked): mass m, center of mass at c = [c1, c2, c3] (m) from the tower top, inertia tensor
    J_c (3x3, kg m^2) about its center of mass:
        M6 = [[ m I,     -m [c]x            ],
              [ m [c]x,   J_c - m [c]x [c]x ]],     [c]x w = c x w (cross-product matrix)

    Inputs (from the interface table):
      m_kg (float, kg): mass m of the rotor-nacelle assembly
      c_m (list of 3 floats, m): its center of mass [c_1, c_2, c_3] from the tower-top node
      J_c_kgm2 (3 x 3 nested list, kg m^2): its inertia tensor about its center of mass

    Returns (from the interface table):
      A dict with the keys:
        M6 (6 x 6 nested list): rigid-body mass matrix about the tower-top node (kg, kg m, kg
            m^2 blocks)"""
    raise NotImplementedError


def footing_springs(G_Pa, nu, r0_m, h_m):
    """Springs of a rigid circular footing (or pile) of radius r0 embedded to depth h
    in soil of shear modulus G and Poisson's ratio nu (Gazetas 1983; a = h / r0):
        k_x   = 32 (1 - nu) G r0 / (7 - 8 nu) (1 + 0.55 (2 - nu) a)              (N/m)
        k_z   = 4 G r0 / (1 - nu) (1 + 0.6 (1 - nu) a)                           (N/m)
        k_psi = 8 G r0^3 / (3 (1 - nu)) (1 + 1.2 (1 - nu) a + 0.2 (2 - nu) a^3)  (N m/rad)
        k_phi = 16 G r0^3 / 3                                                     (N m/rad)

    Inputs (from the interface table):
      G_Pa (float, Pa): soil shear modulus G
      nu (float): soil Poisson's ratio nu
      r0_m (float, m): footing (or pile) radius r_0
      h_m (float, m): embedment depth h

    Returns (from the interface table):
      A dict with the keys:
        k_x_N_m (float, N/m): lateral spring k_x
        k_z_N_m (float, N/m): vertical spring k_z
        k_psi_Nm_rad (float, N m/rad): rocking spring k_psi
        k_phi_Nm_rad (float, N m/rad): torsional spring k_phi
        K6 (6 x 6 nested list): diag(k_x, k_x, k_z, k_psi, k_psi, k_phi), for support_modes
            (not graded)"""
    raise NotImplementedError


def support_modes(z_m, D_m, t_m, E_Pa, G_Pa, rho_kg_m3, outfitting, M6_top, K6_base,
                  point_masses, n_per_piece, n_modes):
    """Natural modes of the tube from the base (z_m[0]) to the tower top, stations
    (z, outer diameter D, wall t) in m; two stations at the same height are a wall step.
    Cut each piece between stations into n_per_piece equal frame elements, each with the
    tube's section at its middle (D, t interpolated linearly in the piece):
        Di = D - 2t, A = pi/4 (D^2 - Di^2), I = pi/64 (D^4 - Di^4), J = 2 I
        EA = E A, EI = E I, GJ = G J, m = outfitting rho A, Ip = outfitting rho J
    Add M6_top to the top node, each point mass [z, m] to the three displacements of the node
    nearest z, and K6_base to the base node -- or clamp the base when K6_base is None.
    Solve K phi = omega^2 M phi separately for the fore-aft DOFs (u1, th2, u3) and the
    side-side DOFs (u2, th1, th3) of every node (they do not couple here); label each mode by
    its kinetic energy phi_g^T M_gg phi_g: "fore-aft" (u1, th2) or "axial" (u3); "side-side"
    (u2, th1) or "torsion" (th3).

    Inputs (from the interface table):
      z_m (list of s floats, m): height of each station from the base (two equal heights: a
          wall step)
      D_m (list of s floats, m): outer diameter at each station
      t_m (list of s floats, m): wall thickness at each station
      E_Pa (float, Pa): Young's modulus
      G_Pa (float, Pa): shear modulus
      rho_kg_m3 (float, kg/m^3): density of the steel
      outfitting (float): factor on the mass for flanges, platforms and paint
      M6_top (6 x 6 nested list): rigid-body mass matrix of the rotor-nacelle assembly (from
          rna_rigid_body)
      K6_base (6 x 6 nested list or None): foundation springs (from footing_springs); None
          clamps the base
      point_masses (list of [z, m] pairs, m, kg): extra masses (e.g. a transition piece) at
          heights z
      n_per_piece (int): frame elements between two stations
      n_modes (int): how many frequencies to return

    Returns (from the interface table):
      A dict with the keys:
        f_Hz (list of n_modes floats, Hz): lowest frequencies of both planes, ascending
        kind (list of n_modes str): label of each: fore-aft, axial, side-side or torsion
        f_fore_aft_Hz (float, Hz): lowest fore-aft bending frequency
        f_side_side_Hz (float, Hz): lowest side-side bending frequency
        mass_kg (float, kg): mass of the tube (with the outfitting factor)"""
    raise NotImplementedError


def soft_stiff_window(f1_Hz, n_min_rpm, n_max_rpm, n_blades, margin):
    """The rotor's 1P band n / 60 (Hz) for n from n_min to n_max (rpm) and the
    blade-passing band N times that.  regime: "in 1P band" or "in NP band" when f1 lies in a
    band (check 1P first), else "soft-soft" (below 1P), "soft-stiff" (between) or
    "stiff-stiff" (above NP).  Clearance to a band [lo, hi]: f1 / hi - 1 above it, 1 - f1 / lo
    below it, -min(f1 / lo - 1, 1 - f1 / hi) inside; clearance = the smaller of the two bands'.

    Inputs (from the interface table):
      f1_Hz (float, Hz): first tower frequency
      n_min_rpm (float, rpm): lowest operating rotor speed
      n_max_rpm (float, rpm): highest operating rotor speed
      n_blades (int): number of blades N
      margin (float): required relative clearance to both bands (e.g. 0.1)

    Returns (from the interface table):
      A dict with the keys:
        f_1P_Hz (list of 2 floats, Hz): 1P band [lo, hi]
        f_NP_Hz (list of 2 floats, Hz): blade-passing (NP) band [lo, hi]
        regime (str): "soft-soft", "soft-stiff", "stiff-stiff", "in 1P band" or "in NP band"
        clearance (float): relative clearance to the nearer band (negative inside a band)
        ok (bool): clearance ge margin"""
    raise NotImplementedError


def frequency_sensitivity(case, parameter, rel_step):
    """Elasticity S = [f(p (1 + h)) - f(p (1 - h))] / (2 h f(p)) of the first
    fore-aft and side-side frequencies (support_modes with n_modes = 4) to one parameter p,
    h = rel_step.  case = {"tower": {"z_m", "D_m", "t_m", "E_Pa", "G_Pa", "rho_kg_m3",
    "outfitting"}, "rna": {"m_kg", "c_m", "J_c_kgm2"}, "soil": {"G_Pa", "nu", "r0_m", "h_m"} or
    None (clamped), "point_masses": [[z, m], ...], "n_per_piece": n}.  parameter:
      "wall_thickness"     every t times the factor
      "tower_diameter"     every D times the factor (t kept)
      "rna_mass"           the RNA's m times the factor (c and J_c kept)
      "soil_shear_modulus" the soil's G times the factor
      "steel_modulus"      the steel's E and G times the factor
    Build M6_top with your rna_rigid_body and K6_base with your footing_springs.

    Inputs (from the interface table):
      case (dict): the support structure
        case["tower"] (dict): z_m, D_m, t_m, E_Pa, G_Pa, rho_kg_m3, outfitting (as in
            support_modes)
        case["rna"] (dict): m_kg, c_m, J_c_kgm2 (as in rna_rigid_body)
        case["soil"] (dict or None): G_Pa, nu, r0_m, h_m (as in footing_springs); None:
            clamped base
        case["point_masses"] (list of [z, m] pairs, m, kg): extra masses
        case["n_per_piece"] (int): frame elements between two stations
      parameter (str): "wall_thickness", "tower_diameter", "rna_mass", "soil_shear_modulus" or
          "steel_modulus"
      rel_step (float): relative step h of the central difference

    Returns (from the interface table):
      A dict with the keys:
        S_fore_aft (float): elasticity of the first fore-aft frequency: % change per % change
            of the parameter
        S_side_side (float): elasticity of the first side-side frequency
        f0_Hz (list of 2 floats, Hz): the two frequencies at the unchanged parameter (not
            graded)"""
    raise NotImplementedError
