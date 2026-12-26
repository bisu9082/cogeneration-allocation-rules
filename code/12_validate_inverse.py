"""Label-free test of the inverse. Every rule in the library reduces to one of three one-parameter families:
 A  fixed heat efficiency      s = H/(a F)        boiler, heat at par, 125 %, 200 %, all-to-power (a -> inf)
 B  fixed power efficiency     s = 1 - P/(b F)    reference cycle, power credit, power-station displacement
 C  fixed output weighting     s = H/(H + c P)    caloric c=1, eGRID 4/3, UK 2, work loss 1/z, exergy 1/theta, Finnish eta_h/eta_p
Criteria: a family is excluded if best-fit RMSE of s > 0.01; it is named only if exactly one family survives. Set before the solver was run
(the Danish H/F_heat column had already been printed by 11_validate_load.py)."""
import csv,numpy as np,json
rng=np.random.default_rng(20261225); TOL=.01
R=[r for r in csv.DictReader(open('data/valid_panels.csv'))]
def get(p,f=lambda r:True): return np.array([[float(r[k]) for k in 'FPHs'] for r in R if r['panel']==p and f(r)])
CG=np.exp(np.linspace(np.log(.2),np.log(40),1500))
def fit(D):
    F,P,H,s=D.T; o={}
    x=H/F; m=(x@s)/(x@x); o['A']=(1/m,np.sqrt(np.mean((m*x-s)**2)))
    x=P/F; m=(x@(1-s))/(x@x); o['B']=(1/m,np.sqrt(np.mean((1-m*x-s)**2)))
    p=H/(H+CG[:,None]*P); e=np.sqrt(((p-s)**2).mean(1)); i=e.argmin(); c,r=CG[i],e[i]
    if 0<i<len(CG)-1:   # grid gives the start; Gauss-Newton on ln c gives the least-squares value (added 2026-12-26, grid step was 0.35 %)
        k=np.log(c)
        for _ in range(20):
            q=H/(H+np.exp(k)*P); J=-q*(1-q); d=(J@(s-q))/(J@J); k+=d
            if abs(d)<1e-12: break
        q=H/(H+np.exp(k)*P); z=np.sqrt(np.mean((q-s)**2))
        if z<=r: c,r=np.exp(k),z
    o['C']=(c,r); return o
def rel(o):
    k=sorted('ABC',key=lambda f:o[f][1]); return k[0] if o[k[0]][1]<.5*o[k[1]][1] else 'tie'
def verdict(o):
    k=[f for f in 'ABC' if o[f][1]<=TOL]; return k[0] if len(k)==1 else ('none' if not k else 'tie')
yr=lambda a,b:(lambda r:a<=int(r['year'])<=b)
T={'DK coal 1999-2021':('A',2.0,get('DK coal',yr(1999,2021))),'DK coal 1999-2021 excl. 2019':('A',2.0,get('DK coal',lambda r:1999<=int(r['year'])<=2021 and r['year']!='2019')),
 'DK coal 2022-2025':('A',1.25,get('DK coal',yr(2022,2025))),'UK national 1994-2025':('C',2.0,get('UK national')),'UK technology x fuel':('C',2.0,get('UK technology')),
 'US eGRID 2023 plants':('C',4/3,get('US eGRID plants'))}
out={}
print(f"{'panel':32s}{'n':>5s}  true   |   A: a, RMSE pp  |   B: b, RMSE pp  |   C: c, RMSE pp  | verdict")
for n,(t,v,D) in T.items():
    o=fit(D); q=verdict(o); out[n]=dict(n=len(D),true=t,par=v,fit={k:list(map(float,x)) for k,x in o.items()},verdict=q)
    print(f"{n:32s}{len(D):5d}  {t} {v:4.2f} | "+' | '.join(f'{o[k][0]:7.3f} {o[k][1]*100:7.2f}' for k in 'ABC')+f' | {q}')
# change point, Denmark, no rule label
D=get('DK coal',yr(1999,2025)); Y=[int(r['year']) for r in R if r['panel']=='DK coal' and 1999<=int(r['year'])<=2025]
print('\nDanish break search, family A, SSE x 1e4:'); sse=lambda d:fit(d)['A'][1]**2*len(d)
S={Y[i]:sse(D[:i])+sse(D[i:]) for i in range(2,len(Y)-1)}; b=min(S,key=S.get)
print(' no break %.2f; best break starts %d: %.2f; runner-up %s'%(sse(D)*1e4,b,S[b]*1e4,sorted((round(v*1e4,2),k) for k,v in S.items())[1])); out['break']=b
# how many observations are needed? consecutive windows for series, random draws for cross sections
print('\nShare of draws: right family / tie / none / wrong'); out['need']={}
for n in ('DK coal 1999-2021 excl. 2019','UK national 1994-2025','UK technology x fuel','US eGRID 2023 plants'):
    t,_,D=T[n]; out['need'][n]={}
    for m in (1,2,3,5,8,12,20):
        if m>len(D): continue
        ser='national' in n or 'DK' in n
        idx=[np.arange(i,i+m) for i in range(len(D)-m+1)] if ser else [rng.choice(len(D),m,False) for _ in range(1500)]
        q=[verdict(fit(D[i])) for i in idx]; z=[np.mean([x==t for x in q]),np.mean([x=='tie' for x in q]),np.mean([x=='none' for x in q]),np.mean([x in 'ABC' and x!=t for x in q])]
        out['need'][n][m]=list(map(float,z)); print(f' {n:30s} m={m:2d} draws={len(idx):4d} ',' / '.join(f'{100*x:5.1f}' for x in z))
# the earlier plausibility-band method on single observations
print('\nEarlier band method, one observation at a time (true rule absent from its 5 candidates): share with at least one false match')
for n,(t,v,D) in T.items():
    F,P,H,s=D.T; a=H/(s*F); b=P/((1-s)*F); c=(1-s)*H/(s*P)
    M=((a>.85)&(a<.92))|((a>.99)&(a<1.01))|((b>.33)&(b<.55))|((c>.98)&(c<1.02))|((c>4)&(c<10)); out[n]['band_false']=float(M.mean()); print(f' {n:32s}{100*M.mean():5.1f}%')
# UK deviation from c=2
u=T['UK technology x fuel'][2]; F,P,H,s=u.T; c=(1-s)*H/(s*P); print('\nUK cell-level implied c: median %.3f, 5-95%% %.2f to %.2f, within 5%% of 2: %.0f%%'%(np.median(c),*np.percentile(c,[5,95]),100*np.mean(abs(c/2-1)<.05)))
u=T['UK national 1994-2025'][2]; F,P,H,s=u.T; c=(1-s)*H/(s*P); print('UK national implied c: %.3f to %.3f'%(c.min(),c.max()))
# Gulf: water volume replaces heat, constant heat per m3 is absorbed in the parameter. Dubai only (2 years published totals)
G=np.array([[E/.20196,E1/i,V,E2/E] for E1,E2,i,V in((19511292,2988851,.4178,123090*4546.09),(18146957,3154964,.4041,121006*4546.09)) for E in[E1+E2]])
o=fit(np.c_[G[:,0],G[:,1],G[:,2]*.07,G[:,3]]); print('\nDubai 2019-2020:',{k:(round(float(x[0]),3),round(float(x[1])*100,2)) for k,x in o.items()},verdict(o))
json.dump(out,open('data/validate.json','w'),indent=1)
