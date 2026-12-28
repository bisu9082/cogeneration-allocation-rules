"""Added 2026-12-26 after the full read-through. (1) Is a constant share of fuel a better description than the best family in any panel?
(2) What does the frozen rule return when a constant share is imposed on real F, P, H? The frozen rule itself is not changed."""
import json,csv,re,numpy as np
exec(open('code/12_validate_inverse.py').read().split("T={")[0])
s0=open('code/16_confirm.py').read(); exec(s0[s0.index('def rule'):s0.index("N='data")])
J=json.load(open('data/confirm_panels.json')); R=[r for r in csv.DictReader(open('data/valid_panels.csv'))]
g=lambda k:np.array([[float(r[c]) for c in 'FPHs'] for r in R if r['panel']==k]); yr=lambda k:np.array([int(float(r['year'])) for r in R if r['panel']==k])
dk,dy=g('DK coal'),yr('DK coal'); us=np.array([r[3:7] for r in J['US']],float); uy=np.array([int(r[1]) for r in J['US']])
P={'Denmark 1999-2021':dk[(dy>=1999)&(dy<2022)],'Denmark 1999-2021 without 2019':dk[(dy>=1999)&(dy<2022)&(dy!=2019)],'UK national':g('UK national'),'UK technology':g('UK technology'),'US eGRID plants':g('US eGRID plants'),
 'Germany all plants':np.array(J['DE']),'Germany public supply':np.array(J['DEG']),'Sweden energy method':np.array(J['SE']),'Sweden second method':np.array(J['SE2']),'US EIA 1997-2003':us[uy<2004],'US EIA 2004-2008':us[uy>=2004]}
out={}
print(f"{'panel':32s}  n  verdict  best RMSE  constant-share RMSE  ratio | imposed constant share 20..70 %")
for n,D in P.items():
    o=fit(D); b=min(o[k][1] for k in 'ABC'); c=float(D[:,3].std()); im={}
    for sh in (.2,.3,.4,.5,.6,.7):
        X=D.copy(); X[:,3]=sh; im[str(sh)]=rule(fit(X),len(X))
    out[n]=dict(n=len(D),verdict=rule(o,len(D)),best=float(b),constant=c,imposed=im)
    print(f"{n:32s}{len(D):4d}  {out[n]['verdict']:5s} {b*100:8.2f} {c*100:12.2f} {b/c:12.3f} | "+' '.join(im.values()))
s=open('code/15_gulf_feasibility.py',encoding='utf-8').read(); import io,contextlib
G={}
with contextlib.redirect_stdout(io.StringIO()): exec(s,G)
ab=np.c_[(G['Ep']+G['Ew']),G['Pf'],G['Vt'],G['s']]; du=G['A']
for n,D in (('Abu Dhabi',ab),('Dubai',du)):
    X=np.c_[D[:,0]/.202,D[:,1:]]
    o=fit(np.c_[X[:,0]*(1e3 if n=='Abu Dhabi' else 1),X[:,1],X[:,2]*(50 if n=='Abu Dhabi' else .07),X[:,3]]); b=min(o[k][1] for k in 'ABC'); c=float(D[:,3].std()); out[n]=dict(n=len(D),verdict=rule(o,len(D)),best=float(b),constant=c)
    print(n,out[n])
json.dump(out,open('data/constant_share.json','w'),indent=1)
