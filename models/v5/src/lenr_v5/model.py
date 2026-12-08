"""LENR V5: transparent beam-driven D-D thick-target screening model.

This is a conditional phenomenological model, not a prediction of autonomous
cold fusion or net energy gain. Energies are keV; cross sections are barns.
Only the beam-driven solid-target branch is implemented here.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import json
import math

B_GAMOW_DD = 31.397
BARN_CM2 = 1.0e-24
MEV_TO_J = 1.602176634e-13
Q_DD_HE3_N_MEV = 3.2689
Q_DD_T_P_MEV = 4.0330


@dataclass(frozen=True)
class Target:
    """Target composition and stopping model.

    d_per_target_atom: D atoms per host target atom (e.g. D/Pd).
    stopping_keV_cm2_per_target_atom: effective electronic+nuclear stopping
      cross section, keV cm^2 per host atom. Constant stopping is a transparent
      baseline; replace with measured/tabulated S(E) for quantitative work.
    """
    d_per_target_atom: float = 0.90
    stopping_keV_cm2_per_target_atom: float = 1.0e-15

    def validate(self) -> None:
        if not (self.d_per_target_atom >= 0 and math.isfinite(self.d_per_target_atom)):
            raise ValueError("D/host ratio must be finite and non-negative")
        if not (self.stopping_keV_cm2_per_target_atom > 0 and math.isfinite(self.stopping_keV_cm2_per_target_atom)):
            raise ValueError("stopping must be finite and positive")


@dataclass(frozen=True)
class Screening:
    """Screening energy in keV; active_fraction mixes screened/unscreened sites."""
    ue_keV: float = 0.0
    active_fraction: float = 1.0

    def validate(self) -> None:
        if not (self.ue_keV >= 0 and math.isfinite(self.ue_keV)):
            raise ValueError("Ue must be finite and non-negative")
        if not (0 <= self.active_fraction <= 1 and math.isfinite(self.active_fraction)):
            raise ValueError("active_fraction must lie in [0, 1]")


def dd_cross_section_barn(energy_keV: float, ue_keV: float = 0.0,
                          s_factor_keV_barn: float = 113.57240934059563) -> float:
    """Bare Gamow/S-factor approximation with phenomenological E -> E+Ue.

    This is deliberately explicit and should not be mistaken for a validated
    microscopic screening law. The low-energy S-factor is held constant.
    """
    if (not math.isfinite(energy_keV) or not math.isfinite(ue_keV)
            or not math.isfinite(s_factor_keV_barn)
            or energy_keV < 0 or ue_keV < 0 or s_factor_keV_barn < 0):
        raise ValueError("energy, Ue and S-factor must be finite and non-negative")
    e_eff = energy_keV + ue_keV
    if e_eff == 0 or s_factor_keV_barn == 0:
        return 0.0
    return (s_factor_keV_barn / e_eff) * math.exp(-B_GAMOW_DD / math.sqrt(e_eff))


def _simpson(f, a: float, b: float, n: int) -> float:
    if n < 2:
        raise ValueError("n must be >= 2")
    if n % 2:
        n += 1
    h = (b - a) / n
    total = f(a) + f(b)
    total += 4.0 * sum(f(a + i*h) for i in range(1, n, 2))
    total += 2.0 * sum(f(a + i*h) for i in range(2, n, 2))
    return total * h / 3.0


def thick_target_yield_per_incident_ion(
    beam_energy_keV: float,
    target: Target,
    screening: Screening,
    *, s_factor_keV_barn: float = 113.57240934059563,
    steps: int = 20000,
) -> float:
    """Integrated D-D reaction probability per incident beam deuteron.

    dY/dE = (D/host) * sigma(E) / stopping(E), with sigma converted to cm².
    The target is treated as thick enough to stop the projectile. A fraction
    f of sites has Ue; the remainder is unscreened. This is a beam-target
    yield, not a thermal <sigma v> calculation.
    """
    target.validate()
    screening.validate()
    if not (beam_energy_keV > 0 and math.isfinite(beam_energy_keV)):
        raise ValueError("beam energy must be finite and positive")
    if not isinstance(steps, int) or steps < 100:
        raise ValueError("steps must be an integer >= 100")

    def integrand(e: float, ue: float) -> float:
        return (target.d_per_target_atom *
                dd_cross_section_barn(e, ue, s_factor_keV_barn) * BARN_CM2 /
                target.stopping_keV_cm2_per_target_atom)

    y_bare = _simpson(lambda e: integrand(e, 0.0), 0.0, beam_energy_keV, steps)
    y_screened = _simpson(lambda e: integrand(e, screening.ue_keV), 0.0, beam_energy_keV, steps)
    f = screening.active_fraction
    return (1.0 - f) * y_bare + f * y_screened


def reaction_budget(reactions_per_second: float) -> dict[str, float]:
    """D-D product and energy budget for equal-branching approximation."""
    if reactions_per_second < 0 or not math.isfinite(reactions_per_second):
        raise ValueError("reaction rate must be finite and non-negative")
    b_n = b_p = 0.5
    neutron_rate = b_n * reactions_per_second
    proton_rate = b_p * reactions_per_second
    energy_w = reactions_per_second * 0.5 * (Q_DD_HE3_N_MEV + Q_DD_T_P_MEV) * MEV_TO_J
    return {
        "reactions_per_second": reactions_per_second,
        "neutrons_per_second": neutron_rate,
        "tritium_production_per_second": b_p * reactions_per_second,
        "helium3_production_per_second": b_n * reactions_per_second,
        "protons_per_second": proton_rate,
        "fusion_power_w": energy_w,
    }


def evaluate(beam_energy_keV: float, target: Target, screening: Screening,
             incident_ions_per_second: float = 1.0e12) -> dict:
    if incident_ions_per_second < 0 or not math.isfinite(incident_ions_per_second):
        raise ValueError("incident ion rate must be finite and non-negative")
    y = thick_target_yield_per_incident_ion(beam_energy_keV, target, screening)
    reactions_s = y * incident_ions_per_second
    return {
        "scope": "beam-driven thick-target D-D; not autonomous LENR",
        "beam_energy_keV": beam_energy_keV,
        "target": asdict(target),
        "screening": asdict(screening),
        "incident_ions_per_second": incident_ions_per_second,
        "yield_per_incident_ion": y,
        "reaction_budget": reaction_budget(reactions_s),
        "limitations": [
            "constant stopping power is a baseline placeholder; use measured S(E)",
            "constant low-energy S-factor is an extrapolation",
            "E_eff=E+Ue is phenomenological, not a microscopic solid-state model",
            "active_fraction is an input, not predicted by this model",
            "no heat calorimetry, detector response, geometry, or background model",
            "no inference about beam-off fusion or net energy gain",
        ],
    }


if __name__ == "__main__":
    result = evaluate(1.0, Target(), Screening(ue_keV=0.9, active_fraction=0.01))
    print(json.dumps(result, indent=2))
