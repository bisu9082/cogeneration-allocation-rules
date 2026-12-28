"""Dependent errors and rounding. Plan: PROTOCOL_v1.md, last section (written before running). Vectorised; the fit is checked against fit() of 12_validate_inverse.py."""
import json,io,contextlib,numpy as np
src18=open('code/18_simulate.py').read(); exec(src18[:src18.index("rows=[]; used={}")])
rng=np.random.default_rng(20261226); G0=np.exp(np.linspace(np.log(CG[0]),np.log(CG[-1]),90)); N=1000; r8=.8
def bfit(D):
    F,P,H,s=np.moveaxis(D,-1,0); x=H/F; k=(x*s).sum(1)/(x*x).sum(1); eA=np.sqrt(((k[:,None]*x-s)**2).mean(1)); cA=1/k
    x=P/F; k=(x*(1-s)).sum(1)/(x*x).sum(1); eB=np.sqrt(((1-k[:,None]*x-s)**2).mean(1)); cB=1/k
    e=np.stack([((H/(H+g*P)-s)**2).mean(1) for g in G0],1); i=e.argmin(1); k=np.log(G0[i])
    for _ in range(30):
        q=H/(H+np.exp(k)[:,None]*P); J=-q*(1-q); k=np.clip(k+(J*(s-q)).sum(1)/(J*J).sum(1),np.log(CG[0]),np.log(CG[-1]))
    z=np.sqrt(((H/(H+np.exp(k)[:,None]*P)-s)**2).mean(1)); g=np.sqrt(e[np.arange(len(i)),i]); u=z<=g
    return np.stack([cA,cB,np.where(u,np.exp(k),G0[i])],1),np.stack([eA,eB,np.where(u,z,g)],1)
def brule(E):
    o=np.sort(E,1); w=np.array(list('ABC'))[E.argmin(1)]; return np.where(o[:,0]>.05,'NONE',np.where(o[:,0]<.5*o[:,1],w,'TIE'))
def sig2(x): p=10.**(np.floor(np.log10(np.abs(x)))-1); return np.round(x/p)*p
Z=lambda *a:rng.standard_normal(a)
def disturb(t,D,sd,ser):
    B,m,_=D.shape; F,P,H,s=np.moveaxis(D,-1,0)
    if t in(0,1,2,3,5,6,10,11):
        z=Z(B,m,4)
        if t==1: c=Z(B,m,1); z[...,:3]=np.sqrt(r8)*c+np.sqrt(1-r8)*z[...,:3]
        if t in(2,3): z[...,2]=(1 if t==2 else -1)*r8*z[...,1]+np.sqrt(1-r8**2)*z[...,2]
        if t==5:
            if ser:
                for i in range(1,m): z[:,i]=r8*z[:,i-1]+np.sqrt(1-r8**2)*z[:,i]
            else: z=np.sqrt(r8)*Z(B,1,4)+np.sqrt(1-r8)*z
        if t==6:
            o=np.arange(m)[None].repeat(B,0) if ser else F.argsort(1).argsort(1); l=(o-(m-1)/2)/np.sqrt((m*m-1)/12); z=l[...,None]*Z(B,1,4)
        D=D*(1+sd*z)
    if t==4: a=F*(1-s)*(1+sd*Z(B,m)); b=F*s*(1+sd*Z(B,m)); D=np.stack([a+b,P*(1+sd*Z(B,m)),H*(1+sd*Z(B,m)),b/(a+b)],-1)
    D=D.copy()
    if t in(9,10): D[...,:3]=sig2(D[...,:3])
    if t==7: D[...,3]=np.round(D[...,3],3)
    if t in(8,9,10): D[...,3]=np.round(D[...,3],2)
    if t==11: D[np.arange(B),rng.integers(0,m,B),3]*=1.2
    return D
NAME=['Independent (reference)','Fuel, power and heat together, 0.8','Power and heat together, 0.8','Power against heat, -0.8','On the two parts of the fuel','Persistent, 0.8','Drift with year or size','Share to 0.1 point','Share to 1 point','Share to 1 point, totals to 2 digits','The same after independent errors','One share 20% too high']
rows=[]; chk=0
for b,(ser,D0) in BASE.items():
    for f in 'ABC':
        for k in R_[f]:
            s=share(f,k,*D0[:,:3].T)
            if np.mean((s>.02)&(s<.98))<.8: continue
            D1=np.c_[D0[:,:3],s]
            for m in(5,10,20):
                if m>5 and len(D1)<m and m!=10: continue
                for t in range(12):
                    for sd in((.01,) if t in(7,8,9) else (.01,.02)):
                        D=disturb(t,np.stack([D1[pick(ser,len(D1),m)] for _ in range(N)]),sd,ser); c,E=bfit(D); q=brule(E)
                        if m==10 and sd==.01:
                            for j in range(3): w=fit(D[j]); assert rule(w,D.shape[1])==q[j] and max(abs(w[g][1]-E[j,i]) for i,g in enumerate('ABC'))<1e-7,(b,f,k,t); chk+=1
                        ok=q==f; rows.append(dict(panel=b,f=f,k=k,t=t,sd=sd,n=m,right=float(ok.mean()),tie=float((q=='TIE').mean()),none=float((q=='NONE').mean()),wrong=float((~ok&np.isin(q,list('ABC'))).mean()),bias=float(np.median(np.abs(c[ok,'ABC'.index(f)]/k-1))) if ok.any() else None))
print('fits checked against fit():',chk)
def cell(t,f,sd,n):
    v={}
    for r in rows:
        if (r['t'],r['f'],r['sd'],r['n'])==(t,f,sd,n): v.setdefault(r['panel'],[]).append([r[x] for x in('right','tie','none','wrong')])
    v={b:np.mean(x,0) for b,x in v.items()}; w=max(v,key=lambda b:v[b][3]); return [float(x) for x in np.mean(list(v.values()),0)],w,float(v[w][3])
out={}
for n,sd in((10,.01),(5,.01),(20,.01),(10,.02),(5,.02),(20,.02)):
    print(f'\nn={n} sd={sd}: right/tie/none/wrong, worst panel')
    for t in range(12):
        if sd==.02 and t in(7,8,9): continue
        for f in 'ABC': out[f'{t}|{f}|{sd}|{n}']=dict(zip(('mean','worst_panel','worst'),cell(t,f,sd,n)))
        print(f'{t:2d} {NAME[t]:38s}',' | '.join(f"{f} "+'/'.join(f'{100*x:5.1f}' for x in out[f'{t}|{f}|{sd}|{n}']['mean'])+f" ({out[f'{t}|{f}|{sd}|{n}']['worst_panel'][:11]} {100*out[f'{t}|{f}|{sd}|{n}']['worst']:.1f})" for f in 'ABC'))
json.dump(dict(names=NAME,cells=out,rows=rows),open('data/dependent_errors.json','w'),indent=0)
