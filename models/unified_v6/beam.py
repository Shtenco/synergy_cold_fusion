"""V5-compatible beam-driven thick-target D-D yield engine."""
from __future__ import annotations
from dataclasses import dataclass
import math
from .common import BARN_CM2,S0_KEV_BARN,dd_cross_section_barn,reaction_budget
@dataclass(frozen=True)
class BeamTarget:
    d_per_host:float=0.90
    stopping_keV_cm2_per_host:float=1e-15
    def validate(self):
        if not math.isfinite(self.d_per_host) or self.d_per_host<0:raise ValueError("D/host must be finite and non-negative")
        if not math.isfinite(self.stopping_keV_cm2_per_host) or self.stopping_keV_cm2_per_host<=0:raise ValueError("stopping must be finite and positive")
@dataclass(frozen=True)
class ScreeningMixture:
    ue_keV:float=0.0
    active_fraction:float=1.0
    def validate(self):
        if not math.isfinite(self.ue_keV) or self.ue_keV<0:raise ValueError("Ue must be finite and non-negative")
        if not math.isfinite(self.active_fraction) or not 0<=self.active_fraction<=1:raise ValueError("active fraction must lie in [0,1]")
def simpson_integral(fn,a:float,b:float,steps:int=20000)->float:
    if not isinstance(steps,int) or steps<100:raise ValueError("steps must be integer >=100")
    if steps%2:steps+=1
    h=(b-a)/steps; total=fn(a)+fn(b)
    total+=4*sum(fn(a+i*h) for i in range(1,steps,2))
    total+=2*sum(fn(a+i*h) for i in range(2,steps,2))
    return total*h/3
def yield_per_incident_ion(beam_energy_keV:float,target:BeamTarget,screening:ScreeningMixture,*,s_factor_keV_barn:float=S0_KEV_BARN,steps:int=20000)->float:
    """Integrated thick-target reaction probability per incident deuteron."""
    target.validate();screening.validate()
    if not math.isfinite(beam_energy_keV) or beam_energy_keV<=0:raise ValueError("beam energy must be finite and positive")
    if not math.isfinite(s_factor_keV_barn) or s_factor_keV_barn<0:raise ValueError("S-factor must be finite and non-negative")
    def f(e,ue):return target.d_per_host*dd_cross_section_barn(e,ue,s_factor_keV_barn)*BARN_CM2/target.stopping_keV_cm2_per_host
    y0=simpson_integral(lambda e:f(e,0.0),0.0,beam_energy_keV,steps)
    ys=simpson_integral(lambda e:f(e,screening.ue_keV),0.0,beam_energy_keV,steps)
    a=screening.active_fraction
    return (1-a)*y0+a*ys
def evaluate_beam(beam_energy_keV:float,incident_ions_s:float=1e12,target:BeamTarget=BeamTarget(),screening:ScreeningMixture=ScreeningMixture(),steps:int=20000)->dict:
    if not math.isfinite(incident_ions_s) or incident_ions_s<0:raise ValueError("incident rate must be finite and non-negative")
    y=yield_per_incident_ion(beam_energy_keV,target,screening,steps=steps)
    return {"engine":"V5_beam_thick_target","beam_energy_keV":beam_energy_keV,"yield_per_incident_ion":y,"incident_ions_s":incident_ions_s,"reaction_budget":reaction_budget(y*incident_ions_s),"limitations":["constant stopping placeholder","constant low-energy S-factor extrapolation","E+Ue is phenomenological","active fraction is supplied, not predicted","not a thermal <sigma v> or beam-off LENR model"]}
