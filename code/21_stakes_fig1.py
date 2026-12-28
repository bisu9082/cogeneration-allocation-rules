"""Figure 1. (a) the inference problem; (b) fuel charged to one kWh under the seven rules that official issuers document, same plants."""
import json,csv,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
R=[r for r in csv.DictReader(open('data/valid_panels.csv'))]; J=json.load(open('data/confirm_panels.json'))
g=lambda p,y:[float(next(r for r in R if r['panel']==p and r['year']==y)[k]) for k in 'FPH']
US=[r for r in J['US'] if r[1]=='2008' and r[2]=='gas']; us=np.sum([[float(x) for x in r[3:6]] for r in US],0)
S={'Denmark, coal 2021':g('DK coal','2021'),'United Kingdom 2025':g('UK national','2025'),'Germany 2023':J['DE'][20][:3],'United States, gas 2008':list(us),'Sweden 2020':J['SE'][-1][:3]}
RU=[('A',.8,'EIA to 2003'),('A',1.25,'Denmark from 2022'),('A',2.,'Denmark to 2021'),('C',1.,'Sweden, energy'),('C',4/3,'eGRID'),('C',2.,'UK, Germany'),('C',2.25,'Sweden, second')]
out={}
for n,(F,P,H) in S.items():
    v={}
    for f,k,l in RU:
        s=H/(k*F) if f=='A' else H/(H+k*P)
        v[l]=(1-s)*F/P if 0<s<1 else None
    out[n]=v; ok=[x for x in v.values() if x]; print(n,'P/F %.2f H/F %.2f'%(P/F,H/F),{k:x and round(x,2) for k,x in v.items()},'max/min %.2f'%(max(ok)/min(ok)))
json.dump(out,open('data/stakes.json','w'),indent=1)
exec(open('code/figstyle.py').read())
C={'A':'#2a78d6','B':'#eb6834','C':'#1baf7a'}; gr='#52514e'
fig,(a,b)=plt.subplots(2,1,figsize=(W,6.9),gridspec_kw=dict(height_ratios=[1.1,1.2])); a.set_xlim(0,10); a.set_ylim(0,10); a.axis('off'); a.set_title('(a)',x=-.19)
def box(x,y,w,h,t,fc='#f4f3ef',ec='#898781',ls='-',wt='normal'): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.05,rounding_size=.12',fc=fc,ec=ec,lw=1,ls=ls)); a.text(x+w/2,y+h/2,t,ha='center',va='center',color='#0b0b0b',fontweight=wt)
def arr(x0,y0,x1,y1): a.annotate('',(x1,y1),(x0,y0),arrowprops=dict(arrowstyle='-|>',color='#52514e',lw=1.1))
box(.1,7.7,2.7,2.1,'Published totals\nfuel $F$, power $P$,\nheat or water $H$'); box(3.6,7.7,2.7,2.1,'Allocation rule\nmay not be stated',fc='white',ls='--'); box(7.1,7.7,2.7,2.1,'Published split\nshare $s$ to heat,\n$1-s$ to power')
arr(2.9,8.75,3.5,8.75); arr(6.4,8.75,7.0,8.75)
box(.1,5.15,9.7,1.2,'Inverse test: which family keeps its hidden constant the same across years or plants?',fc='#e9e8e3',wt='bold'); arr(1.45,7.6,1.45,6.45); arr(8.45,7.6,8.45,6.45)
for i,(f,t,e,ex,ev) in enumerate((('A','fixed heat efficiency','$s = H/(aF)$','boiler, 125%, 200%','tested on published data'),('B','fixed power efficiency','$s = 1-P/(bF)$','reference cycle','tested by simulation only'),('C','fixed output weighting','$s = H/(H+cP)$','energy, 2:1, exergy','tested on published data'))):
    x=.1+i*3.35; box(x,.15,3.0,3.75,'',fc='white',ec=C[f]); a.plot([x+.2],[3.25],{'A':'o','B':'s','C':'D'}[f],color=C[f],ms=6); a.text(x+.4,3.25,f,fontweight='bold',fontsize=9.5,va='center'); a.text(x+.72,3.25,t,va='center'); a.text(x+1.5,2.3,e,ha='center',va='center',fontsize=9.5); a.text(x+1.5,1.4,ex,ha='center',va='center',color=gr); a.text(x+1.5,.62,ev,ha='center',va='center',fontweight='bold' if f=='B' else 'normal',color='#0b0b0b' if f=='B' else gr); arr(x+1.5,5.05,x+1.5,4.0)
n=list(out); OLD=('Denmark to 2021','EIA to 2003')
for i,k in enumerate(n):
    y=len(n)-1-i; v=[x for x in out[k].values() if x]; u=[x for l,x in out[k].items() if x and l not in OLD]; b.plot([min(v),max(v)],[y,y],color='#d8d6cd',lw=1,zorder=1); b.plot([min(u),max(u)],[y,y],color='#a9a79e',lw=2.6,zorder=1)
    for (f,c,l) in RU:
        x=out[k][l]
        if x: b.plot(x,y,'o' if f=='A' else 'D',color=C[f] if l not in OLD else 'white',ms=6 if f=='A' else 5.5,mec='white' if l not in OLD else C[f],mew=.7 if l not in OLD else 1.2,zorder=2)
    b.text(max(v)+.06,y,f'\u00d7{max(u)/min(u):.2f} ({max(v)/min(v):.2f})',va='center',bbox=dict(fc='white',ec='none',pad=1.2))
for l,dy,t in (('EIA to 2003',1,'EIA to 2003\n80% heat'),('Sweden, energy',2,'Sweden, energy\nc = 1'),('eGRID',1,'eGRID\nc = 1.33'),('UK, Germany',1,'UK, Germany\nc = 2'),('Sweden, second',2,'Sweden, second\nc = 2.25'),('Denmark from 2022',1,'Denmark from 2022\n125% heat'),('Denmark to 2021',1,'Denmark to 2021\n200% heat')):
    x=out['Sweden 2020'][l] or 1; ty=-.42 if dy==1 else -1.12; b.plot([x,x],[-.13,ty+.02],color='#a9a79e',lw=.7,zorder=0); b.text(x+{'EIA to 2003':.02,'UK, Germany':-.07}.get(l,0),ty,t,bbox=dict(fc='white',ec='none',pad=.6),zorder=1,ha='center',va='top',fontsize=SM,color=gr,linespacing=1.05)
b.set_yticks(range(len(n))); b.set_yticklabels(n[::-1]); b.set_ylim(-1.85,len(n)-.4); b.set_xlim(0.8,4.1); b.set_xlabel('Fuel charged to one unit of electricity'); b.set_title('(b)',x=-.19); b.vlines([1,1.5,2,2.5,3,3.5,4],-.25,len(n)-.4,color='#e1e0d9',lw=.6,zorder=0)
h=[plt.Line2D([],[],marker='o',ls='',color=C['A'],ms=6,label='A fixed heat efficiency'),plt.Line2D([],[],marker='D',ls='',color=C['C'],ms=5.5,label='C fixed output weighting'),plt.Line2D([],[],marker='o',ls='',color='white',mec=C['A'],mew=1.2,ms=6,label='withdrawn rule')]; b.legend(handles=h,frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.4,-.14))
fig.tight_layout(h_pad=1.2); save(fig,'fig1')
