"""Figure 2 of the article: two official Danish versions of the same years, and the fuel balance when rules are combined."""
import csv,json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open('code/figstyle.py').read()); gr='#52514e'; blue='#2a78d6'
R=[r for r in csv.DictReader(open('data/valid_panels.csv'))]; K=json.load(open('data/danish_revision.json')); V=list(csv.DictReader(open('data/danish_editions.csv')))
D=[(int(r['year']),(1-float(r['s']))*float(r['F'])/float(r['P'])) for r in R if r['panel']=='DK coal' and int(r['year'])>=2010]
old=[(int(r['year']),float(r['fuel_to_power_TJ'])/float(r['power_TJ'])) for r in V if r['fuel']=='Coal' and r['edition'].startswith('count')]; old.sort()
fig=plt.figure(figsize=(W,5.0)); a=fig.add_axes([.142,.575,.262,.37]); b=fig.add_axes([.142,.15,.262,.325]); c=fig.add_axes([.532,.15,.462,.795])  # (c) spans the top of (a) to the bottom of (b)
new=dict(D); a.plot([y for y in new if y<=2021],[new[y] for y in new if y<=2021],'-o',color=blue,ms=4.6,mec='white',mew=.7,lw=1.4); a.plot([y for y in new if y>=2022],[new[y] for y in new if y>=2022],'-o',color=blue,ms=4.6,mec='white',mew=.7,lw=1.4)
a.plot(*zip(*old),'-o',color=blue,mfc='white',mec=blue,ms=5,mew=1.2,lw=1,zorder=4); a.plot(2021,new[2021],'o',color=blue,ms=4.6,mec='white',mew=.7,zorder=5)
a.axvline(2021.5,color='#898781',lw=.8,ls='--'); a.set_ylim(1.7,2.42); a.set_xticks([2010,2015,2020,2025]); a.set_ylabel('Fuel per unit\nof electricity'); a.set_title('(a)')
a.text(2021.8,2.27,'first version,\n200% rule',fontsize=SM,color=gr,ha='left',va='bottom',linespacing=1.05); a.text(2021.2,1.95,'current series,\n125% from 2022',fontsize=SM,color=gr,ha='right',va='center',linespacing=1.05)
q=K['Coal|2023']; p0,p1=q['to_power']; h0,h1=q['to_heat']; F=q['F'][1]
L=[('First version\n(200% rule)',p0,h0),('Current version\n(125% rule)',p1,h1),('Power from first,\nheat from current',p0,h1),('Power from current,\nheat from first',p1,h0)]
for i,(l,p,h) in enumerate(L):
    y=3-i; b.barh(y,100*p/F,.62,color='#6f6d66',edgecolor='white',lw=1); b.barh(y,100*h/F,.62,left=100*p/F,color='#c9c6bb',edgecolor='white',lw=1)
    b.text(50*p/F,y,f'{100*p/F:.0f}',ha='center',va='center',color='white',fontsize=SM); b.text(100*p/F+50*h/F,y,f'{100*h/F:.0f}',ha='center',va='center',fontsize=SM); b.text(100*(p+h)/F+1.5,y,f'{100*(p+h)/F:.0f}%',va='center',fontsize=SM,fontweight='bold',bbox=dict(fc='white',ec='none',pad=1))
b.axvline(100,color='#0b0b0b',lw=1,ls='--',zorder=0); b.set_yticks(range(4)); b.set_yticklabels([l[0] for l in L][::-1],fontsize=SM); b.set_xlim(0,124); b.set_xticks([0,25,50,75,100]); b.set_xlabel('Fuel counted, coal 2023 (% of fuel burned)'); b.set_title('(b)')
b.legend(handles=[plt.Rectangle((0,0),1,1,color=x) for x in('#6f6d66','#c9c6bb')],labels=['to power','to heat'],frameon=False,fontsize=SM,ncol=2,loc='upper center',bbox_to_anchor=(.4,-.3))
u=[float(next(r for r in R if r['panel']=='UK national' and r['year']=='2025')[k]) for k in 'FPH']
RU=[('EIA to 2003*','A',.8),('Sweden, energy','C',1.),('Denmark from 2022','A',1.25),('eGRID','C',4/3),('UK, Germany','C',2.),('Sweden, second','C',2.25),('Denmark to 2021*','A',2.)]
s=lambda f,k:u[2]/(k*u[0]) if f=='A' else u[2]/(u[2]+k*u[1]); RU.sort(key=lambda r:('*' in r[0],-s(*r[1:]))); S=np.array([s(*r[1:]) for r in RU]); G=100*(S[None,:]-S[:,None]); m=len(RU)
off=[abs(G[i,j]) for i in range(m) for j in range(m) if i!=j]; rec=[i for i in range(m) if '*' not in RU[i][0]]; r5=[abs(G[i,j]) for i in rec for j in rec if i!=j]
res=dict(rules=[r[0] for r in RU],share=list(map(float,S)),median7=float(np.median(off)),max7=float(max(off)),median5=float(np.median(r5)),max5=float(max(r5))); print(res); json.dump(res,open('data/mixing_matrix.json','w'),indent=1)
im=c.imshow(G,cmap='PuOr_r',vmin=-60,vmax=60,aspect='auto'); WR={'Sweden, energy':'Sweden,\nenergy','EIA to 2003*':'EIA to\n2003*','UK, Germany':'UK,\nGermany','Sweden, second':'Sweden,\nsecond','Denmark from 2022':'Denmark\nfrom 2022','Denmark to 2021*':'Denmark\nto 2021*'}; TL=[WR.get(r[0],r[0]) for r in RU]
for i in range(m):
    for j in range(m): c.text(j,i,'0' if i==j else f'{G[i,j]:+.0f}'.replace('-','\u2212'),ha='center',va='center',fontsize=SM,color='#6f6d66' if i==j else 'white' if abs(G[i,j])>35 and G[i,j]<0 else '#0b0b0b')
c.set_xticks(range(m)); c.set_yticks(range(m)); c.set_xticklabels(TL,fontsize=SM,linespacing=1.05); c.set_yticklabels(TL,fontsize=SM,linespacing=1.05); c.set_xlabel('Rule behind the heat factor'); c.set_ylabel('Rule behind the electricity factor'); c.set_title('(c)')
c.set_xticks(np.arange(-.5,m),minor=True); c.set_yticks(np.arange(-.5,m),minor=True); c.grid(which='minor',color='white',lw=1.5); c.tick_params(which='both',length=0)
k=len(rec); c.axhline(k-.5,color='#0b0b0b',lw=1.3); c.axvline(k-.5,color='#0b0b0b',lw=1.3)  # rules in recent use | withdrawn rules
for x,l in ((( k-1)/2,'in recent use'),((k+m-1)/2,'withdrawn*')): c.text(x,-.58,l,ha='center',va='bottom',fontsize=SM,color=gr)
for z in c.spines.values(): z.set_visible(False)
save(fig,'fig_revision')
