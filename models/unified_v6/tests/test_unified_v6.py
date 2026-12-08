import math
import unittest
from models.unified_v6.common import dd_cross_section_barn, reaction_budget, Q_DD_AVG_J
from models.unified_v6.beam import BeamTarget, ScreeningMixture, yield_per_incident_ion
from models.unified_v6.state_models import (simulate_v3, evaluate_v3_branch_a,
                                             evaluate_v4_point, scan_v4)
from models.unified_v6.unified import run_reference_suite


class TestUnifiedV6(unittest.TestCase):
    def test_cross_section(self):
        self.assertEqual(dd_cross_section_barn(0), 0)
        self.assertGreater(dd_cross_section_barn(10), 0)

    def test_budget_closure(self):
        budget = reaction_budget(100)
        self.assertAlmostEqual(budget["neutrons_s"] + budget["protons_s"], 100)
        self.assertAlmostEqual(budget["fusion_power_W"], 100 * Q_DD_AVG_J)

    def test_v3_branch_a_matches_archived_reference(self):
        result = evaluate_v3_branch_a(1e-12, 1.7)
        self.assertAlmostEqual(result["power_W_cm3"], 0.0519996, places=9)

    def test_v5_zero_active_fraction(self):
        target = BeamTarget()
        bare = yield_per_incident_ion(1, target, ScreeningMixture(0, 0), steps=1000)
        zero = yield_per_incident_ion(1, target, ScreeningMixture(1.2, 0), steps=1000)
        self.assertAlmostEqual(bare, zero, delta=max(1e-30, abs(bare) * 1e-12))

    def test_v5_screening_mixture(self):
        bare = yield_per_incident_ion(1, BeamTarget(), ScreeningMixture(0, 0), steps=1000)
        mixed = yield_per_incident_ion(1, BeamTarget(), ScreeningMixture(0.9, 0.01), steps=1000)
        self.assertTrue(math.isfinite(mixed))
        self.assertGreater(mixed, bare)

    def test_v5_simpson_convergence(self):
        coarse = yield_per_incident_ion(1, BeamTarget(), ScreeningMixture(0.9, 0.01), steps=1000)
        fine = yield_per_incident_ion(1, BeamTarget(), ScreeningMixture(0.9, 0.01), steps=4000)
        self.assertLess(abs(coarse - fine) / fine, 1e-9)

    def test_v3_transient_reproduction(self):
        result = simulate_v3(True)
        self.assertAlmostEqual(result["peak_time_s"], 79.59, places=2)
        self.assertAlmostEqual(result["peak_power_W_cm3"], 0.2340360511, places=8)
        self.assertAlmostEqual(result["integrated_energy_J_m3"], 208510.5149, places=2)

    def test_v4_domain(self):
        result = evaluate_v4_point(0.9, 0.4, 0.02, 1.2, 1e-6, 1e-4)
        self.assertTrue(0 <= result["gate_G"] <= 1)
        self.assertGreaterEqual(result["power_W_m3"], 0)

    def test_v4_reproducible(self):
        self.assertEqual(scan_v4(200, 17), scan_v4(200, 17))

    def test_unified_keeps_regimes_separate(self):
        result = run_reference_suite(1, 1e10, 1000)
        self.assertIn("Not directly comparable", result["comparability"])
        self.assertEqual(result["V5_bare_beam"]["engine"], "V5_beam_thick_target")
        self.assertAlmostEqual(
            result["ALR_2026_published_Ue_reference_at_0_25keV"]["PdD"]["enhancement_central"],
            1.1492767736e17, delta=1e7
        )


if __name__ == "__main__":
    unittest.main()
