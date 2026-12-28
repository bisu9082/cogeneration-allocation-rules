"""SI: threshold sensitivity, and the condition under which the three families coincide (F = H/a + P/b, c = a/b)."""
import json,io,contextlib,numpy as np
m={'__name__':'lib'}; exec(open('code/27_fig2_fig3.py').read(),m); fit,T=m['fit'],m['T']; J=json.load(open('data/confirm_panels.json')); rng=np.random.default_rng(30)
def rl(o,cap,ra):
    k=sorted('ABC',key=lambda f:o[f][1]); return 'NONE' if o[k[0]][1]>cap else k[0] if o[k[0]][1]<ra*o[k[1]][1] else 'TIE'
ex={'__name__':'x'}; s=open('code/13_validate_extra.py').read()
with contextlib.redirect_stdout(io.StringIO()): exec(s[:s.index("names=sorted")],ex)
SEC={u:np.array([q[2:] for q in ex['S'] if q[0]==u]) for u in sorted({q[0] for q in ex['S']})}
US=np.array([[float(z) for z in r[3:7]] for r in J['US']]); yy=np.array([int(r[1]) for r in J['US']])
CONF=[('C',np.array(J['DE'])),('C',np.array(J['DEG'])),('C',np.array(J['SE'])),('C',np.array(J['SE2'])),('A',US[yy<2004]),('C',US[yy>=2004])]
DEV=[('A',T['DK coal 1999-2021'][2]),('A',T['DK coal 1999-2021 excl. 2019'][2]),('C',T['UK national 1994-2025'][2]),('C',T['UK technology x fuel'][2]),('C',T['US eGRID 2023 plants'][2])]
UKN=T['UK national 1994-2025'][2]; WIN=[('C',UKN[i:i+5]) for i in range(len(UKN)-4)]
G={'confirm':CONF,'development':DEV,'sectors':[('C',d) for d in SEC.values()],'UK runs of 5':WIN}
O={k:[(t,fit(d)) for t,d in v] for k,v in G.items()}
# simulation primary cell
BASE={'Denmark':(1,m['get']('DK coal',m['yr'](1999,2025))),'UK national':(1,UKN),'UK technology':(0,T['UK technology x fuel'][2]),'UK sectors':(0,np.vstack(list(SEC.values()))),'US plants':(0,T['US eGRID 2023 plants'][2]),'Germany all':(1,CONF[0][1]),'Germany public':(1,CONF[1][1]),'Sweden':(1,CONF[2][1]),'US 1997-2008':(0,US)}
sh=lambda f,k,F,P,H:np.clip(H/(k*F) if f=='A' else 1-P/(k*F) if f=='B' else H/(H+k*P),0,1); K={'A':[.8,.9,1.25,2.],'B':[.35,.4,.45,.5,.55],'C':[1.,1.5,2.,3.,5.]}; sim=[]
for b,(ser,D) in BASE.items():
    for f in 'ABC':
        for k in K[f]:
            q=sh(f,k,*D[:,:3].T)
            if np.mean((q>.02)&(q<.98))<.8: continue
            E=np.c_[D[:,:3],q]
            for _ in range(200):
                n=min(10,len(E)); i=np.arange(n)+rng.integers(0,len(E)-n+1) if ser else rng.choice(len(E),n,False); d=E[i]*(1+.01*rng.standard_normal((n,4))); sim.append((b,f,fit(d)))
def cnt(L,c,r): 
    q=[(t,rl(o,c,r)) for t,o in L]; return [sum(a==t for t,a in q),sum(a=='TIE' for t,a in q),sum(a=='NONE' for t,a in q),sum(a in 'ABC' and a!=t for t,a in q)]
def simr(c,r):
    z=[]
    for f in 'ABC':
        w=[]
        for b in BASE:
            q=[rl(o,c,r) for B,g,o in sim if B==b and g==f]
            if q: w.append([np.mean([a==f for a in q]),np.mean([a in 'ABC' and a!=f for a in q])])
        z.append(100*np.mean(w,0))
    return [[round(float(v),1) for v in a] for a in z]
out={'thr':[]}; print('cap ratio | right/tie/none/wrong: '+' | '.join(G)+' | sim right,wrong A B C')
for c,r in((.05,.5),(.03,.5),(.04,.5),(.07,.5),(.10,.5),(.05,.3),(.05,.4),(.05,.6),(.05,.7),(.05,.8)):
    row=dict(cap=c,ratio=r,**{k:cnt(O[k],c,r) for k in G},sim=simr(c,r)); out['thr'].append(row); print(c,r,{k:row[k] for k in G},row['sim'])
# comparison: always name the family with the smallest RMSE, no limit and no TIE
row=dict(cap=None,ratio=1.0,**{k:cnt(O[k],9e9,1.) for k in G},sim=simr(9e9,1.)); out['smallest']=row; print('smallest RMSE',{k:row[k] for k in G},row['sim'])
# coincidence condition
print('\nresidual of F = H/a + P/b (relative), true-rule verdict rate')
out['plane']={}; S=json.load(open('data/simulate.json'))['by_panel']
for b,(ser,D) in BASE.items():
    F,P,H=D[:,:3].T; X=np.c_[H/F,P/F]; co,*_=np.linalg.lstsq(X,np.ones(len(F)),rcond=None); e=float(np.sqrt(np.mean((X@co-1)**2))); r=[S[b][f][0] for f in 'ABC']; out['plane'][b]=[e,*r]; print(f'{b:16s} {100*e:6.2f}%  a={1/co[0]:.2f} b={1/co[1]:.2f}  right A/B/C {[round(100*x) for x in r]}')
a=np.array(list(out['plane'].values())); rk=lambda v:np.array([(np.sum(v<x)+np.sum(v<=x)+1)/2 for x in v]); print('Spearman',[round(float(np.corrcoef(rk(a[:,0]),rk(a[:,i]))[0,1]),2) for i in(1,2,3)]); sp=json.load(open('data/spread.json')); v=[sp[k] for k in out['plane']]; print('Spearman of P/H spread',[round(float(np.corrcoef(rk(np.array(v)),rk(a[:,i]))[0,1]),2) for i in(1,2,3)])
# exact check: build F on the plane -> all three fit perfectly
P=rng.uniform(1,5,30);H=rng.uniform(1,5,30);F=H/.9+P/.45; print('on plane, rmse',[f"{fit(np.c_[F,P,H,H/(.9*F)])[f][1]:.1e}" for f in 'ABC'],'c',round(float(fit(np.c_[F,P,H,H/(.9*F)])['C'][0]),3))
json.dump(out,open('data/sensitivity.json','w'),indent=1)
# Dubai: total water includes membrane plants; remove assumed RO output at full capacity (sites of 23 and 40 MIGD, the latter commissioned in 2021)
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(open('code/15_gulf_feasibility.py').read(),g)
A=g['A']; M=4.54609e-3*365
for n,ro in(("none",[0]*6),("23",[23*M]*6),("23+40 from 2021",[23*M]*2+[63*M]*4),("23+40 from 2022",[23*M]*3+[63*M]*3)):
    D=np.c_[A[:,0]/.202,A[:,1],(A[:,2]-np.array(ro))*.07,A[:,3]]; o=fit(D); print('Dubai RO',n,rl(o,.05,.5),{f:round(100*float(o[f][1]),2) for f in 'ABC'})
