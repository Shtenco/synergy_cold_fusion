"""ALR low-energy D-D model as specified in Karahadian et al. (2026).

This module is intentionally separate from the historical V5 E -> E+Ue
cross-section convention. Energies are center-of-mass keV. Stopping curves
must therefore be expressed against E_cm and in keV*cm^2/host-atom with
respect to the E_cm coordinate.
"""
from __future__ import annotations

import math

from .beam import simpson_integral
from .common import BARN_CM2, B_GAMOW_DD
from .tabulated import TabulatedCurve, TabulatedTarget


E_GAMOW_DD_KEV = B_GAMOW_DD ** 2


def alr_cross_section_barn(
    e_cm_keV: float,
    ue_keV: float,
    s_factor: TabulatedCurve,
) -> float:
    """ALR Eq. (7): S(E)/sqrt(E(E+Ue))*exp(-sqrt(E_G/(E+Ue)))."""
    if not math.isfinite(e_cm_keV) or e_cm_keV < 0:
        raise ValueError("E_cm must be finite and non-negative")
    if not math.isfinite(ue_keV) or ue_keV < 0:
        raise ValueError("Ue must be finite and non-negative")
    if e_cm_keV == 0:
        return 0.0
    if e_cm_keV > s_factor.maximum_energy_keV or e_cm_keV < s_factor.minimum_energy_keV:
        raise ValueError("S-factor table does not cover requested E_cm")
    s_value = s_factor.value(e_cm_keV)
    denominator = math.sqrt(e_cm_keV * (e_cm_keV + ue_keV))
    exponent = -math.sqrt(E_GAMOW_DD_KEV / (e_cm_keV + ue_keV))
    return s_value / denominator * math.exp(exponent)


def alr_log_enhancement(e_cm_keV: float, ue_keV: float) -> float:
    """Natural log of ALR Eq. (12), numerically stable at very low energies."""
    if not math.isfinite(e_cm_keV) or e_cm_keV <= 0:
        raise ValueError("E_cm must be finite and positive")
    if not math.isfinite(ue_keV) or ue_keV < 0:
        raise ValueError("Ue must be finite and non-negative")
    if ue_keV == 0:
        return 0.0
    return (
        0.5 * math.log(e_cm_keV / (e_cm_keV + ue_keV))
        + math.sqrt(E_GAMOW_DD_KEV / e_cm_keV)
        - math.sqrt(E_GAMOW_DD_KEV / (e_cm_keV + ue_keV))
    )


def alr_enhancement(e_cm_keV: float, ue_keV: float) -> float:
    """ALR Eq. (12); returns +inf only when the mathematical value exceeds float range."""
    log_value = alr_log_enhancement(e_cm_keV, ue_keV)
    if log_value > math.log(float.fromhex("0x1.fffffffffffffp+1023")):
        return math.inf
    return math.exp(log_value)


def alr_thick_target_yield(
    initial_e_cm_keV: float,
    target: TabulatedTarget,
    s_factor: TabulatedCurve,
    ue_keV: float = 0.0,
    *,
    steps: int = 20000,
) -> float:
    """ALR Eq. (9) thick-target yield per incident deuteron.

    With the V5 areal stopping convention, N_D/(dE_cm/dx) becomes
    (D/host)/S_stop_cm. The caller must supply stopping in the E_cm coordinate.
    """
    if not math.isfinite(initial_e_cm_keV) or initial_e_cm_keV <= 0:
        raise ValueError("initial E_cm must be finite and positive")
    if not math.isfinite(ue_keV) or ue_keV < 0:
        raise ValueError("Ue must be finite and non-negative")
    target.validate(initial_e_cm_keV)
    if s_factor.minimum_energy_keV != 0 or s_factor.maximum_energy_keV < initial_e_cm_keV:
        raise ValueError("S-factor table must cover [0, E0_cm]")
    if not isinstance(steps, int) or steps < 100:
        raise ValueError("steps must be integer >= 100")

    def integrand(e_cm: float) -> float:
        sigma_cm2 = alr_cross_section_barn(e_cm, ue_keV, s_factor) * BARN_CM2
        return target.d_per_host * sigma_cm2 / target.stopping.value(e_cm)

    return simpson_integral(integrand, 0.0, initial_e_cm_keV, steps)


