"""Comparative orchestration across non-equivalent V3, V4.1 and V5 engines."""
from .beam import BeamTarget, ScreeningMixture, evaluate_beam
from .state_models import evaluate_v3_branch_a, simulate_v3, evaluate_v4_point
from .alr import alr_enhancement


def run_reference_suite(beam_energy_keV=1.0, incident_ions_s=1e12, steps=4000):
    v3_branch_a = [evaluate_v3_branch_a(eta, 1.7)
                   for eta in (1e-14, 1e-12, 1e-11, 1e-10)]
    v3_pulsed = simulate_v3(True)
    v3_control = simulate_v3(False)
    v4 = evaluate_v4_point(0.90, 0.40, 0.02, 1.20, 1e-6, 1e-4)
    v5_bare = evaluate_beam(beam_energy_keV, incident_ions_s, BeamTarget(),
                            ScreeningMixture(0.0, 0.0), steps)
    v5_screened = evaluate_beam(beam_energy_keV, incident_ions_s, BeamTarget(),
                                ScreeningMixture(0.9, 0.01), steps)
    alr_reference_u = {"Pd": 0.8, "PdD": 1.7, "Ti": 0.3, "TiD": 0.9}
    alr_reference = {
        material: {
            "Ue_keV": ue,
            "Ue_uncertainty_keV": 0.2,
            "E_cm_keV": 0.25,
            "enhancement_central": alr_enhancement(0.25, ue),
            "enhancement_low_Ue": alr_enhancement(0.25, ue - 0.2),
            "enhancement_high_Ue": alr_enhancement(0.25, ue + 0.2),
        }
        for material, ue in alr_reference_u.items()
    }
    strip = lambda item: {k: v for k, v in item.items() if k not in ("series", "series_columns")}
    return {
        "framework": "SYNERGY COLD FUSION Unified Comparative Model V6",
        "architecture": "shared constants/bookkeeping + isolated V3 Branch A/B + V4.1 gate engine + V5 beam-target engine",
        "comparability": "V3/V4 output legacy volumetric power from assumed full-lattice normalization; V5 outputs beam-driven thick-target yield per incident ion. Not directly comparable without common physical normalization and experimental inputs.",
        "V3_branch_A_reference": v3_branch_a,
        "V3_pulsed": strip(v3_pulsed),
        "V3_equal_energy_control": strip(v3_control),
        "V4_reference_point": v4,
        "V5_bare_beam": v5_bare,
        "V5_screened_1pct_sites": v5_screened,
        "ALR_2026_published_Ue_reference_at_0_25keV": alr_reference,
        "validation_gates": [
            "measured S(E) stopping curves for Pd/PdD and Ti/TiD",
            "fit and predict held-out beam energies/materials",
            "propagate parameter and measurement uncertainties",
            "forward-model detector geometry, efficiency and backgrounds",
            "reconcile neutron/proton/tritium/He-3 channels with energy balance",
            "keep beam-off and phonon-driven hypotheses separate from beam-driven yield"
        ],
        "evidence_status": "computational research framework; no claim of autonomous LENR, excess heat, or net energy gain"
    }
