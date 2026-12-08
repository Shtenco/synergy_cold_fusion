# V3 — two-branch solid-state D–D model

<badge>Source recovered</badge>

The original archived V3 implementation is preserved in this directory as `lenr_two_branch_model_v3_fixed.py`. The companion `dd_solid_state_fusion_model.py` contains the Bosch–Hale/Gamow calibration, screening sensitivity calculations, room-temperature extrapolation stress test, and phonon-energy calculations.

## Architecture

- **Branch A:** scales the full-lattice screened power by an assumed active fraction.
- **Branch B:** time-dependent state model with deuterium loading, defect state, drive-mode envelope, phenomenological screening energy, and active fraction.
- **Control:** pulsed drive is compared with equal-energy continuous drive.

The Branch B activation gates are phenomenological. They are not a microscopic derivation of an active site and are not independently validated by experimental measurements.

## Preserved run outputs

The archived master run reports the pulsed Branch B peak:

| Quantity | Recorded value |
|---|---:|
| Peak time | 79.59 s |
| Peak power | 0.234036 W/cm³ |
| Peak effective Ue | 1.47704 keV |
| Peak eta | 2.59947e-11 |
| Peak D loading | 0.975815 |
| Peak defect state | 0.385739 |
| Integrated energy | 208510.5 J/m³ |
| Standard-D–D implied neutron rate | 2.00101e17 n/s/m³ |

The equal-energy continuous-drive control produced a negligible peak in this particular phenomenological model. This result demonstrates the behavior of the chosen equations and gates; it does not demonstrate a physical pulse advantage.

Raw source artifacts:
- `lenr_two_branch_model_v3_fixed.py`
- `dd_solid_state_fusion_model.py`
- `branch_A_reference.csv`
- `branch_B_summary.csv`

## Validation boundary

The active fraction, threshold gates, and effective screening energy are model assumptions. The power output must be confronted with neutron/proton/tritium/He-3 diagnostics, detector response, and independent calorimetry. It is not an experimental measurement or evidence of net energy gain.