"""If the power factor follows one documented rule and the heat factor another, what share of the fuel is counted in total?"""
import json,csv,numpy as np
s=open('code/21_stakes_fig1.py').read(); s=s[s.index('R=[r for'):s.index('out={}')]; exec(s)
out={}
for n,(F,P,H) in S.items():
    sh={l:(H/(k*F) if f=='A' else H/(H+k*P)) for f,k,l in RU}; sh={l:v for l,v in sh.items() if 0<v<1}
    tot={(a,b):1-sh[a]+sh[b] for a in sh for b in sh}; lo=min(tot,key=tot.get); hi=max(tot,key=tot.get); g=lambda t:[x/F for x in()]
    A=[1-sh[l] for f,k,l in RU if f=='A' and l in sh]; C_=[1-sh[l] for f,k,l in RU if f=='C']
    out[n]=dict(lo=tot[lo],hi=tot[hi]); print(f'{n:26s} counted {100*tot[lo]:.0f}% {lo} to {100*tot[hi]:.0f}% {hi} | spread within A x{max(A)/min(A):.2f}, within C x{max(C_)/min(C_):.2f} | total eff {(P+H)/F:.2f}')
json.dump(out,open('data/mixing.json','w'),indent=1)
