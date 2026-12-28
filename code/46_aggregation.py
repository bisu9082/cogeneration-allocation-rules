"""Summation of plants that share one rule, and the effect of capping shares at 0 and 1. Replaces the aggregation part of 18_simulate.py in the article (added 2026-12-26 after a co-author's review of the draft)."""
import json,csv,numpy as np,openpyxl
exec(open('code/12_validate_inverse.py').read().split("T={")[0]); src=open('code/16_confirm.py').read(); exec(src[src.index('def rule'):src.index("N='data")])
R=[r for r in csv.DictReader(open('data/valid_panels.csv')) if r['panel']=='US eGRID plants']
ws=openpyxl.load_workbook('data/valid/egrid2023.xlsx',read_only=True,data_only=True)['PLNT23']; it=ws.iter_rows(values_only=True); next(it); ix={c:i for i,c in enumerate(next(it))}; st={str(r[ix['ORISPL']]):r[ix['PSTATABB']] for r in it}
X=np.array([[float(r[c]) for c in 'FPH'] for r in R]); S=np.array([st[r['unit']] for r in R]); rng=np.random.default_rng(20261226)
R_={'A':[.8,.9,1.25,2.],'B':[.35,.4,.45,.5,.55],'C':[1.,1.5,2.,3.,5.]}
raw=lambda f,k,X: X[:,2]/(k*X[:,0]) if f=='A' else 1-X[:,1]/(k*X[:,0]) if f=='B' else X[:,2]/(X[:,2]+k*X[:,1])
def tot(X,S,s):
    n=sorted(set(S)); return np.array([[*X[S==q].sum(0),(s*X[:,0])[S==q].sum()/X[S==q,0].sum()] for q in n])
bad=X[:,1]+X[:,2]>X[:,0]; out=dict(impossible=int(bad.sum()),plants=len(X),fuel_share=float(X[bad,0].sum()/X[:,0].sum()),max_HF=float((X[:,2]/X[:,0]).max()),rows={})
print('plants whose power and heat exceed fuel:',bad.sum(),'fuel share',out['fuel_share'],'max H/F',out['max_HF'],'states',len(set(S)),len(set(S[~bad])))
print('rule | same rule, no cap | cap at 0 and 1: share capped, verdict, bias | cap, impossible plants removed | constants vary 5% sd, no cap | sets of 10 totals, 1% noise, no cap right/tie/none/wrong')
for f in 'ABC':
    for k in R_[f]:
        s=raw(f,k,X); r={}
        def put(n,G):
            o=fit(G); r[n]=dict(verdict=rule(o,len(G)),const=float(o[f][0]),bias=float(o[f][0]/k-1),rmse=float(o[f][1]))
        G=tot(X,S,s); put('plain',G); c=np.clip(s,0,1); put('cap',tot(X,S,c)); r['capped']=float(((s<0)|(s>1)).mean())
        m=~bad; sm=raw(f,k,X[m]); put('cap_possible',tot(X[m],S[m],np.clip(sm,0,1))); r['capped_possible']=float(((sm<0)|(sm>1)).mean())
        kk=k*(1+.05*rng.standard_normal(len(X))); put('vary',tot(X,S,raw(f,kk,X)))
        q=np.array([rule(fit(G[rng.choice(len(G),10,False)]*(1+.01*rng.standard_normal((10,4)))),10) for _ in range(1000)]); r['sets']=[float(np.mean(q==f)),float(np.mean(q=='TIE')),float(np.mean(q=='NONE')),float(np.mean((q!=f)&np.isin(q,list('ABC'))))]
        out['rows'][f'{f}|{k}']=r; g=lambda n:f"{r[n]['verdict']:4s} {100*r[n]['bias']:+6.1f}%"
        print(f"{f} {k:4.2f} | {g('plain')} rmse {100*r['plain']['rmse']:.3f} | {100*r['capped']:4.1f}% {g('cap')} | {100*r['capped_possible']:4.1f}% {g('cap_possible')} | {g('vary')} | "+'/'.join(f'{100*x:.1f}' for x in r['sets']))
json.dump(out,open('data/aggregation.json','w'),indent=1)
