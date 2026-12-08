# LENR V5 — model scope and evidence discipline

## Implemented

A transparent one-dimensional thick-target integration for beam-driven D-D reactions in a deuterated host. It integrates reaction probability over the projectile slowing-down path. A two-population mixture represents a user-specified fraction of sites with phenomenological screening energy Ue and the remaining bare sites.

For projectile energy E and screening energy Ue, the illustrative cross section is:

sigma(E,Ue) = S0/(E+Ue) * exp[-31.397/sqrt(E+Ue)] barns,

with energies in keV and S0 in keV*barn. Integrated yield per incident D ion:

Y = integral_0^E0 [(D/host) sigma(E,Ue) 1e-24 / S_stop(E)] dE.

The implemented baseline uses constant stopping power. Quantitative work requires material- and energy-dependent stopping data.

The active-site mixture is Y_mix = (1-f)Y(E0,0) + fY(E0,Ue). The active fraction f is an input; the model does not derive defect density, phonon excitation, or active-site lifetime.

## Critical boundaries

- Beam-driven solid-target model, not a thermal <sigma v> model.
- Does not model beam-off fusion, autonomous LENR, or net energy gain.
- E -> E+Ue is phenomenological, not a microscopic derivation for PdD/TiD.
- S0 is held constant; low-energy extrapolation is uncertain.
- Stopping is constant in this baseline; replace with measured S(E).
- D-D branching uses equal-branch approximation for bookkeeping only.
- Predicted product rates must be folded through detector geometry, efficiency, backgrounds, and uncertainty.

## Validation gates

1. Replace constant stopping with tabulated stopping curves for Pd and Ti.
2. Reproduce published beam-driven thick-target yield data and uncertainties.
3. Fit on one subset and predict held-out beam energies/materials.
4. Compare no-screening, uniform-screening, and two-population models using likelihood/AIC/BIC and uncertainty propagation.
5. Add detector forward models for neutron, proton, tritium, and He-3 channels.
6. Treat beam-off / phonon-driven experiments as a separate hypothesis test.

No candidate parameter scan is evidence by itself. Parameters must be identified from independent measurements and tested out of sample.
