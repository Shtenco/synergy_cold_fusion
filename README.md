# SYNERGY COLD FUSION

**A computational research programme at the frontier of nuclear physics, condensed-matter physics, and driven non-equilibrium materials.**

> Matter is not merely a passive container for atoms. It is a dynamic environment of electrons, lattice vibrations, defects, interfaces, isotope transport, and transient local states. Understanding how these coupled degrees of freedom influence nuclear reaction probabilities is a serious scientific problem — one that deserves bold hypotheses and uncompromising tests.

**SYNERGY COLD FUSION** is an open computational laboratory for that problem. The long-term vision is to connect microscopic material state, measurable nuclear products, and macroscopic energy accounting in one reproducible framework.

This repository does **not** claim that autonomous cold fusion or net-energy gain has been demonstrated. It records the evolution of our hypotheses and models, distinguishes recovered source from historical reconstruction, and makes assumptions visible rather than hiding them behind impressive outputs.

## The research vision

Imagine a deuterated metal as a heterogeneous physical system: deuterium diffuses through interstitial sites and defect traps; grain boundaries and interfaces create local environments unlike the bulk; electrons screen Coulomb interactions; phonons and external pulses perturb the lattice; and the material may pass through short-lived, non-equilibrium configurations.

The research question is precise: **can any independently measurable material state produce a reproducible change in low-energy D–D reaction yield, and can that change be predicted before the experiment?**

## Research tracks

- **Deuterated solids:** PdD, TiD, hydrogen/deuterium loading, diffusion, trapping, and material heterogeneity.
- **Low-energy D–D reactions:** screening hypotheses, stopping profiles, thick-target integration, and reaction-product accounting.
- **Active-site hypotheses:** defects, interfaces, local isotope concentration, and finite lifetimes of transient states.
- **Driven matter:** pulsed electrical, acoustic, and phonon excitation as possible ways to alter material state — not as assumed sources of nuclear energy.
- **Sonoluminescence:** bubble dynamics and Rayleigh–Plesset collapse as a separate study of localized energy concentration. This analogy is not evidence of fusion in metals.
- **Nuclear diagnostics:** neutrons, protons, tritium, and helium-3 as independently testable products of the standard D–D branches.

## Version lineage and recovery status

| Version | Main direction | Recovery status |
|---|---|---|
| V1 | Early Ni–H/Li and hydrogen-loaded-material concept (2025) | Historical reconstruction; original source not located |
| V2 | Sonoluminescence, Rayleigh–Plesset dynamics, transient local states | Historical reconstruction; original source not located |
| V3 | Two-branch solid-state D–D active-site model | Original source recovered; conditional model outputs preserved |
| V4.1 | 300,000-point parameter-space scan | Original scan code and run log recovered; full raw scan absent |
| V5 | Beam-driven D–D thick-target yield | Python source, tests, docs, and conditional outputs recovered |

V1–V2 are not represented as byte-for-byte originals. See docs/RECOVERY_STATUS.md, versions/, and archive/source_repo/ for the preserved source artifacts copied from the original private research repository.

## Scientific integrity rules

1. Beam-driven fusion, pulse/phonon-driven hypotheses, and beam-off operation are separate regimes.
2. A screening parameter inferred under an external ion beam is not automatically transferable to a thermal D–D ensemble.
3. Pointwise cross-section ratios are not thick-target yields; integrate over the projectile energy-loss path.
4. Every claimed reaction rate must be reconciled with nuclear products, detector geometry, efficiency, backgrounds, and uncertainty.
5. Parameter scans generate candidates, not evidence. Require identifiability and held-out predictive tests.
6. No autonomous LENR, excess heat, COP greater than one, or net-energy claim without independent reproducibility and complete energy accounting.

## Start here: V5

```bash
cd models/v5
python -m pip install -e .
python -m unittest discover -s tests -v
python -m lenr_v5.model
```

V5 is a transparent beam-driven thick-target computational prototype, not a microscopic theory of solid-state screening and not a model of autonomous cold fusion. Its assumptions and validation gates are in models/v5/docs/MODEL_SCOPE.md.

## Roadmap

- Replace constant stopping power with material- and energy-dependent curves for Pd/PdD and Ti/TiD.
- Reproduce published beam-driven datasets with target depth, beam-energy distribution, and uncertainty.
- Compare bare, uniform-screening, and heterogeneous-site models on identical data.
- Fit one subset and predict held-out energies and materials.
- Add detector forward models for neutron, proton, tritium, and He-3 channels.
- Build a spatial-temporal model of deuterium loading, defects, and excitation lifetime.
- Test beam-off and phonon-driven hypotheses with separate protocols, preregistered null criteria, and independent diagnostics.

## Project principle

**Bold questions. Transparent equations. Reproducible evidence.**

The future of this project is not decided by the size of a simulated number. It is decided by whether the model survives contact with independent measurements.

---

**Status:** exploratory research software. No demonstrated autonomous cold fusion or net energy gain is claimed.
