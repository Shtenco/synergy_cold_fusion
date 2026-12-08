# V3 — solid-state D–D active-site model (partial reconstruction)

V3 represented the hypothesis that a heterogeneous deuterated solid contains a small population of transient active sites. A threshold function was used to represent activation. The prior audit records that this threshold was manually specified, so the model did not independently derive the impulse advantage.

## Preserved reported parameter set

| Parameter | Recorded value | Interpretation |
|---|---:|---|
| x_D | 0.976 | Deuterium loading parameter |
| d | 0.386 | Defect parameter; exact normalization unavailable |
| Ue | 1.477 keV | Effective screening parameter in the model |
| eta | 2.60e-11 | Active-site fraction |
| P_peak | 0.234 W/cm³ | Reported model output |

These are historical model outputs, not experimental measurements. The original definitions, threshold function, integration scheme, and uncertainty treatment were not recovered.

## Critical audit note

The active-site fraction and activation threshold were inputs/assumptions. They must not be described as experimentally measured defect fractions or as a derived physical mechanism. A future implementation must derive or fit the activation law against independent data and predict held-out observations.