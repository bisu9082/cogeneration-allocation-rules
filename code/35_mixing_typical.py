"""Typical, not only worst, gap when the power factor and the heat factor follow different rules (all ordered pairs of different rules)."""
import json,csv,numpy as np
s=open('code/21_stakes_fig1.py').read(); s=s[s.index('R=[r for'):s.index('out={}')]; exec(s)
out={}
for n,(F,P,H) in S.items():
    sh={l:(H/(k*F) if f=='A' else H/(H+k*P)) for f,k,l in RU}; sh={l:v for l,v in sh.items() if 0<v<1}
    d=[(100*abs(sh[b]-sh[a]),a,b) for a in sh for b in sh if a!=b]; v=[x[0] for x in d]
    out[n]=dict(rules=len(sh),pairs=len(v)//2,median=float(np.median(v)),max=max(v),share_over10=float(np.mean([x>10 for x in v]))); print(n,{k:round(x,2) for k,x in out[n].items()},max(d)[1:])
    if 'Kingdom' in n: print({k:round(x,3) for k,x in sh.items()})
json.dump(out,open('data/mixing_typical.json','w'),indent=1)
