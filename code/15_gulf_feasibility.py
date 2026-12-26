"""Feasibility probe: do the published Gulf splits hold any one-parameter family constant? Water volume stands in for heat (constant heat per m3 is absorbed by the parameter)."""
import numpy as np
exec(open('code/12_validate_inverse.py').read().split("T={")[0])
Y=[2021,2022,2023,2024,2025]
P=np.array([92567,94506,101162,104519,107847.]); Pf=np.array([80208,71494,61714,58513,58523.])
V=np.array([1237.05,1202.98,1180.81,1171.86,1213.85]); Vt=np.array([1033,873,723,696,665.])
ep=np.array([231,251,227,243,187.]); ew=np.array([16.4,10.6,8.9,6.4,10.6]); T_=np.array([41.5,36.4,32.0,31.7,33.5])
Ep=ep*P/1e6; Ew=ew*V/1e3; print('Abu Dhabi: power Mt',Ep.round(2),'water Mt',Ew.round(2),'\n closure sum/published total',((Ep+Ew)/T_).round(3)); s=Ew/(Ep+Ew); print(' water share %',(100*s).round(1))
print(' t per m3 thermal water (kg)',(Ew/Vt*1e3).round(1))
f=lambda o:' '.join(f'{k}: RMSE {o[k][1]*100:.2f} pp' for k in 'ABC')
for n,p,v in(('all power, all water',P,V),('fossil power, thermal water',Pf,Vt)):
    o=fit(np.c_[(Ep+Ew)/.202*1e3,p,v*50,s]); print(' ',n,f(o),'| preset',verdict(o),'| relative',rel(o))
import re
D={2019:(19.511292,2.988851,.4178,123090),2020:(18.146957,3.154964,.4041,121006)}
W={}
for l in open('data/gulf/dewa2024_water.txt',encoding='utf-8').read().split('\n'):
    m=re.match(r'\s*(20\d\d)\s+(\d+)\s+([\d,]+)',l)
    if m: W[int(m[1])]=float(m[3].replace(',',''))
print('Dubai MIG',W)
for y,a,b,c in((2021,21.73,2.74,.4293),(2022,21.47,3.04,.4035),(2023,22.45,3.18,.3979),(2024,23.74,3.09,.4045)):
    if y in W: D[y]=(a,b,c,W[y])
A=np.array([[a+b,a/c,w*4.54609e-3,b/(a+b)] for a,b,c,w in D.values()]); print('Dubai',list(D),'share %',(100*A[:,3]).round(1),'kg/m3',(A[:,3]*A[:,0]/A[:,2]*1e3).round(2))
o=fit(np.c_[A[:,0]/.202,A[:,1],A[:,2]*70/1e3,A[:,3]]); print(' ',f(o),'| preset',verdict(o),'| relative',rel(o))
