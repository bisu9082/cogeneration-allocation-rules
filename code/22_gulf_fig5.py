"""Figure 5. Gulf application: published values and what the test can say."""
import json,io,contextlib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(open('code/15_gulf_feasibility.py').read(),g)
A=g['A']; S=json.load(open('data/simulate.json'))['gulf']; fr=json.load(open('data/gulf_frozen_rule.json'))
lib={'__name__':'lib'}
exec(open('code/27_fig2_fig3.py').read(),lib); fit,rule=lib['fit'],lib['rule']
AD=np.c_[(g['Ep']+g['Ew'])/.202*1e3,g['Pf'],g['Vt']*50,g['s']]; DU=np.c_[A[:,0]/.202,A[:,1],A[:,2]*70/1e3,A[:,3]]

exec(open('code/figstyle.py').read()); fig,ax=plt.subplots(2,2,figsize=(W,6.3)); a,b,f5,c=ax.flat; k1,k2='#4a3aa7','#b8860b'
dy=list(g['D']); a.plot(g['Y'],g['ew'],'-o',color=k1,lw=2,ms=5.2,mec='white'); a.plot(dy,A[:,3]*A[:,0]/A[:,2]*1e3,'-s',color=k2,lw=2,ms=5.2,mec='white')
a.plot(dy[-1],(A[:,3]*A[:,0]/A[:,2]*1e3)[-1],'s',color='white',mec=k2,mew=1.5,ms=4.8); a.text(2024.2,3.0,'preliminary',fontsize=SM,color='#52514e',ha='center'); a.set_ylim(0,18.5); a.set_xticks(range(2019,2026)); a.tick_params(axis='x',labelsize=SM); a.text(2021.25,16.3,'Abu Dhabi'); a.text(2019,6.7,'Dubai'); a.set_ylabel('Water intensity (kg CO$_2$ m$^{-3}$)',fontsize=8.6); a.set_title('(a)')
b.plot(g['Y'],100*g['s'],'-o',color=k1,lw=2,ms=5.2,mec='white'); b.plot(dy,100*A[:,3],'-s',color=k2,lw=2,ms=5.2,mec='white'); b.set_ylim(0,55); b.set_xticks(range(2019,2026)); b.tick_params(axis='x',labelsize=SM); b.set_ylabel('Emissions given to water (%)'); b.set_title('(b)'); b.text(2021.25,48.5,'Abu Dhabi'); b.text(2019,18,'Dubai')
x=[0,.5,1,2]
for n,k,m,t in(('Abu Dhabi',k1,'o',(1.5,92)),('Dubai',k2,'s',(1.45,38))):
    v=np.array([[100*S[f'{n}|{f}|{z}'][0] for z in(0,.005,.01,.02)] for f in 'ABC']); c.fill_between(x,v.min(0),v.max(0),color=k,alpha=.18,lw=0); c.plot(x,v.mean(0),'-'+m,color=k,lw=2,ms=5.2,mec='white'); c.text(*t,n)
c.set_ylim(0,106); c.set_xticks(x); c.set_xlabel('Noise in the published figures (%)'); c.set_ylabel('Chance of naming family (%)'); c.set_title('(d)')
V=[(l,fit(D),None,rule(fit(D),len(D))) for l,D in(('Abu Dhabi (5)',AD),('Dubai (6)',DU))]; print([(v[0],v[3],{z:round(float(v[1][z][1])*100,2) for z in 'ABC'}) for v in V],fr)
lib['errors'](f5,V,'Fit error of water share (pp)'); f5.set_title('(c)')
fig.tight_layout(h_pad=2,w_pad=3); save(fig,'fig5')
