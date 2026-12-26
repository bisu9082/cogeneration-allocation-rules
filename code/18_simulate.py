"""Simulation of PROTOCOL_v1.md, section 'Simulation plan for family B'."""
import json,csv,io,contextlib,numpy as np
exec(open('code/12_validate_inverse.py').read().split("T={")[0]); src=open('code/16_confirm.py').read(); exec(src[src.index('def rule'):src.index("N='data")])
rng=np.random.default_rng(20261225); J=json.load(open('data/confirm_panels.json'))
def sectors():
    s=open('code/13_validate_extra.py').read(); g={}
    with contextlib.redirect_stdout(io.StringIO()): exec(s[:s.index("names=sorted")],g)
    return np.array([x[2:] for x in g['S']])
BASE={'Denmark':(1,get('DK coal',yr(1999,2025)) if 'yr' in globals() else get('DK coal',lambda r:int(r['year'])>=1999)),'UK national':(1,get('UK national')),'UK technology':(0,get('UK technology')),'UK sectors':(0,sectors()),'US plants':(0,get('US eGRID plants')),'Germany all':(1,np.array(J['DE'])),'Germany public':(1,np.array(J['DEG'])),'Sweden':(1,np.array(J['SE'])),'US 1997-2008':(0,np.array([x[3:7] for x in J['US']],float))}
R_={'A':[.8,.9,1.25,2.],'B':[.35,.4,.45,.5,.55],'C':[1.,1.5,2.,3.,5.]}
def share(f,k,F,P,H): return np.clip(H/(k*F) if f=='A' else 1-P/(k*F) if f=='B' else H/(H+k*P),0,1)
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
# (i),(ii) aggregation from plants to states
import openpyxl
ws=openpyxl.load_workbook('data/valid/egrid2023.xlsx',read_only=True,data_only=True)['PLNT23']; it=ws.iter_rows(values_only=True); next(it); ix={c:i for i,c in enumerate(next(it))}; st={str(r[ix['ORISPL']]):r[ix['PSTATABB']] for r in it}
E=[(st[r['unit']],float(r['F']),float(r['P']),float(r['H'])) for r in R if r['panel']=='US eGRID plants']; S=np.array([e[0] for e in E]); X=np.array([e[1:] for e in E]); names=sorted(set(S)); print('\nplants to states (52), full panel and 300 draws of 10 states, noise 1%'); agg={}
for het in(0,.05):
    for f in 'ABC':
        for k in R_[f]:
            kk=k*(1+het*rng.standard_normal(len(X))); s=np.clip(X[:,2]/(kk*X[:,0]) if f=='A' else 1-X[:,1]/(kk*X[:,0]) if f=='B' else X[:,2]/(X[:,2]+kk*X[:,1]),0,1)
            G=np.array([[*X[S==n].sum(0),(s*X[:,0])[S==n].sum()/X[S==n,0].sum()] for n in names]); o=fit(G); cl=float(np.mean((s<=0)|(s>=1)))
            q=np.array([rule(fit(noisy(G[rng.choice(len(G),10,False)],.01)),10) for _ in range(300)]); a=dict(full=rule(o,len(G)),const=float(o[f][0]),bias=float(o[f][0]/k-1),clipped=cl,right=float(np.mean(q==f)),wrong=float(np.mean((q!=f)&np.isin(q,list('ABC'))))); agg[f'{f}|{k}|{het}']=a
            print(f"  het {het:.2f} {f} {k:4.2f} full={a['full']:4s} implied {a['const']:.3f} ({100*a['bias']:+.0f}%) clipped plants {100*cl:.0f}% | right {100*a['right']:.0f} wrong {100*a['wrong']:.0f}")
# (iii) Gulf decidability
with contextlib.redirect_stdout(io.StringIO()): 
    g={}; exec(open('code/15_gulf_feasibility.py').read(),g)
GU={'Dubai':np.c_[g['A'][:,0]/.202,g['A'][:,1],g['A'][:,2]*.07,g['A'][:,3]],'Abu Dhabi':np.c_[(g['Ep']+g['Ew'])/.202*1e3,g['Pf'],g['Vt']*50,g['s']]}; print('\nGulf: could these years ever decide?'); gd={}
for n,D in GU.items():
    o=fit(D)
    for f in 'ABC':
        s=share(f,o[f][0],*D[:,:3].T); 
        for sd in(0,.005,.01,.02):
            q=np.array([rule(fit(noisy(np.c_[D[:,:3],s],sd)),len(D)) for _ in range(300)]); gd[f'{n}|{f}|{sd}']=[float(np.mean(q==f)),float(np.mean(q=='TIE')),float(np.mean((q!=f)&np.isin(q,list('ABC'))))]
        print(f' {n:9s} imposed {f} at {o[f][0]:.2f}: right/tie/wrong at 0,0.5,1,2% noise:',['/'.join(f'{100*x:.0f}' for x in gd[f'{n}|{f}|{sd}']) for sd in(0,.005,.01,.02)])
json.dump(dict(summary=summ,by_panel=byp,agg=agg,gulf=gd,rows=[r[:9] for r in rows],used=used),open('data/simulate.json','w'),indent=1)
