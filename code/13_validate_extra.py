"""Exploratory relative criterion (winner RMSE < half the runner-up; chosen AFTER seeing 12), tested on a table not used there; aggregation bias from real plants."""
import io,contextlib,json,re,sys,numpy as np,openpyxl,csv,warnings; warnings.filterwarnings('ignore')
src=open('code/12_validate_inverse.py').read().split("out={}")[0]; exec(src)
rng=np.random.default_rng(7)
# held-out: DUKES 7.4.A sectors
blk=None;hdr=None;B={}
for r in openpyxl.load_workbook('data/valid/DUKES_7.4.xlsx',data_only=True)['7.4.A'].iter_rows(values_only=True):
    n=str(r[0]).strip() if r[0] else ''
    if n=='Column1': hdr=[str(x)[:4] for x in r[1:]];continue
    if hdr is None or not n: continue
    if '(' in n and ('GWh' in n or 'MW' in n): blk=n
    if n.startswith('Total') or blk is None or n==blk: continue
    n=re.sub(r'\s*\[.*?\]','',n)
    for y,v in zip(hdr,r[1:]): B[blk,n,y]=v
k=lambda s:next(b for b in {b for b,_,_ in B} if b.startswith(s))
P_,H_,E_,Q_=k('Electrical output'),k('Heat output'),k('Fuel used to generate elec'),k('Fuel used to generate heat')
S=[]
for (b,n,y),v in B.items():
    if b!=P_: continue
    try: p,h,fe,fh=[float(B[q,n,y]) for q in(P_,H_,E_,Q_)]
    except (TypeError,ValueError,KeyError): continue
    if min(p,h,fe,fh)>0: S.append((n,int(y),fe+fh,p,h,fh/(fe+fh)))
names=sorted({s[0] for s in S}); print('UK sectors',len(names),'rows',len(S))
f=lambda o:' '.join(f'{k}:{o[k][0]:.2f}/{o[k][1]*100:.2f}' for k in 'ABC')
res={}
D=np.array([s[2:] for s in S]); o=fit(D); print(' pooled',f(o),'| fixed criterion',verdict(o),'| relative',rel(o)); res['sector_pooled']=[verdict(o),rel(o)]
cnt={'fixed':[],'relative':[]}
for n in names:
    d=np.array([s[2:] for s in S if s[0]==n])
    if len(d)<10: continue
    o=fit(d); cnt['fixed'].append(verdict(o)); cnt['relative'].append(rel(o)); print(f'  {n[:46]:46s} n={len(d):2d}',f(o),verdict(o),rel(o))
from collections import Counter
print(' by sector:',{k:dict(Counter(v)) for k,v in cnt.items()}); res['by_sector']={k:dict(Counter(v)) for k,v in cnt.items()}
print('\nRelative criterion on the panels of 12:'); res['relative_main']={}
for n,(t,v,D) in T.items(): o=fit(D); res['relative_main'][n]=rel(o); print(f' {n:32s} true {t} -> {rel(o)}')
print('\nSmall samples, relative criterion: right / tie / wrong'); res['need_rel']={}
for n in ('DK coal 1999-2021 excl. 2019','UK national 1994-2025','UK technology x fuel','US eGRID 2023 plants'):
    t,_,D=T[n]; ser='national' in n or 'DK' in n; res['need_rel'][n]={}
    for m in (2,3,5,8,12,20):
        idx=[np.arange(i,i+m) for i in range(len(D)-m+1)] if ser else [rng.choice(len(D),m,False) for _ in range(1500)]
        q=[rel(fit(D[i])) for i in idx]; z=[float(np.mean([x==t for x in q])),float(np.mean([x=='tie' for x in q]))]; z.append(1-sum(z)); res['need_rel'][n][m]=z
        print(f' {n:30s} m={m:2d}',' / '.join(f'{100*x:5.1f}' for x in z))
# aggregation bias: real plants, one exact rule, summed to states
ws=openpyxl.load_workbook('data/valid/egrid2023.xlsx',read_only=True,data_only=True)['PLNT23']; it=ws.iter_rows(values_only=True); next(it); ix={c:i for i,c in enumerate(next(it))}
st={str(r[ix['ORISPL']]):r[ix['PSTATABB']] for r in it}
E=[(st[r['unit']],)+tuple(float(r[c]) for c in 'FPHs') for r in R if r['panel']=='US eGRID plants']
g={}
for s_,F,P,H,s in E: a=g.setdefault(s_,np.zeros(4)); a+= [F,P,H,F*s]
G=np.array([[a[0],a[1],a[2],a[3]/a[0]] for a in g.values()]); c=(1-G[:,3])*G[:,2]/(G[:,3]*G[:,1])
tot=sum(g.values()); ct=(tot[0]-tot[3])*tot[2]/(tot[3]*tot[1])
o=fit(G); print(f'\neGRID plants summed to {len(G)} states: implied c {c.min():.2f} to {c.max():.2f}, median {np.median(c):.2f}; national total {ct:.2f}; plant rule 1.33;',f(o),verdict(o),rel(o))
res['agg']=dict(states=c.tolist(),national=float(ct),verdict=verdict(o),relative=rel(o)); json.dump(res,open('data/validate_extra.json','w'),indent=1)
