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
    Returns {"K": 12x12 list of lists, "M": 12x12 list of lists}."""
    raise NotImplementedError


def rna_rigid_body(m_kg, c_m, J_c_kgm2):
    """6x6 mass matrix about the tower-top node of the rotor-nacelle assembly (rotor
    locked): mass m, center of mass at c = [c1, c2, c3] (m) from the tower top, inertia tensor
    J_c (3x3, kg m^2) about its center of mass:
        M6 = [[ m I,     -m [c]x            ],
              [ m [c]x,   J_c - m [c]x [c]x ]],     [c]x w = c x w (cross-product matrix)
    Returns {"M6": 6x6 list of lists}."""
    raise NotImplementedError


def footing_springs(G_Pa, nu, r0_m, h_m):
    """Springs of a rigid circular footing (or pile) of radius r0 embedded to depth h
    in soil of shear modulus G and Poisson's ratio nu (Gazetas 1983; a = h / r0):
        k_x   = 32 (1 - nu) G r0 / (7 - 8 nu) (1 + 0.55 (2 - nu) a)              (N/m)
        k_z   = 4 G r0 / (1 - nu) (1 + 0.6 (1 - nu) a)                           (N/m)
        k_psi = 8 G r0^3 / (3 (1 - nu)) (1 + 1.2 (1 - nu) a + 0.2 (2 - nu) a^3)  (N m/rad)
        k_phi = 16 G r0^3 / 3                                                     (N m/rad)
    Returns {"k_x_N_m", "k_z_N_m", "k_psi_Nm_rad", "k_phi_Nm_rad",
             "K6": diag(k_x, k_x, k_z, k_psi, k_psi, k_phi) as a 6x6 list of lists}."""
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
    Returns {"f_Hz": the lowest n_modes of both sets, ascending (Hz), "kind": their labels,
             "f_fore_aft_Hz": the lowest fore-aft mode, "f_side_side_Hz": the lowest side-side
             mode, "mass_kg": the tube's mass, sum of m L}."""
    raise NotImplementedError


def soft_stiff_window(f1_Hz, n_min_rpm, n_max_rpm, n_blades, margin):
    """The rotor's 1P band n / 60 (Hz) for n from n_min to n_max (rpm) and the
    blade-passing band N times that.  regime: "in 1P band" or "in NP band" when f1 lies in a
    band (check 1P first), else "soft-soft" (below 1P), "soft-stiff" (between) or
    "stiff-stiff" (above NP).  Clearance to a band [lo, hi]: f1 / hi - 1 above it, 1 - f1 / lo
    below it, -min(f1 / lo - 1, 1 - f1 / hi) inside; clearance = the smaller of the two bands'.
    Returns {"f_1P_Hz": [lo, hi], "f_NP_Hz": [lo, hi], "regime": text, "clearance": number,
             "ok": clearance >= margin}."""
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
    Returns {"S_fore_aft", "S_side_side", "f0_Hz": [f_fore_aft, f_side_side] at p}."""
    raise NotImplementedError
