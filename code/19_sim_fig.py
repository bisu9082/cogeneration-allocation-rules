import json,io,contextlib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
J=json.load(open('data/simulate.json')); s=open('code/18_simulate.py').read(); g={}
with contextlib.redirect_stdout(io.StringIO()): exec(s[:s.index('R_={')],g)
cv={b:float(np.std(np.log(D[:,1]/D[:,2]),ddof=1)) for b,(z,D) in g['BASE'].items()}
def loc(b):  # spread within a window of 10, the unit the test sees
    z,D=g['BASE'][b]; r=np.log(D[:,1]/D[:,2]); m=min(10,len(r)); return float(np.mean([np.std(r[i:i+m],ddof=1) for i in range(len(r)-m+1)])) if z else cv[b]
sp={b:loc(b) for b in cv}; print({k:round(v,3) for k,v in sp.items()}); json.dump(sp,open('data/spread.json','w'))
exec(open('code/figstyle.py').read())
C={'A':'#2a78d6','B':'#eb6834','C':'#1baf7a'};MK={'A':'o','B':'s','C':'D'};N={'A':'A fixed heat efficiency','B':'B fixed power efficiency','C':'C fixed output weighting'}; gr='#52514e'
fig,ax=plt.subplots(2,2,figsize=(W,6.9)); a,b,c,d=ax.flat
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
ks=[k.split('|') for k in J['agg'] if k.endswith('|0')]
for i,k in enumerate(ks):
    v=J['agg']['|'.join(k)]; y=len(ks)-1-i; d.plot([0,100*v['bias']],[y,y],color='#c9c7be',lw=1.5,zorder=1); d.plot(100*v['bias'],y,MK[k[0]],color=C[k[0]],ms=5.6,mec='white',mew=.8,zorder=2); d.text(75,y,'NONE' if v['full']=='NONE' else 'named '+v['full'],va='center',fontsize=SM)
d.axvspan(-20,20,color='#e1e0d9',alpha=.6,lw=0); d.axvline(0,color='#898781',lw=1); d.set_xlim(-28,72); d.set_yticks(range(len(ks))); d.set_yticklabels([f'{k[0]}  {float(k[1]):.2f}' for k in ks][::-1]); d.set_xlabel('Error in implied constant (%)'); d.set_title('(d)')
fig.tight_layout(h_pad=2,w_pad=3.6); save(fig,'fig4')
