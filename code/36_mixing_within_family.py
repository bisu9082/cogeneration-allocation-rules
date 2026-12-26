"""Largest gap when power and heat factors follow two rules of the same family, or of different families (five rules in recent use)."""
import json,csv,numpy as np
s=open('code/21_stakes_fig1.py').read(); s=s[s.index('R=[r for'):s.index('out={}')]; exec(s)
old=('Denmark to 2021','EIA to 2003'); o={}
for n,(F,P,H) in S.items():
    sh={l:(f,H/(k*F) if f=='A' else H/(H+k*P)) for f,k,l in RU if l not in old}
    g=lambda same:float(max(100*abs(sh[a][1]-sh[b][1]) for a in sh for b in sh if a<b and (sh[a][0]==sh[b][0])==same))
    o[n]=dict(same=g(True),different=g(False)); print(n,o[n])
json.dump(o,open('data/mixing_family.json','w'),indent=1)