def alr_relative_thick_target_yield(
    initial_e_cm_keV: float,
    reference_e_cm_keV: float,
    target: TabulatedTarget,
    s_factor: TabulatedCurve,
    ue_keV: float = 0.0,
    *,
    steps: int = 20000,
) -> float:
    """Numerical Y(E_cm)/Y(E_ref) from ALR Eq. (9)."""
    if not math.isfinite(reference_e_cm_keV) or reference_e_cm_keV <= 0:
        raise ValueError("reference E_cm must be finite and positive")
    numerator = alr_thick_target_yield(
        initial_e_cm_keV, target, s_factor, ue_keV, steps=steps
    )
    denominator = alr_thick_target_yield(
        reference_e_cm_keV, target, s_factor, ue_keV, steps=steps
    )
    if denominator <= 0:
        raise ValueError("reference thick-target yield is zero")
    return numerator / denominator


def two_environment_enhancement(
    e_cm_keV: float,
    surface_fraction: float,
    ue_surface_keV: float,
    ue_bulk_keV: float,
) -> float:
    """Paper Eq. (13): weighted surface/bulk sum of ALR Eq. (12) enhancements."""
    if not math.isfinite(surface_fraction) or not 0 <= surface_fraction <= 1:
        raise ValueError("surface fraction must lie in [0,1]")
    surface = alr_enhancement(e_cm_keV, ue_surface_keV)
    bulk = alr_enhancement(e_cm_keV, ue_bulk_keV)
    return surface_fraction * surface + (1.0 - surface_fraction) * bulk


def effective_screening_sigmoid(
    e_cm_keV: float,
    ue_bulk_keV: float,
    ue_surface_keV: float,
    crossover_keV: float = 0.6,
    width_keV: float = 0.5,
) -> float:
    """Trend-consistent low-energy surface -> high-energy bulk interpolation.

    The paper's printed Eq. (16) has the logistic sign opposite to the prose
    and Fig. 3 trend. This function follows the stated trend: low E -> surface,
    high E -> bulk. See docs/ALR_MODEL_V6_2.md.
    """
    vals = (e_cm_keV, ue_bulk_keV, ue_surface_keV, crossover_keV, width_keV)
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("sigmoid inputs must be finite")
    if e_cm_keV < 0 or ue_bulk_keV < 0 or ue_surface_keV < 0 or width_keV <= 0:
        raise ValueError("invalid sigmoid input domain")
    z = max(-60.0, min(60.0, (e_cm_keV - crossover_keV) / width_keV))
    return ue_bulk_keV + (ue_surface_keV - ue_bulk_keV) / (1.0 + math.exp(z))


def effective_screening_sigmoid_eq16_literal(
    e_cm_keV: float,
    ue_bulk_keV: float,
    ue_surface_keV: float,
    crossover_keV: float = 0.6,
    width_keV: float = 0.5,
) -> float:
    """Literal transcription of printed Eq. (16), retained to expose its sign."""
    vals = (e_cm_keV, ue_bulk_keV, ue_surface_keV, crossover_keV, width_keV)
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("sigmoid inputs must be finite")
    if e_cm_keV < 0 or ue_bulk_keV < 0 or ue_surface_keV < 0 or width_keV <= 0:
        raise ValueError("invalid sigmoid input domain")
    z = max(-60.0, min(60.0, -(e_cm_keV - crossover_keV) / width_keV))
    return ue_bulk_keV + (ue_surface_keV - ue_bulk_keV) / (1.0 + math.exp(z))


def lab_stopping_to_cm_curve(lab_curve: TabulatedCurve) -> TabulatedCurve:
    """Convert equal-mass D-on-D stopping from E_lab to E_cm coordinates.

    E_cm = E_lab/2 and dE_cm/dx = (1/2)dE_lab/dx. Input and output stopping
    values remain in keV*cm^2/host-atom but refer to their respective energy
    coordinates. Do not apply this helper to tables already expressed in E_cm.
    """
    return TabulatedCurve(
        tuple((energy / 2.0, stopping / 2.0) for energy, stopping in lab_curve.points),
        name=f"{lab_curve.name}_cm",
    )
