import json,csv,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
src=open('code/16_confirm.py').read(); exec(open('code/12_validate_inverse.py').read().split("T={")[0]); exec(src[src.index('def rule'):src.index("N='data")])
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('code/15_gulf_feasibility.py').read())
AD=np.c_[(Ep+Ew)/.202*1e3,Pf,Vt*50,s]; DU=np.c_[A[:,0]/.202,A[:,1],A[:,2]*70/1e3,A[:,3]]
gu={'Abu Dhabi 2021-2025':AD,'Dubai 2019-2024':DU}; gf={k:fit(v) for k,v in gu.items()}
for k,v in gf.items(): print(k,rule(v,len(gu[k])),{f:round(float(v[f][1])*100,2) for f in 'ABC'})
json.dump({k:dict(verdict=rule(v,len(gu[k])),rmse={f:float(v[f][1]) for f in 'ABC'}) for k,v in gf.items()},open('data/gulf_frozen_rule.json','w'),indent=1)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#898781','xtick.color':'#52514e','ytick.color':'#52514e','axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlelocation':'left'})
C={'A':'#2a78d6','B':'#eb6834','C':'#1baf7a'};MK={'A':'o','B':'s','C':'D'}; r=json.load(open('data/confirm.json')); p=json.load(open('data/confirm_panels.json')); v0=json.load(open('data/validate.json'))
fig,ax=plt.subplots(2,2,figsize=(9.4,7.8)); a,b,c,d=ax.flat
cc=lambda D:[(1-x[3])*x[2]/(x[3]*x[1]) for x in D]; gr='#52514e'
for D,y,m,l,doc in((p['DE'],range(2003,2025),'D','Germany',2),(p['SE2'],range(2014,2021),'s','Sweden, alternative method',2.25),(p['SE'],range(2014,2021),'o','Sweden, energy method',1)):
    y=list(y); a.plot([y[0]-.4,y[-1]+.4],[doc,doc],color='#898781',ls='--',lw=1); a.plot(y,cc(D),m,color=C['C'],ms=6,mec='white',mew=.8)
a.text(2003,2.05,'Germany, documented 2.00',color=gr); a.text(2020.4,2.33,'Sweden, second method,\ndocumented 2.25',color=gr,ha='right'); a.text(2020.4,1.07,'Sweden, energy method,\ndocumented 1.00',color=gr,ha='right')
a.set_ylim(.8,2.62); a.set_ylabel('Implied weighting of power to heat, c'); a.set_title('(a) Germany and Sweden'); a.set_xticks([2005,2010,2015,2020,2024])
for nm,m in(('gas','o'),('other','s')):
    q=[(int(x[1]),x[-2]) for x in p['US'] if x[2]==nm]; b.plot([t+(-.12 if nm=='gas' else .12) for t,_ in q],[e for _,e in q],m,color=C['A'] if nm=='gas' else 'white',mec='white' if nm=='gas' else C['A'],mew=.8 if nm=='gas' else 1.3,ms=6 if nm=='gas' else 5,label='natural gas' if nm=='gas' else 'other gases')
b.plot([1996.5,2003.5],[.8,.8],color='#898781',ls='--',lw=1); b.axvline(2003.5,color='#898781',lw=.8); b.text(2003.3,.925,'documented: 0.80',color=gr,ha='right'); b.text(2003.7,.925,'documented: losses\nshared by output',color=gr,va='top')
b.set_ylim(.45,.95); b.set_ylabel('Implied heat efficiency (heat / fuel to heat)'); b.set_title('(b) United States: rule change in 2004'); b.legend(frameon=False,fontsize=7.8,loc='lower left'); b.set_xticks([1997,2000,2003,2006,2008])
L=[(k,l,r[k]['fit'],r[k]['true'],r[k]['verdict']) for k,l in(('DE total CHP 2003-2024','Germany, all CHP (22)'),('DE general supply 2003-2024','Germany, public supply (22)'),('SE energy method 2014-2020','Sweden, energy (7)'),('SE alternative method 2014-2020','Sweden, second (7)'),('US 1997-2003','US 1997-2003 (35)'),('US 2004-2008','US 2004-2008 (25)'))]
L+=[(k,l,gf[k],None,rule(gf[k],len(gu[k]))) for k,l in(('Abu Dhabi 2021-2025','Abu Dhabi (5)'),('Dubai 2019-2024','Dubai (6)'))]
for i,(k,l,f_,t,q) in enumerate(L):
    y=len(L)-1-i-(.5 if t is None else 0); c.axhline(y,color='#e1e0d9',lw=.8,zorder=0); c.text(135,y,q if q in('TIE','NONE') else 'named '+q,va='center',fontsize=7.8,color='#0b0b0b')
    for z in 'ABC':
        e=f_[z][1]*100; c.plot(e,y,MK[z],color=C[z],ms=6.5,mec='white',mew=.8,zorder=3)
        if z==t: c.plot(e,y,'o',ms=12.5,mfc='none',mec='#0b0b0b',mew=1.1,zorder=2)
