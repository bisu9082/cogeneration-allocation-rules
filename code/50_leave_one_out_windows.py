"""Stability of the verdicts: leave one observation out of each confirmation panel; UK national series cut into runs of several lengths."""
import json,csv,numpy as np
exec(open('code/12_validate_inverse.py').read().split("T={")[0]); s0=open('code/16_confirm.py').read(); exec(s0[s0.index('def rule'):s0.index("N='data")])
J=json.load(open('data/confirm_panels.json')); u=np.array([x[3:7] for x in J['US']],float); y=np.array([int(x[1]) for x in J['US']]); out={'loo':{},'windows':{}}
for n,D in {'Germany, all plants':np.array(J['DE']),'Germany, public supply':np.array(J['DEG']),'Sweden, energy method':np.array(J['SE']),'Sweden, second method':np.array(J['SE2']),'United States, 1997-2003':u[y<2004],'United States, 2004-2008':u[y>=2004]}.items():
    v=rule(fit(D),len(D)); out['loo'][n]=[v,sum(rule(fit(np.delete(D,i,0)),len(D)-1)==v for i in range(len(D))),len(D)]
U=get('UK national'); low=lambda o:min('ABC',key=lambda k:o[k][1])
out['smallest_full']={n:low(fit(D)) for n,D in {'Germany, all plants':np.array(J['DE']),'Germany, public supply':np.array(J['DEG']),'Sweden, energy method':np.array(J['SE']),'Sweden, second method':np.array(J['SE2']),'United States, 1997-2003':u[y<2004],'United States, 2004-2008':u[y>=2004]}.items()}
for m in (5,6,7,8,10,15,20):
    v=[rule(fit(U[i:i+m]),m) for i in range(len(U)-m+1)]; out['windows'][str(m)]=dict(runs=len(v),right=v.count('C'),tie=v.count('TIE'),none=v.count('NONE'),wrong=[f'{1994+i}-{1993+i+m}: {x}' for i,x in enumerate(v) if x in 'AB'])
for m in (5,6,7,8,10,15,20):
    w=[low(fit(U[i:i+m])) for i in range(len(U)-m+1)]; out['windows'][str(m)]['smallest_wrong']=sum(x!='C' for x in w)
# the same runs for the other annual series with a family C rule
out['windows_other']={}
for n,D in {'Germany, all plants':np.array(J['DE']),'Germany, public supply':np.array(J['DEG']),'Sweden, energy method':np.array(J['SE']),'Sweden, second method':np.array(J['SE2'])}.items():
    for m in (5,10,15,20):
        if m<=len(D):
            o=[fit(D[i:i+m]) for i in range(len(D)-m+1)]; v=[rule(q,m) for q in o]; out['windows_other'][f'{n}|{m}']=dict(runs=len(v),right=v.count('C'),tie=v.count('TIE'),none=v.count('NONE'),wrong=sum(x in 'AB' for x in v),smallest_wrong=sum(low(q)!='C' for q in o))
print(json.dumps(out,indent=1)); json.dump(out,open('data/stability.json','w'),indent=1)
