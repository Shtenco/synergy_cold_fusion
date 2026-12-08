# V1–V5 recovery and provenance ledger

Recovery sources: the original private repository `Shtenco/synergy_cold_nuclear`, its main-branch tree and archived V3/V4.1 source files, the local V5 archive supplied on 2026-12-05, and available project records. Exact originals and reconstructed notes are separated below.

## Evidence classes

- **Recovered source:** original code/document bytes copied from the source repository or supplied archive.
- **Reconstructed record:** archival description based on recorded facts where original source is missing.
- **Conditional result:** model output depending on assumptions not independently validated.
- **Experimental evidence:** external measurement, not interchangeable with a simulation output.

## V1 — early material concept

Project chronology records an early Ni–H/Li reactor concept in September 2025. No original V1 source tree, equations file, executable model, or parameter table was found in the source repository or accessible files. The folder is a historical reconstruction only.

## V2 — sonoluminescence and bubble dynamics

Project chronology records a September 2025 investigation of sonoluminescence and Rayleigh–Plesset bubble dynamics. Bubble collapse and metal-hydride physics are distinct systems. No original V2 simulation package was found. The folder is a historical reconstruction only.

## V3 — two-branch solid-state D–D model

**Original source recovered:** `versions/v3/lenr_two_branch_model_v3_fixed.py` and `versions/v3/dd_solid_state_fusion_model.py`, copied from `Shtenco/synergy_cold_nuclear/legacy/2026-08-08/`.

The model includes Branch A active-fraction scaling and Branch B time-dependent loading/defect/drive gates. The archived Branch B pulsed run records 0.234036 W/cm³ peak power, Ue=1.47704 keV, eta=2.59947e-11, x_D=0.975815, and d=0.385739. The equal-energy continuous control is near zero in this particular phenomenological model.

The activation gates and screening law are assumptions, not independently validated microscopic physics. The result is a model output, not an experimental measurement. Branch A/B outputs are preserved in CSV files.

## V4.1 — parameter-space exploration

**Original scan source recovered:** `versions/v4/lenr_parameter_map_v4_1.py`, copied from `Shtenco/synergy_cold_nuclear/legacy/2026-08-08/`.

The script uses a fixed seed (20260808) and a 300,000-point scan. The archived run log reports 8,961 candidates in the model-defined 1 mW–10 W/cm³ window. The historical summary records medians x_D=0.904, d=0.564, Ue=1.109 keV, eta_eff=4.66e-10, and power near 0.040 W/cm³. The original raw full scan was not in the repository snapshot; the script writes a sampled 60,000-row table and up to 20,000 candidates.

The scan is conditional on its phenomenological equations, priors, and filters. Candidate count is not evidence or a probability that LENR exists.

## V5 — beam-driven thick-target baseline

The V5 source package was recovered from `LENR_V5_research_increment.zip`. Its Python module, tests, model-scope document, CI workflow, and conditional scan outputs are preserved under `models/v5/`. The 11 included unit tests pass locally; the repository-level GitHub Actions workflow also completed successfully.

V5 calculates integrated D–D reaction probability for an incident deuteron slowing down in a thick target. It uses constant stopping power, a constant low-energy S-factor extrapolation, a phenomenological E -> E + Ue substitution, and a user-specified active fraction. These are explicit limitations, not validated microscopic physics.

## Known historical constants

The 2026-08-29 re-audit record preserves S0_keV_b = 113.57240934059563; V_DD_contact_MeV = 0.4762085912587868; V_DT_contact_MeV = 0.44407649449079944; kT_300K_eV = 0.025851999786435535; gamow_peak_300K_eV = 5.481526701688418; log10_sv_bare_300K_m3_s = -292.7394965119442; approximate reactions per total fusion watt = 1.709557532823e12 s^-1 W^-1; approximate neutrons per total fusion watt = 8.547887664116e11 s^-1 W^-1 under 50/50 D–D branching.

Full-lattice screened room-temperature power estimates are explicitly conditional and unvalidated extrapolations.

## Remaining recovery gap

V1 and V2 original source packages were not found. Their current folders are historical reconstructions, not original code. To recover them exactly, their original archives, notebooks, or historical repository references are still required.