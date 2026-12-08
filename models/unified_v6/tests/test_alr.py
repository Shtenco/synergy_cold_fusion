import math
import unittest

from models.unified_v6.alr import (
    E_GAMOW_DD_KEV, alr_cross_section_barn, alr_enhancement,
    alr_log_enhancement, alr_thick_target_yield,
    effective_screening_sigmoid, effective_screening_sigmoid_eq16_literal,
    lab_stopping_to_cm_curve, two_environment_enhancement,
)
from models.unified_v6.common import dd_cross_section_barn
from models.unified_v6.tabulated import TabulatedCurve, TabulatedTarget, constant_curve


class TestALRModel(unittest.TestCase):
    def setUp(self):
        self.s0 = 113.57240934059563
        self.s_curve = constant_curve(self.s0, 7.0, "S-factor")
        self.stop = constant_curve(1e-15, 7.0, "stopping")
        self.target = TabulatedTarget(0.9, self.stop)

    def test_gamow_energy(self):
        self.assertAlmostEqual(E_GAMOW_DD_KEV, 31.397 ** 2, places=10)

    def test_alr_cross_section_reduces_to_bare_at_zero_ue(self):
        for energy in (0.25, 0.5, 1.0, 2.0, 6.5):
            alr = alr_cross_section_barn(energy, 0.0, self.s_curve)
            bare = dd_cross_section_barn(energy, 0.0, self.s0)
            self.assertAlmostEqual(alr / bare, 1.0, places=12)

    def test_cross_section_ratio_matches_alr_enhancement(self):
        for energy in (0.25, 0.5, 1.0, 2.0, 6.5):
            screened = alr_cross_section_barn(energy, 1.7, self.s_curve)
            bare = alr_cross_section_barn(energy, 0.0, self.s_curve)
            relative_error = abs((screened / bare) / alr_enhancement(energy, 1.7) - 1.0)
            self.assertLess(relative_error, 1e-12)

    def test_no_screening_enhancement_is_one(self):
        for energy in (0.25, 1.0, 6.5):
            self.assertAlmostEqual(alr_enhancement(energy, 0.0), 1.0)

    def test_paper_reference_screening_magnitudes(self):
        self.assertAlmostEqual(alr_enhancement(0.25, 1.7), 1.1492767736e17, delta=1e7)
        self.assertAlmostEqual(alr_enhancement(0.25, 2.2), 1.1588980792e18, delta=1e8)

    def test_two_environment_limits(self):
        e = 0.5
        self.assertAlmostEqual(two_environment_enhancement(e, 1.0, 3.0, 0.8), alr_enhancement(e, 3.0))
        self.assertAlmostEqual(two_environment_enhancement(e, 0.0, 3.0, 0.8), alr_enhancement(e, 0.8))

    def test_sigmoid_matches_paper_text_trend(self):
        low = effective_screening_sigmoid(0.1, 0.8, 3.0)
        high = effective_screening_sigmoid(5.0, 0.8, 3.0)
        self.assertGreater(low, high)
        self.assertGreaterEqual(low, 0.8)
        self.assertLessEqual(low, 3.0)
        self.assertGreaterEqual(high, 0.8)
        self.assertLessEqual(high, 3.0)

    def test_literal_eq16_has_opposite_asymptotes(self):
        low = effective_screening_sigmoid_eq16_literal(0.1, 0.8, 3.0)
        high = effective_screening_sigmoid_eq16_literal(5.0, 0.8, 3.0)
        self.assertLess(low, high)

    def test_thick_target_yield_finite_and_positive(self):
        result = alr_thick_target_yield(1.0, self.target, self.s_curve, 0.9, steps=2000)
        self.assertTrue(math.isfinite(result))
        self.assertGreater(result, 0.0)

    def test_lab_to_cm_stopping_conversion(self):
        lab = TabulatedCurve(((0.0, 2.0), (2.0, 4.0), (4.0, 8.0)), "lab")
        cm = lab_stopping_to_cm_curve(lab)
        self.assertEqual(cm.points, ((0.0, 1.0), (1.0, 2.0), (2.0, 4.0)))

    def test_alr_stopping_table_domain(self):
        short_stop = constant_curve(1e-15, 0.5, "short")
        with self.assertRaises(ValueError):
            alr_thick_target_yield(1.0, TabulatedTarget(0.9, short_stop), self.s_curve, 0.5, steps=1000)


if __name__ == "__main__":
    unittest.main()
