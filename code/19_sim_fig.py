import json,io,contextlib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
J=json.load(open('data/simulate.json')); s=open('code/18_simulate.py').read(); g={}
with contextlib.redirect_stdout(io.StringIO()): exec(s[:s.index('R_={')],g)
cv={b:float(np.std(np.log(D[:,1]/D[:,2]),ddof=1)) for b,(z,D) in g['BASE'].items()}
def loc(b):  # spread within a window of 10, the unit the test sees
    z,D=g['BASE'][b]; r=np.log(D[:,1]/D[:,2]); m=min(10,len(r)); return float(np.mean([np.std(r[i:i+m],ddof=1) for i in range(len(r)-m+1)])) if z else cv[b]
sp={b:loc(b) for b in cv}; print({k:round(v,3) for k,v in sp.items()}); json.dump(sp,open('data/spread.json','w'))
exec(open('code/figstyle.py').read())
C={'A':'#2a78d6','B':'#eb6834','C':'#1baf7a'};MK={'A':'o','B':'s','C':'D'};N={'A':'A fixed heat efficiency','B':'B fixed power efficiency','C':'C fixed output weighting'}; gr='#52514e'
fig=plt.figure(figsize=(W,6.7)); a,b,c,d=[fig.add_axes(z) for z in ([.078,.612,.325,.345],[.572,.612,.413,.345],[.078,.125,.325,.345],[.572,.125,.215,.345])]  # (b) ends where the verdict table of (d) ends
sh=['#2f2e2b','#b9b7ae','#dedcd4','#d03b3b']; lab=['right','tie','none','wrong']
for i,f in enumerate('ABC'):
    v=[100*x for x in J['summary'][f'{f}|0.01|10']]; l=0
    for x,co,n in zip(v,sh,lab):
        a.barh(2-i,x,left=l,color=co,edgecolor='white',lw=1.5,height=.52,label=n if i==0 else None)
        if x>8: a.text(l+x/2,2-i,f'{x:.0f}',ha='center',va='center',color='white' if co==sh[0] else '#0b0b0b')
        l+=x
    a.text(101.5,2-i,f'wrong {v[3]:.1f}',va='center',fontsize=SM)
a.set_yticks([2,1,0]); a.set_yticklabels(['A','B','C']); a.set_ylabel('Imposed family'); a.set_xlim(0,100); a.set_xlabel('Verdicts (%)'); a.set_title('(a)'); a.legend(frameon=False,ncol=4,fontsize=SM,loc='upper center',bbox_to_anchor=(.5,-.17))
for f in 'ABC':
    for n,ls in((20,'-'),(5,':')): b.plot([0,.5,1,2],[100*J['summary'][f'{f}|{x}|{n}'][0] for x in(0,.005,.01,.02)],color=C[f],marker=MK[f],ls=ls,lw=2,ms=4.8,mec='white',mew=.8,label=N[f] if n==20 else None)
b.set_ylim(0,106); b.set_xticks([0,.5,1,2]); b.set_xlabel('Noise in the published figures (%)'); b.set_ylabel('Right family named (%)'); b.set_title('(b)'); b.legend(frameon=False,fontsize=SM,loc='lower left',bbox_to_anchor=(0,.08)); b.text(.04,3,'solid: 20 observations, dotted: 5',color=gr,fontsize=SM)
off={'Germany all':(8,-3),'Sweden':(3,-12),'UK national':(8,-8),'Denmark':(8,-3),'Germany public':(1,-13),'US plants':(-4,-15),'UK technology':(8,-4),'UK sectors':(-29,-3),'US 1997-2008':(-6,8)}
for k,x in sp.items():
    y=100*J['by_panel'][k]['B'][0]; c.plot(x,y,'s',color=C['B'],ms=5.6,mec='white',mew=.8); o=off[k]; c.annotate(k.replace('-','\u2013'),(x,y),xytext=o,textcoords='offset points',fontsize=SM,ha='left' if o[0]>0 else 'center')
c.set_xscale('log'); c.set_xlim(.018,6); c.set_xticks([.03,.1,.3,1]); c.set_xticklabels(['0.03','0.1','0.3','1']); c.set_ylim(0,112); c.set_xlabel('Spread of power-to-heat ratio (s.d. of log)'); c.set_ylabel('Family B named correctly (%)'); c.set_title('(c)'); c.set_yticks(range(0,101,20))
G=json.load(open('data/aggregation.json'))['rows']; ks=list(G)
for i,k in enumerate(ks):
    f,v=k.split('|'); q=G[k]; y=len(ks)-1-i; x0,x1=100*q['plain']['bias'],100*q['cap']['bias']
    if f!='C': d.plot([x0,x1],[y,y],color='#c9c7be',lw=1.5,zorder=1); d.plot(x1,y,MK[f],mfc='white',mec=C[f],ms=5.2,mew=1.3,zorder=2)
    d.plot(x0,y,MK[f],color=C[f],ms=5.6,mec='white',mew=.8,zorder=3)
    d.plot(100*q['cap_possible']['bias'],y,'x',color='#0b0b0b',ms=4,mew=1.1,zorder=4)
    for x,w in((73,q['plain']['verdict']),(95,q['cap']['verdict']),(122,q['cap_possible']['verdict'])): d.text(x,y,w,va='center',ha='center',fontsize=SM,color='#0b0b0b')
for x,y,l in((73,0,'as is'),(95,0,'capped'),(122,0,'15 left out'),(122,.75,'capped,')): d.text(x,len(ks)+.02+y,l,ha='center',va='baseline',fontsize=SM,color=gr)
d.legend(handles=[plt.Line2D([],[],ls='',marker='o',color=gr,ms=5,mec='white',mew=.6),plt.Line2D([],[],ls='',marker='o',mfc='white',mec=gr,ms=5,mew=1.2),plt.Line2D([],[],ls='',marker='x',color='#0b0b0b',ms=4,mew=1.1)],labels=['as is','capped','capped, 15 left out'],frameon=False,ncol=3,fontsize=SM,loc='upper left',bbox_to_anchor=(-.18,-.17),handletextpad=.2,columnspacing=1.2)
d.axvline(0,color='#898781',lw=1,zorder=0); d.set_xlim(-22,62); d.set_ylim(-.7,len(ks)-.3); d.set_xticks([-20,0,20,40,60]); d.set_yticks(range(len(ks))); d.set_yticklabels([f"{k[0]}  {float(k[2:]):.2f}" for k in ks][::-1]); d.set_xlabel('Error in implied constant (%)'); d.set_title('(d)')
save(fig,'fig4')
