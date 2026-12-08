import unittest

from models.unified_v6.beam import BeamTarget, ScreeningMixture, yield_per_incident_ion
from models.unified_v6.tabulated import (
    TabulatedCurve, TabulatedTarget, constant_curve,
    yield_per_incident_ion_tabulated,
)


class TestTabulatedInputs(unittest.TestCase):
    def test_linear_interpolation(self):
        curve = TabulatedCurve(((0.0, 2.0), (1.0, 4.0), (2.0, 8.0)), "test")
        self.assertAlmostEqual(curve.value(0.5), 3.0)
        self.assertAlmostEqual(curve.value(1.5), 6.0)

    def test_rejects_extrapolation(self):
        curve = TabulatedCurve(((0.0, 1.0), (1.0, 1.0)), "test")
        with self.assertRaises(ValueError):
            curve.value(1.01)

    def test_rejects_non_monotonic_energy(self):
        with self.assertRaises(ValueError):
            TabulatedCurve(((0.0, 1.0), (0.5, 1.1), (0.4, 1.2)), "bad")

    def test_rejects_negative_energy(self):
        with self.assertRaises(ValueError):
            TabulatedCurve(((-0.1, 1.0), (1.0, 1.0)), "bad")

    def test_constant_tables_match_v5_baseline(self):
        beam_energy = 1.0
        stopping_value = 1e-15
        s0 = 113.57240934059563
        baseline = yield_per_incident_ion(
            beam_energy, BeamTarget(0.9, stopping_value),
            ScreeningMixture(0.9, 0.01), s_factor_keV_barn=s0, steps=2000,
        )
        target = TabulatedTarget(
            0.9, constant_curve(stopping_value, beam_energy, "stopping")
        )
        s_curve = constant_curve(s0, beam_energy + 0.9, "S-factor")
        tabulated = yield_per_incident_ion_tabulated(
            beam_energy, target, s_curve, ScreeningMixture(0.9, 0.01), steps=2000
        )
        self.assertAlmostEqual(tabulated / baseline, 1.0, places=12)

    def test_linear_scaling_with_deuterium_loading(self):
        beam_energy = 1.0
        stopping = constant_curve(1e-15, beam_energy, "stopping")
        s_curve = constant_curve(113.57240934059563, beam_energy + 0.5, "S-factor")
        screening = ScreeningMixture(0.5, 0.02)
        y1 = yield_per_incident_ion_tabulated(
            beam_energy, TabulatedTarget(0.5, stopping), s_curve, screening, steps=1000
        )
        y2 = yield_per_incident_ion_tabulated(
            beam_energy, TabulatedTarget(1.0, stopping), s_curve, screening, steps=1000
        )
        self.assertAlmostEqual(y2 / y1, 2.0, places=12)

    def test_stopping_curve_must_cover_projectile_range(self):
        stopping = TabulatedCurve(((0.1, 1e-15), (1.0, 1e-15)), "stopping")
        target = TabulatedTarget(0.9, stopping)
        s_curve = constant_curve(113.57, 1.5, "S-factor")
        with self.assertRaises(ValueError):
            yield_per_incident_ion_tabulated(
                1.0, target, s_curve, ScreeningMixture(), steps=1000
            )

    def test_zero_active_fraction_does_not_require_screened_extension(self):
        beam_energy = 1.0
        stopping = constant_curve(1e-15, beam_energy, "stopping")
        s_curve = constant_curve(113.57, beam_energy, "S-factor")
        result = yield_per_incident_ion_tabulated(
            beam_energy, TabulatedTarget(0.9, stopping), s_curve,
            ScreeningMixture(0.9, 0.0), steps=1000
        )
        self.assertGreater(result, 0.0)

    def test_s_factor_must_cover_screened_energy_range(self):
        stopping = constant_curve(1e-15, 1.0, "stopping")
        s_curve = constant_curve(113.57, 1.0, "S-factor")
        with self.assertRaises(ValueError):
            yield_per_incident_ion_tabulated(
                1.0, TabulatedTarget(0.9, stopping), s_curve,
                ScreeningMixture(0.5, 0.01), steps=1000
            )


if __name__ == "__main__":
    unittest.main()
