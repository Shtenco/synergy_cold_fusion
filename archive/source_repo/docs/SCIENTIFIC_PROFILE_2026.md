# COLD NUCLEAR — scientific computation and nuclear-data consistency

## Research programme

This repository explores hypotheses about low-energy nuclear reactions in materials by combining **nuclear-data bookkeeping, isotope reaction networks, screening sensitivity and multiobjective alloy selection**. The scientific value is its separation of evaluated nuclear observations, calculated estimates, sensitivity stress tests and hypotheses. Numerical extrapolation must not be confused with experimental proof of cold fusion.

## Computation paths

`models/nuclear_graph_consistency.py` constructs a directed network of isotopes with capture and beta-decay edges, then independently computes weighted capture/element-change tables for comparison with stored tabular data. `models/pareto_alloy_selection.py` performs **Pareto dominance** comparison over three maximized alloy objectives: molten experimental-priority heuristic, percentage of absorptions changing element in the defined horizon, and effective element-change cross section per atom.

For objective vector $f(x)$, alloy $x$ is dominated by $y$ exactly when every component of $f(y)$ is at least as large as the corresponding component of $f(x)$ and at least one is strictly larger. This avoids hiding physical trade-offs inside arbitrary scalar weights.

## Reaction-network calculation

For weighted isotope capture cross sections $\sigma_i$ and a modeled fraction $p_i$ resulting in chemical-element change in the specified period, a tabular derived fraction is

$$
F=\frac{\sum_i\sigma_i p_i}{\sum_i\sigma_i},
$$

provided the denominator is positive and the inputs share a consistent weighting convention. This is a bookkeeping identity, **not** a measured occurrence probability in a working reactor.

## Scientific significance

Graph-table consistency and Pareto selection help expose incorrect accounting, alternate material trade-offs and parameter sensitivity. They make the work more falsifiable. The next milestones are evaluated external nuclear datasets, proper energy-dependent cross sections, conservation and decay-chain tests, uncertainty propagation, and independent experimental comparison with negative controls.

## Entry points

[Graph consistency](../models/nuclear_graph_consistency.py) · [Pareto alloy selection](../models/pareto_alloy_selection.py) · [Scientific boundaries](../research/SCIENTIFIC_BOUNDARIES.md)
