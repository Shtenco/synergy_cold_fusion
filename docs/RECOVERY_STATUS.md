# V1–V5 recovery and provenance ledger

Recovery used the accessible conversation context, project summaries, the local V5 archive supplied on 2026-12-05, and Library search results. The original historical archives mentioned in earlier discussions were not present in the accessible file set.

## Evidence classes

- **Recovered source:** original code or document bytes available and copied without reconstructing their contents.
- **Reconstructed record:** archival description based on recorded facts, with missing source explicitly noted.
- **Conditional result:** model output that depends on assumptions not independently validated.
- **Experimental evidence:** external measurement, not interchangeable with a simulation output.

## V1 — early material concept

Project chronology records an early Ni–H/Li reactor concept in September 2025. This is preserved as historical context only. No original V1 source tree, equations file, executable model, or parameter table was recovered.

## V2 — sonoluminescence and bubble dynamics

Project chronology records a September 2025 investigation of sonoluminescence and Rayleigh–Plesset bubble dynamics. Bubble collapse and metal-hydride physics are distinct systems. Rayleigh–Plesset dynamics do not, by themselves, establish nuclear reactions in a solid. No original V2 source package was recovered.

## V3 — solid-state D–D active-site model

Recorded V3 output: x_D = 0.976; d = 0.386; Ue = 1.477 keV; eta = 2.60e-11; reported peak power = 0.234 W/cm^3.

The prior audit noted that V3 used a manually specified threshold function. Thus the apparent impulse advantage was built into assumptions rather than independently predicted from measured dynamics. The original V3 code and complete parameter definitions were not recovered. These values are historical model outputs, not experimental measurements.

## V4 / V4.1 — parameter-space exploration

Recorded V4.1 scan summary: 300,000 parameter combinations evaluated; 8,961 selected candidates; median x_D = 0.904; median defect parameter d = 0.564; median Ue = 1.109 keV; median eta_eff = 4.66e-10; reported median power approximately 0.040 W/cm^3.

The candidate count depends on priors, equations, parameter bounds, and selection filters. It is not a probability that LENR exists and not experimental evidence. The raw scan, source code, and full filter definitions were not recovered.

## V5 — beam-driven thick-target baseline

The exact V5 source package was recovered from LENR_V5_research_increment.zip. Its Python module, tests, model-scope document, CI workflow, and conditional scan outputs are preserved under models/v5/. The 11 included unit tests pass in the current runtime.

V5 calculates integrated D–D reaction probability for an incident deuteron slowing down in a thick target. It uses constant stopping power, a constant low-energy S-factor extrapolation, a phenomenological E -> E + Ue substitution, and a user-specified active fraction. These are explicit limitations, not validated microscopic physics.

## Known historical constants

The 2026-08-29 re-audit record preserves S0_keV_b = 113.57240934059563; V_DD_contact_MeV = 0.4762085912587868; V_DT_contact_MeV = 0.44407649449079944; kT_300K_eV = 0.025851999786435535; gamow_peak_300K_eV = 5.481526701688418; log10_sv_bare_300K_m3_s = -292.7394965119442; approximate reactions per total fusion watt = 1.709557532823e12 s^-1 W^-1; approximate neutrons per total fusion watt = 8.547887664116e11 s^-1 W^-1 under 50/50 D–D branching.

Full-lattice screened room-temperature power estimates in the same record are explicitly marked conditional and unvalidated.

## Needed to restore exact V1–V4

The original archives or repositories containing V1–V4 source trees, notebooks, raw datasets, and parameter manifests must be supplied or made accessible. Until then, these folders are provenance-labelled reconstructions and must not be represented as byte-for-byte originals.