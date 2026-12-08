import math
import unittest
from lenr_v5.model import (Target, Screening, dd_cross_section_barn,
    thick_target_yield_per_incident_ion, reaction_budget)

class ModelTests(unittest.TestCase):
    def setUp(self):
        self.target = Target(d_per_target_atom=0.9, stopping_keV_cm2_per_target_atom=1e-15)

    def test_zero_energy_cross_section_is_zero(self):
        self.assertEqual(dd_cross_section_barn(0.0, 0.0), 0.0)

    def test_cross_section_finite_and_nonnegative(self):
        for e in (0.001, 0.1, 1.0, 10.0):
            x = dd_cross_section_barn(e, 0.9)
            self.assertTrue(math.isfinite(x) and x >= 0)

    def test_screening_increases_yield_for_positive_ue(self):
        bare = thick_target_yield_per_incident_ion(10, self.target, Screening(0, 1))
        screened = thick_target_yield_per_incident_ion(10, self.target, Screening(1, 1))
        self.assertGreater(screened, bare)

    def test_active_fraction_linear_mixture(self):
        y0 = thick_target_yield_per_incident_ion(10, self.target, Screening(0.8, 0))
        y1 = thick_target_yield_per_incident_ion(10, self.target, Screening(0.8, 1))
        ym = thick_target_yield_per_incident_ion(10, self.target, Screening(0.8, 0.25))
        self.assertAlmostEqual(ym, 0.75*y0 + 0.25*y1, places=12)

    def test_zero_active_fraction_equals_bare(self):
        a = thick_target_yield_per_incident_ion(5, self.target, Screening(2, 0))
        b = thick_target_yield_per_incident_ion(5, self.target, Screening(0, 1))
        self.assertAlmostEqual(a, b, places=15)

    def test_target_deuterium_ratio_scales_linearly(self):
        a = thick_target_yield_per_incident_ion(5, Target(0.5, 1e-15), Screening())
        b = thick_target_yield_per_incident_ion(5, Target(1.0, 1e-15), Screening())
        self.assertAlmostEqual(b, 2*a, places=15)

    def test_stopping_scales_inverse(self):
        a = thick_target_yield_per_incident_ion(5, Target(1, 1e-15), Screening())
        b = thick_target_yield_per_incident_ion(5, Target(1, 2e-15), Screening())
        self.assertAlmostEqual(a, 2*b, places=15)

    def test_branch_budget_conserves_reactions(self):
        r = reaction_budget(1000)
        self.assertEqual(r["neutrons_per_second"] + r["protons_per_second"], 1000)
        self.assertEqual(r["tritium_production_per_second"], 500)
        self.assertEqual(r["helium3_production_per_second"], 500)
        self.assertGreater(r["fusion_power_w"], 0)

    def test_yield_increases_with_beam_energy(self):
        y1 = thick_target_yield_per_incident_ion(2, self.target, Screening(0.5, 0.2))
        y2 = thick_target_yield_per_incident_ion(5, self.target, Screening(0.5, 0.2))
        self.assertGreater(y2, y1)

    def test_simpson_grid_converges(self):
        y5k = thick_target_yield_per_incident_ion(8, self.target, Screening(0.7, 0.3), steps=5000)
        y10k = thick_target_yield_per_incident_ion(8, self.target, Screening(0.7, 0.3), steps=10000)
        self.assertLess(abs(y10k-y5k)/y10k, 1e-5)

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            thick_target_yield_per_incident_ion(-1, self.target, Screening())
        with self.assertRaises(ValueError):
            Screening(0.1, 1.1).validate()

if __name__ == "__main__":
    unittest.main()
