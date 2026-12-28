"""18_simulate.py without the cap on shares (added 2026-12-26). Generated from that file; the rest is unchanged."""
import json,csv,io,contextlib,numpy as np
exec(open('code/12_validate_inverse.py').read().split("T={")[0]); src=open('code/16_confirm.py').read(); exec(src[src.index('def rule'):src.index("N='data")])
rng=np.random.default_rng(20261225); J=json.load(open('data/confirm_panels.json'))
def sectors():
    s=open('code/13_validate_extra.py').read(); g={}
    with contextlib.redirect_stdout(io.StringIO()): exec(s[:s.index("names=sorted")],g)
    return np.array([x[2:] for x in g['S']])
BASE={'Denmark':(1,get('DK coal',yr(1999,2025)) if 'yr' in globals() else get('DK coal',lambda r:int(r['year'])>=1999)),'UK national':(1,get('UK national')),'UK technology':(0,get('UK technology')),'UK sectors':(0,sectors()),'US plants':(0,get('US eGRID plants')),'Germany all':(1,np.array(J['DE'])),'Germany public':(1,np.array(J['DEG'])),'Sweden':(1,np.array(J['SE'])),'US 1997-2008':(0,np.array([x[3:7] for x in J['US']],float))}
R_={'A':[.8,.9,1.25,2.],'B':[.35,.4,.45,.5,.55],'C':[1.,1.5,2.,3.,5.]}
def share(f,k,F,P,H): return H/(k*F) if f=='A' else 1-P/(k*F) if f=='B' else H/(H+k*P)
def noisy(D,sd): return D*(1+sd*rng.standard_normal(D.shape))
def pick(ser,N,m):
    m=min(m,N)
    if ser: i=rng.integers(0,N-m+1); return np.arange(i,i+m)
    return rng.choice(N,m,False)
rows=[]; used={}
for b,(ser,D0) in BASE.items():
    for f in 'ABC':
        for k in R_[f]:
            s=share(f,k,*D0[:,:3].T)
            if np.mean((s>.02)&(s<.98))<.8: continue
            used.setdefault(b,[]).append(f'{f}{k}'); D=np.c_[D0[:,:3],s]
            for sd in(0,.005,.01,.02):
                for m in(5,10,20):
                    if m>5 and len(D)<m and m!=10: continue
                    q=[]
                    for _ in range(300):
                        d=noisy(D[pick(ser,len(D),m)],sd); q.append(rule(fit(d),len(d)))
                    q=np.array(q); rows.append((b,f,k,sd,m,float(np.mean(q==f)),float(np.mean(q=='TIE')),float(np.mean(q=='NONE')),float(np.mean((q!=f)&np.isin(q,list('ABC')))),{g:float(np.mean(q==g)) for g in 'ABC'}))
print('usable base-rule pairs:'); [print(' ',b,v) for b,v in used.items()]
def cell(f,sd,m,b=None):
    x=[]
    for B in BASE:
        if b and B!=b: continue
        r=[z[5:9] for z in rows if z[0]==B and z[1]==f and z[3]==sd and z[4]==m]
        if r: x.append(np.mean(r,0))
    return (np.mean(x,0),len(x)) if x else (None,0)
print('\nequal panel weight: right / tie / none / wrong %'); summ={}
for f in 'ABC':
    for sd in(0,.005,.01,.02):
        for m in(5,10,20):
            v,n=cell(f,sd,m); summ[f'{f}|{sd}|{m}']=list(map(float,v)); print(f" {f} noise {sd*100:.1f}% n={m:2d} panels={n} ",' / '.join(f'{100*x:5.1f}' for x in v),'  <- primary' if sd==.01 and m==10 else '')
print('\nprimary cell by panel (right/wrong %)'); byp={}
for b in BASE:
    byp[b]={f:(lambda v:None if v is None else [float(v[0]),float(v[1]),float(v[3])])(cell(f,.01,10,b)[0]) for f in 'ABC'}; print(f' {b:15s}',{f:None if x is None else f'{100*x[0]:.0f}/{100*x[2]:.0f}' for f,x in byp[b].items()})
json.dump(dict(summary=summ,by_panel=byp),open('data/simulate_nocap.json','w'),indent=1)
