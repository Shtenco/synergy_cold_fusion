"""Shared constants and bookkeeping. Energies are keV unless stated otherwise."""
from __future__ import annotations
import math
B_GAMOW_DD=31.397
S0_KEV_BARN=113.57240934059563
BARN_CM2=1.0e-24
MEV_TO_J=1.602176634e-13
Q_DD_HE3_N_MEV=3.2689
Q_DD_T_P_MEV=4.0330
Q_DD_AVG_MEV=0.5*(Q_DD_HE3_N_MEV+Q_DD_T_P_MEV)
Q_DD_AVG_J=Q_DD_AVG_MEV*MEV_TO_J

def dd_cross_section_barn(energy_keV:float,ue_keV:float=0.0,s_factor_keV_barn:float=S0_KEV_BARN)->float:
    """Constant-S Gamow approximation with phenomenological E+Ue; not microscopic theory."""
    if not all(math.isfinite(v) for v in (energy_keV,ue_keV,s_factor_keV_barn)) or energy_keV<0 or ue_keV<0 or s_factor_keV_barn<0:
        raise ValueError("energy, Ue and S-factor must be finite and non-negative")
    e=energy_keV+ue_keV
    if e==0 or s_factor_keV_barn==0:return 0.0
    return s_factor_keV_barn/e*math.exp(-B_GAMOW_DD/math.sqrt(e))

def reaction_budget(reactions_per_second:float,neutron_branch:float=0.5)->dict:
    """D-D product bookkeeping; equal branching is an approximation."""
    if not math.isfinite(reactions_per_second) or reactions_per_second<0:raise ValueError("rate must be finite and non-negative")
    if not math.isfinite(neutron_branch) or not 0<=neutron_branch<=1:raise ValueError("branch must lie in [0,1]")
    p=1-neutron_branch
    return {"reactions_s":reactions_per_second,"neutrons_s":neutron_branch*reactions_per_second,"helium3_s":neutron_branch*reactions_per_second,"protons_s":p*reactions_per_second,"tritium_s":p*reactions_per_second,"fusion_power_W":reactions_per_second*Q_DD_AVG_J,"assumed_neutron_branch":neutron_branch}
