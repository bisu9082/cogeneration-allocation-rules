"""Figures 2 and 3 for the manuscript. Every verdict uses the frozen rule of PROTOCOL_v1.md; nothing is refitted by hand."""
import json,csv,io,contextlib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open('code/12_validate_inverse.py').read().split("out={}")[0]); src=open('code/16_confirm.py').read(); exec(src[src.index('def rule'):src.index("N='data")])
exec(open('code/figstyle.py').read())
C={'A':'#2a78d6','B':'#eb6834','C':'#1baf7a'};MK={'A':'o','B':'s','C':'D'}; gr='#52514e'
word=lambda q:'named '+q if q in 'ABC' else {'untestable':'too few'}.get(q,q)
def errors(ax,L,xl):
    for i,(l,f_,t,q) in enumerate(L):
        y=len(L)-1-i; ax.axhline(y,color='#e1e0d9',lw=.8,zorder=0); ax.text(1.03,y,word(q),va='center',fontsize=SM,transform=ax.get_yaxis_transform())
        near=abs(np.log10(f_['A'][1]/f_['C'][1]))<.09; ab=not near and abs(np.log10(f_['A'][1]/f_['B'][1]))<.09
        for z in 'ABC':
            e=f_[z][1]*100; zero=e<.004; e=.0075 if zero else e
            if zero: ax.text(.0115,len(L)-1-i+.13,'0, exact fit',fontsize=SM,color=gr,va='bottom')
            y=len(L)-1-i+(near*len(L)/6*{'A':.17,'B':0,'C':-.17}[z])+(ab*{'A':.14,'B':-.14,'C':0}[z]); ax.plot(e,y,MK[z],color=C[z],ms=5.2,mec='white',mew=.8,zorder=3)
            if z==t: ax.plot(e,y,'o',ms=10.0,mfc='none',mec='#0b0b0b',mew=1.1,zorder=2)
    ax.set_yticks(range(len(L))); ax.set_yticklabels([x[0] for x in L][::-1]); ax.set_xscale('log'); ax.set_xlim(.005,110); ax.set_ylim(-.95,len(L)-.4+.1)
    ax.axvline(5,color='#898781',ls='--',lw=1); ax.text(4.4,-.78,'NONE above 5',color=gr,fontsize=SM,ha='right'); ax.set_xticks([.01,.1,1,10,100]); ax.set_xticklabels(['0.01','0.1','1','10','100']); ax.set_xlabel(xl)
    h=[plt.Line2D([],[],marker=MK[f],color=C[f],ls='',ms=5.2,label=l) for f,l in(('A','A fixed heat efficiency'),('B','B fixed power efficiency'),('C','C fixed output weighting'))]+([plt.Line2D([],[],marker='o',mfc='none',mec='#0b0b0b',ls='',ms=8.0,label='documented')] if L[0][2] else [])
    ax.legend(handles=h,frameon=False,fontsize=SM,ncol=2,loc='upper center',bbox_to_anchor=(.38,-.17),columnspacing=1.2,handletextpad=.4)
