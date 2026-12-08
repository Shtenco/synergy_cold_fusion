"""Comparative orchestration across non-equivalent V3, V4.1 and V5 engines."""
from .beam import BeamTarget,ScreeningMixture,evaluate_beam
from .state_models import simulate_v3,evaluate_v4_point
def run_reference_suite(beam_energy_keV=1.0,incident_ions_s=1e12,steps=4000):
    v3p=simulate_v3(True);v3c=simulate_v3(False)
    v4=evaluate_v4_point(.90,.40,.02,1.20,1e-6,1e-4)
    v5b=evaluate_beam(beam_energy_keV,incident_ions_s,BeamTarget(),ScreeningMixture(0.,0.),steps)
    v5s=evaluate_beam(beam_energy_keV,incident_ions_s,BeamTarget(),ScreeningMixture(.9,.01),steps)
    strip=lambda x:{k:v for k,v in x.items() if k not in ('series','series_columns')}
    return {"framework":"SYNERGY COLD FUSION Unified Comparative Model V6","architecture":"shared constants/bookkeeping + isolated V3 state engine + isolated V4.1 gate engine + V5 beam-target engine","comparability":"V3/V4 output legacy volumetric power from assumed full-lattice normalization; V5 outputs beam-driven thick-target yield per incident ion. Not directly comparable without common physical normalization and experimental inputs.","V3_pulsed":strip(v3p),"V3_equal_energy_control":strip(v3c),"V4_reference_point":v4,"V5_bare_beam":v5b,"V5_screened_1pct_sites":v5s,"validation_gates":["measured S(E) stopping curves for Pd/PdD and Ti/TiD","fit and predict held-out beam energies/materials","propagate parameter and measurement uncertainties","forward-model detector geometry, efficiency and backgrounds","reconcile neutron/proton/tritium/He-3 channels with energy balance","keep beam-off and phonon-driven hypotheses separate from beam-driven yield"],"evidence_status":"computational research framework; no claim of autonomous LENR, excess heat, or net energy gain"}
