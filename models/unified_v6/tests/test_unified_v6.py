import math,unittest
from models.unified_v6.common import dd_cross_section_barn,reaction_budget,Q_DD_AVG_J
from models.unified_v6.beam import BeamTarget,ScreeningMixture,yield_per_incident_ion
from models.unified_v6.state_models import simulate_v3,evaluate_v4_point,scan_v4
from models.unified_v6.unified import run_reference_suite
class TestUnifiedV6(unittest.TestCase):
 def test_cross_section(self):self.assertEqual(dd_cross_section_barn(0),0);self.assertGreater(dd_cross_section_barn(10),0)
 def test_budget_closure(self):
  b=reaction_budget(100);self.assertAlmostEqual(b['neutrons_s']+b['protons_s'],100);self.assertAlmostEqual(b['fusion_power_W'],100*Q_DD_AVG_J)
 def test_v5_zero_active_fraction(self):
  t=BeamTarget();a=yield_per_incident_ion(1,t,ScreeningMixture(0,0),steps=1000);b=yield_per_incident_ion(1,t,ScreeningMixture(1.2,0),steps=1000);self.assertAlmostEqual(a,b,delta=max(1e-30,abs(a)*1e-12))
 def test_v5_screening_mixture(self):
  a=yield_per_incident_ion(1,BeamTarget(),ScreeningMixture(0,0),steps=1000);b=yield_per_incident_ion(1,BeamTarget(),ScreeningMixture(.9,.01),steps=1000);self.assertTrue(math.isfinite(b));self.assertGreater(b,a)
 def test_v5_simpson_convergence(self):
  a=yield_per_incident_ion(1,BeamTarget(),ScreeningMixture(.9,.01),steps=1000);b=yield_per_incident_ion(1,BeamTarget(),ScreeningMixture(.9,.01),steps=4000);self.assertLess(abs(a-b)/b,1e-9)
 def test_v3_reproduction(self):
  a=simulate_v3(True);self.assertAlmostEqual(a['peak_time_s'],79.59,places=2);self.assertAlmostEqual(a['peak_power_W_cm3'],.2340360511,places=8);self.assertAlmostEqual(a['integrated_energy_J_m3'],208510.5149,places=2)
 def test_v4_domain(self):
  r=evaluate_v4_point(.9,.4,.02,1.2,1e-6,1e-4);self.assertTrue(0<=r['gate_G']<=1);self.assertGreaterEqual(r['power_W_m3'],0)
 def test_v4_reproducible(self):self.assertEqual(scan_v4(200,17),scan_v4(200,17))
 def test_unified_keeps_regimes_separate(self):
  r=run_reference_suite(1,1e10,1000);self.assertIn('Not directly comparable',r['comparability']);self.assertEqual(r['V5_bare_beam']['engine'],'V5_beam_thick_target')
if __name__=='__main__':unittest.main()
