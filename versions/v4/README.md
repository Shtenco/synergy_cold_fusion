# V4 / V4.1 — parameter-space exploration (partial reconstruction)

V4.1 extended the active-site hypothesis into a large parameter scan. The available project record reports 300,000 combinations and 8,961 candidates selected by the then-current filters.

## Preserved summary statistics

| Metric | Recorded value |
|---|---:|
| Evaluated combinations | 300,000 |
| Selected candidates | 8,961 |
| Median x_D | 0.904 |
| Median defect parameter d | 0.564 |
| Median Ue | 1.109 keV |
| Median eta_eff | 4.66e-10 |
| Reported median power | ~0.040 W/cm³ |

## Interpretation

The candidate count is a property of the selected priors, model equations, parameter bounds, and filters. It is not a statistical confidence level and does not establish that any candidate state exists in a physical sample. The raw scan, random seed, source code, and full filtering rules were not recovered.

## Required V4 reproduction gate

- Recover parameter priors and all constraints.
- Recover the exact equations and units.
- Recover random seed and scan implementation.
- Re-run the complete scan from a clean environment.
- Publish all candidates, rejected points, and sensitivity analysis.
- Test identifiability and out-of-sample prediction before interpreting candidates physically.