c.set_yticks([len(L)-1-i-(.5 if x[3] is None else 0) for i,x in enumerate(L)]); c.set_yticklabels([x[1] for x in L]); c.set_xscale('log'); c.set_xlim(.01,110); c.set_ylim(-1.1,7.7); c.axvline(5,color='#898781',ls='--',lw=1); c.text(4.6,-1.0,'NONE above 5',color=gr,fontsize=7.5,ha='right'); c.set_xticks([.01,.1,1,10]); c.set_xticklabels(['0.01','0.1','1','10'])
c.set_xlabel('Best-fit error of heat or water share (percentage points)'); c.set_title('(c) Frozen rule on new sources and the Gulf')
h=[plt.Line2D([],[],marker=MK[f],color=C[f],ls='',ms=6.5,label=l) for f,l in(('A','A fixed heat efficiency'),('B','B fixed power efficiency'),('C','C fixed output weighting'))]+[plt.Line2D([],[],marker='o',mfc='none',mec='#0b0b0b',ls='',ms=10,label='documented')]
c.legend(handles=h,frameon=False,fontsize=7.5,ncol=2,loc='upper center',bbox_to_anchor=(.35,-.17))
x=np.array([.5,2.6]); d.fill_between(x,x*.8,x*1.2,color='#e1e0d9',alpha=.6,lw=0); d.plot(x,x,color='#898781',lw=1)
S=[(v0[k]['par'],v0[k]['fit'][v0[k]['true']][0],v0[k]['true'],0,l) for k,l in(('DK coal 1999-2021 excl. 2019','Denmark 200%'),('DK coal 2022-2025','Denmark 125%'),('UK national 1994-2025','UK'),('US eGRID 2023 plants','US eGRID'))]+[(r[k]['par'],r[k]['fit'][r[k]['true']][0],r[k]['true'],1,l) for k,l in(('DE total CHP 2003-2024','Germany'),('SE energy method 2014-2020','Sweden, energy'),('SE alternative method 2014-2020','Sweden, second'),('US 1997-2003','US to 2003'),('US 2004-2008','US from 2004 (tie)'))]
off={'Denmark 200%':(-8,5,'right'),'Germany':(-9,-4,'right'),'UK':(9,-8,'left'),'US from 2004 (tie)':(-6,9,'center'),'Sweden, energy':(9,-7,'left'),'Sweden, second':(9,-3,'left'),'US eGRID':(9,2,'left'),'Denmark 125%':(9,-9,'left'),'US to 2003':(9,-6,'left')}
for u,w,t,n,l in S:
    d.plot(u,w,MK[t],ms=7.5,color=C[t] if n else 'white',mec=C[t] if not n else 'white',mew=1.5 if not n else .8); o=off.get(l,(8,-3,'left')); d.annotate(l,(u,w),xytext=o[:2],textcoords='offset points',ha=o[2],fontsize=7.8,color='#0b0b0b')
d.set_xlim(.5,2.95); d.set_ylim(.5,2.75); d.set_xticks([.5,1,1.5,2,2.5]); d.set_yticks([.5,1,1.5,2,2.5]); d.set_xlabel('Documented constant'); d.set_ylabel('Implied constant'); d.set_title('(d) Constants recovered'); d.text(.56,2.7,'filled: new sources\nopen: development\nshaded: within 20%',ha='left',va='top',fontsize=7.5,color=gr)
fig.tight_layout(h_pad=2,w_pad=3.4); fig.savefig('figure/confirm.png',dpi=200); fig.savefig('figure/confirm.pdf')
