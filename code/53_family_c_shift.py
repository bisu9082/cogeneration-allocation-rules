"""Family C on totals: the shift of the share equals a weighted covariance (SI S1.4), checked on state and national totals of the eGRID plants."""
import json,csv,numpy as np,openpyxl
exec(open('code/12_validate_inverse.py').read().split("T={")[0])
R=[r for r in csv.DictReader(open('data/valid_panels.csv')) if r['panel']=='US eGRID plants']
ws=openpyxl.load_workbook('data/valid/egrid2023.xlsx',read_only=True,data_only=True)['PLNT23']; it=ws.iter_rows(values_only=True); next(it); ix={c:i for i,c in enumerate(next(it))}; st={str(r[ix['ORISPL']]):r[ix['PSTATABB']] for r in it}
F,P,H=np.array([[float(r[c]) for c in 'FPH'] for r in R]).T; S=np.array([st[r['unit']] for r in R]); names=sorted(set(S)); out={}
def part(m,c):
    D=H[m]+c*P[m]; w=D/D.sum(); r=F[m]/D; s=H[m]/D; Er=(w*r).sum(); cov=(w*(r-Er)*(s-(w*s).sum())).sum()
    agg=(s*F[m]).sum()/F[m].sum(); own=H[m].sum()/D.sum(); ci=(1-agg)*H[m].sum()/(agg*P[m].sum())
    return agg-own,cov/Er,ci/c-1
al=np.ones(len(F),bool); single=[n for n in names if (S==n).sum()==1]
for c in (1.,1.5,2.,3.,5.):
    q=np.array([part(S==n,c) for n in names]); nat=part(al,c); k=np.array([n not in single for n in names])
    G=np.array([[F[S==n].sum(),P[S==n].sum(),H[S==n].sum(),(F*H/(H+c*P))[S==n].sum()/F[S==n].sum()] for n in names]); fc=fit(G)['C'][0]/c-1
    out[str(c)]=dict(identity_error=float(np.abs(np.r_[q[:,0],nat[0]]-np.r_[q[:,1],nat[1]]).max()),states=int(k.sum()),negative=int((q[k,1]<0).sum()),positive=int((q[k,1]>0).sum()),shift_lo=float(q[:,1].min()),shift_hi=float(q[:,1].max()),national_shift=float(nat[1]),national_const=float(nat[2]),fit_const=float(fc),sign_ok=bool(np.all(np.sign(q[k,1])==-np.sign(q[k,2]))))
    print(c,out[str(c)])
from math import inf
lo,hi=1.,5.
for _ in range(60):
    m=(lo+hi)/2; lo,hi=(m,hi) if part(al,m)[1]<0 else (lo,m)
out['national_zero']=m; print('national covariance is zero at c =',m,'single-plant states',single)
json.dump(out,open('data/family_c_shift.json','w'),indent=1)