if __name__=='__main__':
    x=json.load(open('data/validate_extra.json')); out={}
    # ---------- Figure 2
    P=[('DK coal 1999-2021','Denmark 1999–2021 (23)'),('DK coal 1999-2021 excl. 2019','  without 2019 (22)'),('DK coal 2022-2025','Denmark 2022–2025 (4)'),('UK national 1994-2025','UK national (32)'),('UK technology x fuel','UK technology (642)'),('US eGRID 2023 plants','US eGRID (733)')]
    fig,ax=plt.subplots(2,2,figsize=(W,6.9)); a,b,c,d=ax.flat
    R2=[r for r in R if r['panel']=='DK coal' and int(r['year'])>=1999]; Y=[int(r['year']) for r in R2]; e=[float(r['H'])/float(r['s'])/float(r['F']) for r in R2]
    a.plot([1998.6,2021.5],[2,2],color='#898781',lw=1,ls='--'); a.plot([2021.5,2025.4],[1.25,1.25],color='#898781',lw=1,ls='--'); a.plot(Y,e,'o',color=C['A'],ms=4.8,mec='white',mew=.8)
    K=json.load(open('data/danish_revision.json')); a.plot([2022,2023],[K[f'Coal|{y}']['heat_efficiency'][0] for y in (2022,2023)],'o',mfc='white',mec=C['A'],ms=5,mew=1.2,zorder=4); a.text(2025.8,2.06,'as first published',ha='right',color=gr)
    a.set_ylim(1,2.25); a.set_xlim(1998,2026); a.text(1999,2.06,'documented: 200%',color=gr); a.text(2020.9,1.25,'documented: 125%',color=gr,ha='right',va='center')
    a.text(2018.4,e[20],'2019: cause unknown',ha='right',va='center',color=gr); a.set_ylabel('Implied heat efficiency, a'); a.set_title('(a)'); a.set_xticks([2000,2005,2010,2015,2020,2025])
    L=[]
    for k,l in P: o=fit(T[k][2]); q=rule(o,len(T[k][2])); L.append((l,o,T[k][0],q)); out[k]=q; print(f'{l:34s}',q,{f:round(o[f][1]*100,2) for f in 'ABC'})
    errors(b,L,'Fit error of heat share (pp)'); b.set_title('(b)')
    rng=np.random.default_rng(7); bars=[]
    for k,l in(('DK coal 1999-2021','Denmark coal'),('UK national 1994-2025','UK national'),('UK technology x fuel','UK technology × fuel'),('US eGRID 2023 plants','US eGRID plants')):
        t,_,D=T[k]; ser=k[:2]=='DK' or 'national' in k
        for m in(5,20):
            I=[np.arange(i,i+m) for i in range(len(D)-m+1)] if ser else [rng.choice(len(D),m,False) for _ in range(1500)]
            q=[rule(fit(D[i]),m) for i in I]; z=[np.mean([u==t for u in q]),np.mean([u=='TIE' for u in q]),np.mean([u=='NONE' for u in q])]; z.append(1-sum(z)); bars.append((l,m,len(I),[100*float(u) for u in z])); print(l,m,len(I),[round(100*u,1) for u in z])
    out['draws']=bars; col=['#2e2d2a','#b9b6ad','#dddbd3','#d03b3b']; ys=[9.1,8.2,6.5,5.6,3.9,3,1.3,.4]
    for y,(l,m,n,z) in zip(ys,bars):
        x0=0
        for v,co in zip(z,col):
            if v>.05: c.barh(y,v,.72,left=x0,color=co,edgecolor='white',lw=1)
            if v>=7: c.text(x0+v/2,y,f'{v:.0f}',ha='center',va='center',fontsize=SM,color='white' if co in(col[0],col[3]) else '#0b0b0b')
            x0+=v
        if l=='UK national' and m==5: c.text(102,y,'3 runs, all within\n2011–2017',va='center',fontsize=SM,color=gr,linespacing=1.05)
        c.text(-1.5,y,f'n = {m}'+(f' ({n})' if n<1500 else ''),ha='right',va='center',fontsize=SM,color=gr)
    for y,l in zip(ys[::2],[z[0] for z in bars[::2]]): c.text(0,y+.52,l,fontsize=SM,va='bottom')
    c.set_yticks([]); c.set_ylim(-.2,10.2); c.set_xlim(0,100); c.spines['left'].set_visible(False); c.set_xlabel('Verdicts over subsets of n observations (%)'); c.set_title('(c)')
    c.legend(handles=[plt.Rectangle((0,0),1,1,color=q) for q in col],labels=['right','tie','none','wrong'],frameon=False,ncol=4,fontsize=SM,loc='upper center',bbox_to_anchor=(.5,-.15))
    s=np.array(x['agg']['states']); d.hist(s,bins=np.arange(1.2,2.41,.1),color=C['C'],edgecolor='white',lw=1.5); d.set_ylim(0,20); nt=x['agg']['national']; d.axvline(4/3,color='#0b0b0b',lw=1.4); d.axvline(nt,color='#0b0b0b',lw=1.4,ls='--')
    d.text(4/3-.02,19.6,'every plant\n1.33',va='top',ha='right',fontsize=SM); d.text(nt+.02,19.6,'national total\n%.2f'%nt,va='top',fontsize=SM)
    d.set_xlabel('Implied weighting of power to heat, c'); d.set_ylabel('Number of states'); d.set_xlim(.8,2.4); d.set_yticks(range(0,21,5)); d.set_title('(d)')
    fig.tight_layout(h_pad=2,w_pad=3); save(fig,'fig2')
    # ---------- Figure 3
    r=json.load(open('data/confirm.json')); p=json.load(open('data/confirm_panels.json')); fig,ax=plt.subplots(2,2,figsize=(W,6.9)); a,b,c,d=ax.flat
    cc=lambda D:[(1-q[3])*q[2]/(q[3]*q[1]) for q in D]
    for D,y,m,doc in((p['DE'],range(2003,2025),'D',2),(p['SE2'],range(2014,2021),'^',2.25),(p['SE'],range(2014,2021),'o',1)):
        y=list(y); a.plot([y[0]-.4,y[-1]+.4],[doc,doc],color='#898781',ls='--',lw=1); a.plot(y,cc(D),m,color=C['C'] if m!='^' else 'white',mec='white' if m!='^' else C['C'],ms=4.8,mew=.8 if m!='^' else 1.4,zorder=3)
    a.text(2003,2.05,'Germany, documented 2.00',color=gr); a.text(2020.4,2.32,'Sweden, second method,\ndocumented 2.25',color=gr,ha='right'); a.text(2020.4,1.07,'Sweden, energy method,\ndocumented 1.00',color=gr,ha='right')
    a.legend(handles=[plt.Line2D([],[],marker='D',color=C['C'],mec='white',ls='',ms=4.8,label='Germany'),plt.Line2D([],[],marker='^',color='white',mec=C['C'],mew=1.4,ls='',ms=4.8,label='Sweden, second'),plt.Line2D([],[],marker='o',color=C['C'],mec='white',ls='',ms=4.8,label='Sweden, energy')],frameon=False,fontsize=SM,loc='center left',bbox_to_anchor=(0,.4))
    a.set_ylim(.8,2.62); a.set_ylabel('Implied weighting of power to heat, c'); a.set_title('(a)'); a.set_xticks([2005,2010,2015,2020,2024])
    for nm in('gas','other'):
        g=nm=='gas'; q=[(int(u[1]),u[-2]) for u in p['US'] if (u[2]=='gas')==g]; b.plot([t+(-.12 if g else .12) for t,_ in q],[e for _,e in q],'o' if g else 's',color=C['A'] if g else 'white',mec='white' if g else C['A'],mew=.8 if g else 1.3,ms=4.8 if g else 5,label='natural gas' if g else 'other gases',zorder=3)
    b.plot([1996.5,2003.5],[.8,.8],color='#898781',ls='--',lw=1); b.axvline(2003.5,color='#898781',lw=.8); b.text(2003.3,.925,'documented: 0.80',color=gr,ha='right',va='top'); b.text(2003.7,.925,'documented:\nlosses shared\nby output',color=gr,va='top')
    b.set_ylim(.45,.95); b.set_ylabel('Implied heat efficiency, a'); b.set_title('(b)'); b.legend(frameon=False,fontsize=SM,loc='lower left'); b.set_xticks([1997,2000,2003,2006,2008])
    errors(c,[(l,r[k]['fit'],r[k]['true'],r[k]['verdict']) for k,l in(('DE total CHP 2003-2024','Germany, all (22)'),('DE general supply 2003-2024','Germany, public (22)'),('SE energy method 2014-2020','Sweden, energy (7)'),('SE alternative method 2014-2020','Sweden, second (7)'),('US 1997-2003','US 1997–2003 (35)'),('US 2004-2008','US 2004–2008 (25)'))],'Fit error of heat share (pp)'); c.set_title('(c)')
    S=[('New sources',None)]+[(l,(r[k]['fit'][r[k]['true']][0]/r[k]['par']-1,r[k]['true'],r[k]['verdict'])) for k,l in(('DE total CHP 2003-2024','Germany, all'),('DE general supply 2003-2024','Germany, public'),('SE energy method 2014-2020','Sweden, energy'),('SE alternative method 2014-2020','Sweden, second'),('US 1997-2003','US 1997\u20132003'),('US 2004-2008','US 2004\u20132008'))]+[('Development',None)]+[(l,(fit(T[k][2])[T[k][0]][0]/T[k][1]-1,T[k][0],out[k])) for k,l in(('DK coal 1999-2021 excl. 2019','Denmark to 2021*'),('DK coal 2022-2025','Denmark from 2022'),('UK national 1994-2025','UK national'),('UK technology x fuel','UK technology'),('US eGRID 2023 plants','US eGRID'))]
    d.axvspan(-20,20,color='#efeee9',lw=0,zorder=0); d.axvline(0,color='#898781',lw=1,zorder=1); n=len(S)
    for i,(l,v) in enumerate(S):
        y=n-1-i
        if v is None: continue
        w,t,q=100*v[0],v[1],v[2]; nm=q in 'ABC'; d.plot([0,w],[y,y],color='#c9c7be',lw=1.5,zorder=1); d.plot(w,y,MK[t],ms=5.8,color=C[t] if nm else 'white',mec='white' if nm else C[t],mew=.8 if nm else 1.4,zorder=3)
        d.text(47,y,(f'{w:+.1f}' if abs(w)>=.05 else '0.0').replace('-','\u2212'),ha='right',va='center',fontsize=SM); print(l,round(w,2),q)
    d.set_yticks(range(n)); d.set_yticklabels([l for l,_ in S][::-1],fontsize=SM)
    for k,(l,v) in zip(d.get_yticklabels(),S[::-1]):
        if v is None: k.set_fontweight('bold'); k.set_color('#0b0b0b')
    d.tick_params(axis='y',length=0); d.set_xlim(-24,48); d.set_ylim(-.6,n-.4); d.set_xticks([-20,-10,0,10,20,30]); d.set_xlabel('Implied against documented constant (%)'); d.set_title('(d)')
    d.legend(handles=[plt.Line2D([],[],marker='o',color=gr,mec='white',ls='',ms=5.8,label='family named'),plt.Line2D([],[],marker='o',color='white',mec=gr,mew=1.4,ls='',ms=5.8,label='TIE or too few')],frameon=False,fontsize=SM,ncol=2,loc='upper center',bbox_to_anchor=(.38,-.17),handletextpad=.4,columnspacing=1.2)
    fig.tight_layout(h_pad=2,w_pad=3); save(fig,'fig3'); json.dump(out,open('data/fig2_frozen.json','w'),indent=1)
