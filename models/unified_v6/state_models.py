"""Faithful, isolated ports of the V3 transient and V4.1 state-gate equations."""
from __future__ import annotations
import math,random
LEGACY_V3_Q_DD_J=3.65e6*1.602176634e-19
P_FULL_REF_W_M3=5.19996e16
UE_REF_KEV=1.7
def sigmoid(z):
    z=max(-60.0,min(60.0,z));return 1/(1+math.exp(-z))
def legacy_full_lattice_power(ue_keV):
    u=max(float(ue_keV),1e-8);c=math.log10(P_FULL_REF_W_M3)+31.397/(math.sqrt(UE_REF_KEV)*math.log(10))
    return 10**max(-300.0,min(100.0,c-31.397/(math.sqrt(u)*math.log(10))))
def pulse_train(t,start=30.0,stop=80.0,period=.50,width=.08):
    if t<start or t>=stop:return 0.0
    return 1.0 if ((t-start)%period)<width else 0.0
def simulate_v3(pulsed=True,dt=.01,t_end=120.0):
    """Euler reproduction of archived V3 state equations."""
    if dt<=0 or t_end<=0 or not math.isfinite(dt+t_end):raise ValueError("dt and t_end must be positive")
    n=int(round(t_end/dt))+1;x=.20;d=.05;a=0.0;rows=[]
    for i in range(n):
        t=i*dt;drive=pulse_train(t) if pulsed else (.08/.50 if 30<=t<80 else 0.0)
        gx=sigmoid((x-.78)/.035);gd=sigmoid((d-.28)/.045);ga=sigmoid((a-2.0)/.25);g=gx*gd*ga
        ue=.03+(1.70-.03)*g;eta=3e-11*g;p=eta*legacy_full_lattice_power(ue)
        rows.append((t,drive,x,d,a,ue,eta,p,p/LEGACY_V3_Q_DD_J,.5*p/LEGACY_V3_Q_DD_J))
        if i==n-1:break
        load=1.0 if t<80 else 0.0
        dx=.090*load*(1-x)-.004*(1-load)*x-.012*drive*x
        dd=.70*abs(dx)*(1-d)+.055*drive*(1-d)-d/55.0
        da=(5.0*drive-a)/.12
        x=max(0,min(1,x+dt*dx));d=max(0,min(1,d+dt*dd));a=max(0,a+dt*da)
    peak=max(rows,key=lambda r:r[7]);energy=sum((rows[i-1][7]+rows[i][7])*.5*dt for i in range(1,len(rows)))
    return {"engine":"V3_transient_phenomenological","drive":"pulsed" if pulsed else "equal_energy_continuous","peak_time_s":peak[0],"peak_power_W_m3":peak[7],"peak_power_W_cm3":peak[7]/1e6,"peak_Ue_keV":peak[5],"peak_eta":peak[6],"peak_D_loading":peak[2],"peak_defect_state":peak[3],"integrated_energy_J_m3":energy,"peak_standard_DD_neutron_rate_m3_s":peak[9],"series_columns":["t_s","drive","D_loading_x","defect_state_d","mode_envelope_a","Ue_keV","active_fraction_eta","power_W_m3","reaction_rate_m3_s","neutron_rate_m3_s"],"series":rows,"warning":"Legacy phenomenological normalization; not a measured prediction."}
def v4_state_gate(x_load,defect,detune,q_mode=10.0):
    gx=sigmoid((x_load-.78)/.035);gd=sigmoid((defect-.28)/.045);res=1/math.sqrt(1+(2*q_mode*detune)**2);gr=sigmoid((res-.42)/.08)
    return gx*gd*gr,res
def evaluate_v4_point(x_load,defect,detune,ue_max,f_volume,f_time):
    vals=(x_load,defect,detune,ue_max,f_volume,f_time)
    if not all(math.isfinite(v) for v in vals):raise ValueError("V4 inputs must be finite")
    if not 0<=x_load<=1 or not 0<=defect<=1 or detune<0 or ue_max<0 or not 0<=f_volume<=1 or not 0<=f_time<=1:raise ValueError("V4 input outside domain")
    g,res=v4_state_gate(x_load,defect,detune);ue=.03+(ue_max-.03)*g;p=f_volume*f_time*g*legacy_full_lattice_power(ue)
    return {"engine":"V4.1_parameter_point","gate_G":g,"resonance_response":res,"Ue_effective_keV":ue,"effective_active_fraction":f_volume*f_time*g,"power_W_m3":p,"power_W_cm3":p/1e6,"standard_DD_neutron_rate_m3_s":.5*p/LEGACY_V3_Q_DD_J,"warning":"Conditional V4.1 phenomenology, not observation or probability."}
def scan_v4(n=300000,seed=20260808):
    """Reproducible Python-RNG reimplementation, not bit-identical to archived NumPy scan."""
    if not isinstance(n,int) or n<1:raise ValueError("n must be positive integer")
    rng=random.Random(seed);count=0;pmin=float('inf');pmax=0.;sums=[0.]*5
    for _ in range(n):
        x=rng.uniform(.55,.995);d=rng.uniform(.02,.80);det=rng.uniform(0,.15);umax=rng.uniform(.5,1.9);fv=10**rng.uniform(-14,-2);ft=10**rng.uniform(-12,-1)
        r=evaluate_v4_point(x,d,det,umax,fv,ft);p=r['power_W_cm3']
        if 1e-3<=p<=10:count+=1
        pmin=min(pmin,p);pmax=max(pmax,p)
        for j,v in enumerate((x,d,umax,r['gate_G'],p)):sums[j]+=v
    return {"engine":"V4.1_prior_scan_reimplementation","points":n,"seed":seed,"candidate_count_1mW_to_10W_cm3":count,"candidate_fraction":count/n,"means":{"x_D":sums[0]/n,"defect":sums[1]/n,"Ue_max_keV":sums[2]/n,"gate_G":sums[3]/n,"power_W_cm3":sums[4]/n},"min_power_W_cm3":pmin,"max_power_W_cm3":pmax,"rng_note":"Python random.Random; not exact reproduction of archived NumPy Generator scan."}
