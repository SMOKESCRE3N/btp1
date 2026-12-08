"""Replicate Task 3 and recompute the Wu reward from TRUE physical states."""
import torch
import sys, numpy as np
from pathlib import Path
root=Path(sys.argv[1]); sys.path.insert(0,str(root)); sys.path.insert(0,str(root/"src"))
import pandas as pd
from src.environment.rl_environment import EnergyManagementEnv
from src.environment.integrated_powertrain import IntegratedPowertrainParameters
from src.environment.reward import WuReward
from src.bms_interface import SOHSource
from src.bms_interface.soh_trace_adapter import SOHTraceAdapter
from src.agent.health_aware_policy import HealthAwareDeterministicPolicy

class Biased:
    def __init__(s,b,bias): s.b=b; s.bias=bias
    def get_soh_at_time(s,t): return max(0.0,min(1.0,s.b.get_soh_at_time(t)+s.bias))
    def reset(s):
        if hasattr(s.b,"reset"): s.b.reset()

def load(name):
    df=pd.read_csv(root/"data"/"raw"/f"{name}_raw.csv")
    t=df.iloc[:,0].values.astype(float); v=df.iloc[:,1].values.astype(float)
    return np.column_stack([t,v,np.zeros_like(t)])

def run(cycle, src, adapter, sens=0.1):
    params=IntegratedPowertrainParameters(initial_soc=0.6, soh_source=src, soh_trace_adapter=adapter)
    env=EnergyManagementEnv(cycle=cycle, project_root=root, powertrain_parameters=params)
    pol=HealthAwareDeterministicPolicy(sigma_base=0.5, soh_sensitivity=sens)
    obs,_=env.reset(); wu=WuReward(); hi=env.powertrain.health_interface; hm=hi.health_model
    def true_vec(o):
        h=hm.get_health_state(); return [o[0],o[1],float(env.powertrain.battery.state.soc),h["battery_soh"],h["motor1_soh"],h["motor2_soh"]]
    prev=true_vec(obs); R=0.0; Rtrue=0.0; sig=[]; n=0; done=trunc=False
    soc0=float(env.powertrain.battery.state.soc)
    while not(done or trunc):
        a=pol.select_action(obs); sig.append(float(a[0]))
        obs,r,done,trunc,info=env.step(a); R+=r; n+=1
        cur=true_vec(obs); Rtrue+=wu.compute(prev,cur); prev=cur
    soc1=float(env.powertrain.battery.state.soc)
    kwh=(soc0-soc1)*72.0*255.5/1000.0
    return dict(steps=n, reward=R, reward_true=Rtrue, soc_used=soc0-soc1, kwh=kwh, sigma=np.mean(sig), true_soh=hi.get_true_battery_soh())

base=SOHTraceAdapter(trace_file=str(root/"data"/"bms_soh_trace.npz"))
cycles=sys.argv[2].split(",")
for cname in cycles:
    cyc=load(cname); dist=np.trapz(cyc[:,1]/3.6,cyc[:,0])/1000
    print(f"\n=== {cname}: {len(cyc)} s, {dist:.2f} km ===")
    print(f"{'scenario':10} {'reward(orig)':>13} {'reward(trueSOH)':>15} {'kWh':>8} {'Wh/km':>7} {'mean sigma':>10} {'final true SOH':>14}")
    rows={}
    for name,src,ad in [("TRUE",SOHSource.TRUE_PHYSICAL,None),("EST",SOHSource.BMS_ESTIMATED,base),("EST-1pp",SOHSource.BMS_ESTIMATED,Biased(base,-.01)),("EST-5pp",SOHSource.BMS_ESTIMATED,Biased(base,-.05)),("EST-20pp",SOHSource.BMS_ESTIMATED,Biased(base,-.20))]:
        if hasattr(base,"reset"): base.reset()
        r=run(cyc,src,ad); rows[name]=r
        print(f"{name:10} {r['reward']:13.0f} {r['reward_true']:15.0f} {r['kwh']:8.4f} {1000*r['kwh']/dist:7.2f} {r['sigma']:10.5f} {r['true_soh']:14.8f}")
    t=rows["TRUE"]
    for k in ["EST","EST-5pp","EST-20pp"]:
        r=rows[k]; print(f"  {k} vs TRUE: orig reward {100*(r['reward']/t['reward']-1):+.3f}% | true-state reward {100*(r['reward_true']/t['reward_true']-1):+.4f}% | energy {100*(r['kwh']/t['kwh']-1):+.4f}%")
