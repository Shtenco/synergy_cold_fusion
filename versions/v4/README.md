# V4.1 — parameter-space map and active-state scan

<badge>Source recovered</badge>

The original V4.1 scan implementation is preserved as `lenr_parameter_map_v4_1.py`. It uses a fixed random seed (`20260808`) and evaluates 300,000 parameter combinations. The script models loading, defect state, detuning/resonance response, an effective screening energy, active-volume fraction, and active-time fraction.

## Recorded full-run result

`RUN_FULL_300K.log` records 300,000 points and 8,961 candidates in the phenomenological 1 mW–10 W/cm³ output window. The historical summary separately records medians x_D=0.904, d=0.564, Ue=1.109 keV, eta_eff=4.66e-10, and approximately 0.040 W/cm³.

The original script can regenerate a sampled 60,000-row scan table and up to 20,000 candidate rows. The full original 300,000-row raw scan was not present in the repository snapshot.

## What V4.1 actually computes

- a phenomenological state gate G from loading, defect state, and resonance response;
- Ue as a floor-to-maximum interpolation driven by G;
- average power scaled by active volume and time fractions;
- a standard-D–D neutron-rate estimate;
- required neutron-branch suppression factors under selected hypothetical neutron limits;
- a break-even ceiling for external input power, not an experimentally measured COP.

## Interpretation

The scan explores a model-defined parameter space. It does not establish that the states exist, that Ue is physically realized, or that the output is nuclear heat. The candidate count is not a confidence level or probability of LENR. Parameters and activation gates require independent identification and held-out validation.

## Reproduction

Install the dependencies in the original project requirements and run the script from a compatible checkout. The code writes results under `results/master/`. The original scan source and run log are preserved here and under `archive/source_repo/`.