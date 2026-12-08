"""Data-driven beam-yield integration using tabulated stopping and S-factor curves.

No material data are bundled here: callers must provide sourced tables with
units and uncertainty provenance. Piecewise-linear interpolation is used only
inside the tabulated domain; extrapolation is deliberately rejected.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable

from .beam import ScreeningMixture, simpson_integral
from .common import BARN_CM2, B_GAMOW_DD


@dataclass(frozen=True)
class TabulatedCurve:
    """Piecewise-linear curve represented by (energy_keV, value) pairs."""
    points: tuple[tuple[float, float], ...]
    name: str = "curve"

    def __post_init__(self):
        if len(self.points) < 2:
            raise ValueError(f"{self.name}: at least two points are required")
        previous = -math.inf
        for energy, value in self.points:
            if not math.isfinite(energy) or not math.isfinite(value):
                raise ValueError(f"{self.name}: points must be finite")
            if energy < 0:
                raise ValueError(f"{self.name}: energies must be non-negative")
            if energy <= previous:
                raise ValueError(f"{self.name}: energies must be strictly increasing")
            if value < 0:
                raise ValueError(f"{self.name}: values must be non-negative")
            previous = energy

    @property
    def minimum_energy_keV(self) -> float:
        return self.points[0][0]

    @property
    def maximum_energy_keV(self) -> float:
        return self.points[-1][0]

    def value(self, energy_keV: float) -> float:
        if not math.isfinite(energy_keV):
            raise ValueError(f"{self.name}: requested energy must be finite")
        if energy_keV < self.minimum_energy_keV or energy_keV > self.maximum_energy_keV:
            raise ValueError(
                f"{self.name}: {energy_keV:g} keV outside tabulated range "
                f"[{self.minimum_energy_keV:g}, {self.maximum_energy_keV:g}] keV"
            )
        points = self.points
        lo, hi = 0, len(points) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if points[mid][0] <= energy_keV:
                lo = mid
            else:
                hi = mid
        e0, v0 = points[lo]
        e1, v1 = points[hi]
        if energy_keV == e0:
            return v0
        if energy_keV == e1:
            return v1
        fraction = (energy_keV - e0) / (e1 - e0)
        return v0 + fraction * (v1 - v0)


@dataclass(frozen=True)
class TabulatedTarget:
    d_per_host: float
    stopping: TabulatedCurve

    def validate(self, beam_energy_keV: float) -> None:
        if not math.isfinite(self.d_per_host) or self.d_per_host < 0:
            raise ValueError("D/host must be finite and non-negative")
        if self.stopping.minimum_energy_keV != 0 or self.stopping.maximum_energy_keV < beam_energy_keV:
            raise ValueError("stopping curve must start at 0 and cover the complete projectile range [0, E0]")
        if any(value <= 0 for _, value in self.stopping.points):
            raise ValueError("stopping values must be strictly positive")


def _sigma_barn(energy_keV: float, ue_keV: float, s_factor: TabulatedCurve) -> float:
    effective_energy = energy_keV + ue_keV
    if effective_energy <= 0:
        return 0.0
    s_value = s_factor.value(effective_energy)
    return s_value / effective_energy * math.exp(-B_GAMOW_DD / math.sqrt(effective_energy))


def yield_per_incident_ion_tabulated(
    beam_energy_keV: float,
    target: TabulatedTarget,
    s_factor: TabulatedCurve,
    screening: ScreeningMixture,
    *,
    steps: int = 20000,
) -> float:
    """Thick-target yield per incident deuteron with measured/tabulated inputs.

    S(E) is sampled at E+Ue under the same phenomenological effective-energy
    convention as the baseline V5 model. Stopping is sampled at projectile E.
    This convention is explicit, not a microscopic screening derivation.
    """
    if not math.isfinite(beam_energy_keV) or beam_energy_keV <= 0:
        raise ValueError("beam energy must be finite and positive")
    target.validate(beam_energy_keV)
    screening.validate()
    if s_factor.minimum_energy_keV != 0:
        raise ValueError("S-factor curve must start at zero energy")
    required_s_max = beam_energy_keV + (screening.ue_keV if screening.active_fraction > 0 else 0.0)
    if s_factor.maximum_energy_keV < required_s_max:
        raise ValueError("S-factor curve must cover [0, E0 + Ue]")
    if not isinstance(steps, int) or steps < 100:
        raise ValueError("steps must be integer >= 100")

    def integrate(ue: float) -> float:
        def integrand(energy: float) -> float:
            sigma_cm2 = _sigma_barn(energy, ue, s_factor) * BARN_CM2
            return target.d_per_host * sigma_cm2 / target.stopping.value(energy)
        return simpson_integral(integrand, 0.0, beam_energy_keV, steps)

    fraction = screening.active_fraction
    bare = integrate(0.0)
    if fraction == 0.0 or screening.ue_keV == 0.0:
        return bare
    screened = integrate(screening.ue_keV)
    return (1.0 - fraction) * bare + fraction * screened


def constant_curve(value: float, maximum_energy_keV: float, name: str = "constant") -> TabulatedCurve:
    """Convenience helper for controlled equivalence tests, not real material data."""
    if not math.isfinite(value) or value < 0:
        raise ValueError("constant value must be finite and non-negative")
    if not math.isfinite(maximum_energy_keV) or maximum_energy_keV <= 0:
        raise ValueError("maximum energy must be finite and positive")
    return TabulatedCurve(((0.0, value), (maximum_energy_keV, value)), name)
