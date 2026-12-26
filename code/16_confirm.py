"""Confirmation run. Decision rule and panels are those of PROTOCOL_v1.md; nothing here may change them."""
import re,csv,json,numpy as np
exec(open('code/12_validate_inverse.py').read().split("T={")[0])
def rule(o,n):
    if n<5: return 'untestable'
    k=sorted('ABC',key=lambda f:o[f][1])
    if o[k[0]][1]>.05: return 'NONE'
    return k[0] if o[k[0]][1]<.5*o[k[1]][1] else 'TIE'
N='data/valid/new/'; num=lambda x: float(x.replace('.','').replace(',','.'))
# Germany
def de(sec,lab,occ=0):
    L=open(N+'de24.txt',encoding='utf-8').read().split('\n'); i=max(j for j,l in enumerate(L) if l.strip().startswith(sec)); 
    r=[l for l in L[i:i+45] if l.strip().startswith(lab)][occ]; v=re.sub(r'^.*?(TWh|PJ)','',r).split(); return [num(x) for x in v if x!='n/a']
Y=range(2003,2025)
a=[de('5.1','KWK-Stromerzeugung (netto)'),de('5.1','KWK-Wärmeerzeugung (netto)'),de('5.1','Brennstoffeinsatz KWK-Strom'),de('5.1','Brennstoffeinsatz KWK-Wärme')]
g=[de('5.3','Insgesamt',0),de('5.3','Insgesamt',1),de('5.3','Insgesamt',2),de('5.3','zur KWK-Stromerzeugung')]
print([len(x) for x in a+g]); 
DE=np.array([[(e+h)/3.6,p,w,h/(e+h)] for p,w,e,h in zip(*a)]); DEG=np.array([[f/3.6,p,w,1-e/f] for p,w,f,e in zip(*g)])
# Sweden: P gross, H, F_el, F_heat, alternative-method power share %
SE_={2014:(7410,22048,8809,26243,39.6),2015:(7843,23408,9217,27512,39.5),2016:(9122,25570,10597,29707,41.0),2017:(9018,25930,10611,30512,40.4),2018:(9126,25427,10663,29712,41.1),2019:(9247,26497,10926,31405,40.5),2020:(6715,22269,8011,26567,37.0)}
SE=np.array([[fe+fh,p,h,fh/(fe+fh)] for p,h,fe,fh,_ in SE_.values()]); SE2=np.array([[fe+fh,p,h,1-x/100] for p,h,fe,fh,x in SE_.values()])
# United States
T_=open(N+'epa2008.txt').read()
def us(title,heads):
    L=T_[T_.rindex(title):].split('\n'); out={}; cur=None
    for l in L[:260]:
        for k,h in heads.items():
            if re.match(h,l.strip()): cur=k
        if 'Notes:' in l and out and cur=='ind': 
            if len([1 for k in out if k[0]=='ind'])>=12: break
        m=re.match(r'\s*(\d{4})[.\s]*\s+(\S.*)',l)
        if m and cur and (cur,int(m[1])) not in out: out[cur,int(m[1])]=[float(x.replace(',','')) if re.match(r'-?[\d,]+$',x) else 0. for x in m[2].split()]
    return out
H1={'x':r'(Total|Electricity Gen)','ele':r'Combined Heat and Power, Electric','com':r'Combined Heat and Power, Comm','ind':r'Combined Heat and Power, Ind'}; H2={'x':r'Total','ele':r'Electric Power','com':r'Commercial','ind':r'Industrial'}
def last(t): return [m.start() for m in re.finditer(re.escape(t),T_)][-1]
G=us('Net Generation by Energy Source by Type of Producer, 1997',H1); U=us('Useful Thermal Output by Energy Source by Combined Heat and Power Producers, 1997',H1); FE=us('Consumption of Fossil Fuels for Electricity Generation by Type of Power Producer, 1997',H1); FH=us('Consumption of Fossil Fuels for Useful Thermal Output by Type of Combined Heat and',H2)
print('US rows',G['ele',1997][2],G['com',2000][2],G['ind',2005][2],G['ind',2005][3],'|',U['ind',2005][2],FE['ind',2005][2],FH['ind',2005][2],[len([k for k in d if k[0]!='x']) for d in(G,U,FE,FH)])
u1,u2,lost=[],[],0; rows=[]
for s in('ele','com','ind'):
    for y in range(1997,2009):
        for nm,gi,ui,fi,cf in(('gas',2,2,2,1.027),('other',3,3,3,1.)):
            k=(s,y); fe,fh=FE[k][fi]*cf,FH[k][fi]*cf      # billion Btu
            P,H=G[k][gi]*3.412,U[k][ui]   # GWh and billion Btu; the printed million-Btu header of other gases is billion Btu in size
            if min(fe,fh,P,H)<=0 or fe+fh<1000: lost+=1; continue
            r=[fe+fh,P,H,fh/(fe+fh)]; (u1 if y<2004 else u2).append(r); rows.append((s,y,nm,*r,H/fh,P/fe))
print('US cells left out:',lost); 
for r in rows[:4]+rows[-4:]: print('  ',r[:3],[round(x,3) for x in r[3:]])
P_={'DE total CHP 2003-2024':('C',2.0,DE),'DE general supply 2003-2024':('C',2.0,DEG),'SE energy method 2014-2020':('C',1.0,SE),'SE alternative method 2014-2020':('C',2.25,SE2),'US 1997-2003':('A',.8,np.array(u1)),'US 2004-2008':('C',1.0,np.array(u2))}
res={}; print(f"\n{'panel':34s} n  documented | A a/RMSEpp | B b/RMSEpp | C c/RMSEpp | verdict | constant within 20 %")
for n,(t,v,D) in P_.items():
    o=fit(D); q=rule(o,len(D)); ok='' if q not in 'ABC' else str(abs(o[q][0]/v-1)<=.2 and q==t)
    res[n]=dict(n=len(D),true=t,par=v,fit={k:list(map(float,x)) for k,x in o.items()},verdict=q,const_ok=ok); print(f"{n:34s}{len(D):3d} {t} {v:.2f} | "+' | '.join(f'{o[k][0]:.3f}/{o[k][1]*100:.2f}' for k in 'ABC')+f' | {q} | {ok}')
json.dump(res,open('data/confirm.json','w'),indent=1); json.dump(dict(DE=DE.tolist(),DEG=DEG.tolist(),SE=SE.tolist(),SE2=SE2.tolist(),US=[list(map(str,r[:3]))+list(map(float,r[3:])) for r in rows]),open('data/confirm_panels.json','w'))
