import json, glob, os, sys, numpy as np
d = sys.argv[1]
rows=[]
for f in sorted(glob.glob(os.path.join(d,'*.json'))):
    r=json.load(open(f)); p=np.array(r['predictions']); t=np.array(r['targets'])
    e=p-t; mae=np.abs(e).mean(); rmse=np.sqrt((e**2).mean()); r2=1-(e**2).sum()/((t-t.mean())**2).sum()
    # naive baselines: predict train-free "persistence" impossible; use constant mean of target (oracle) and constant 1.0
    rm1=np.sqrt(((1.0-t)**2).mean())
    rows.append((r['seed'],r['battery'],r['model'],len(t),mae,rmse,r2,p.min(),p.max(),t.min(),t.max(),e.mean(),rm1,r['metrics']['MAE'],r['metrics']['R2']))
print(f"{'seed':>4} {'bat':5} {'model':8} {'n':>3} {'MAE':>7} {'RMSE':>7} {'R2':>9} {'pmin':>6} {'pmax':>7} {'tmin':>6} {'tmax':>6} {'bias':>7} {'RMSE(1.0)':>9} | stored MAE, R2")
for x in rows: print(f"{x[0]:>4} {x[1]:5} {x[2]:8} {x[3]:>3} {x[4]:7.4f} {x[5]:7.4f} {x[6]:9.3f} {x[7]:6.3f} {x[8]:7.3f} {x[9]:6.3f} {x[10]:6.3f} {x[11]:+7.4f} {x[12]:9.4f} | {x[13]:.4f} {x[14]:.3f}")
import collections
g=collections.defaultdict(list)
for x in rows: g[(x[2])].append(x)
print("\nAll runs incl. B0006 (mean MAE / RMSE / R2):")
for m,v in g.items(): print(m, len(v), round(np.mean([a[4] for a in v]),4), round(np.mean([a[5] for a in v]),4), round(np.mean([a[6] for a in v]),3))
print("\nSeed-42 only, per-model macro:")
for m,v in g.items():
    v=[a for a in v if a[0]==42]; print(m, len(v), 'MAE',round(np.mean([a[4] for a in v]),4),'RMSE',round(np.mean([a[5] for a in v]),4))
