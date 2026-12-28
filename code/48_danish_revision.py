"""Same-year revision by the Danish Energy Agency: the count for 2023 (June 2024, heat at 200%)
against the workbook accessed on 2026-12-25 (heat at 125% from 2022). Same plants, same years, same fuel."""
import csv,json,os,re
CSV='data/danish_editions.csv'
if os.path.exists('data/valid/dk8798.xlsx'):  # builds the input table; the deposit holds the table itself
  import openpyxl,warnings; warnings.filterwarnings('ignore')
  wb=openpyxl.load_workbook('data/valid/dk8798.xlsx',data_only=True,read_only=True)
  G={'Coal':['ske','ska'],'Oil':['rga','lpg','gdt','fut','spo','pko','lvn','ori'],'Pipeline gas':['nga','bng'],'Straw':['hal'],'Wood':['fli','tpi','taf','brt','brd','trp','bra'],'Waste':['afp','afa'],'Biogas':['big']}
  E={};H={};names={}
  for r in wb['El'].iter_rows(values_only=True):
      if r[2] in (2022,2023): E[r[0],r[2]]=[float(x or 0) for x in r[3:5]]; names[r[0]]=r[1]
  for r in wb['Fjernvarme'].iter_rows(values_only=True):
      if r[3] in (2022,2023) and r[2]=='Ikke relevant': H[r[0],r[3]]=[float(x or 0) for x in r[4:6]]; names[r[0]]=r[1]
  # printed tables 2, 3, 6, 7 of the count for 2023: P, fuel to power, heat, fuel to heat
  old={2022:{'Coal':(15945,34848,9668,4888),'Oil':(1195,3301,2756,2737),'Pipeline gas':(3655,6929,8889,7092),'Straw':(2565,6418,12381,9862),'Wood':(17878,45657,51983,33395),'Waste':(3005+3673,9432+11528,12312+15048,6899+8432),'Biogas':(2068,4099,1837,970)},
  2023:{'Coal':(9090,20196,8285,4159),'Oil':(861,2516,1243,1106),'Pipeline gas':(3601,6974,10446,8978),'Straw':(2371,6206,13284,10590),'Wood':(15599,40674,53066,35060),'Waste':(2721+3325,8516+10408,12545+15333,7466+9125),'Biogas':(1878,3640,1661,898)}}
  for r in wb['El'].iter_rows(values_only=True):
      if r[2]==2021 and r[0] in G['Coal']: E[r[0],2021]=[float(x or 0) for x in r[3:5]]
  # the typed values must equal the text of tables 2, 3, 6 and 7
  L=open('data/valid/dkept23.txt',encoding='utf-8').read().split('\n'); at=[max(i for i,l in enumerate(L) if l.strip().startswith(f'Tabel {n} ')) for n in (2,3,6,7)]
  lab={'Coal':['Kul'],'Oil':['Olie'],'Pipeline gas':['Ledningsgas'],'Straw':['- Halm'],'Wood':['- Træ'],'Waste':['Affald, ikke','- Affald, bio'],'Biogas':['Biogas']}
  for y,c in ((2022,-2),(2023,-1)):
      for g,ls in lab.items(): assert tuple(sum(int(next(l for l in L[i:i+40] if l.strip().startswith(q)).split()[c]) for q in ls) for i in at)==old[y][g],(y,g)
  with open(CSV,'w',newline='') as f:
      w=csv.writer(f); w.writerow('edition,year,fuel,power_TJ,fuel_to_power_TJ,heat_TJ,fuel_to_heat_TJ'.split(','))
      for y in old:
          for g,c in G.items():
              w.writerow(['count for 2023 (June 2024)',y,g,*old[y][g]]); w.writerow(['workbook (October 2026)',y,g,*[round(sum(D.get((k,y),[0,0])[j] for k in c),2) for D,j in((E,0),(E,1),(H,0),(H,1))]])
      w.writerow(['count for 2023 (June 2024)',2021,'Coal',15716,34645,8857,4481]); w.writerow(['workbook (October 2026)',2021,'Coal',*[round(sum(E.get((k,2021),[0,0])[j] for k in G['Coal']),2) for j in (0,1)],'',''])
  print('typed values agree with the printed tables')

V={(r['edition'][:5],int(r['year']),r['fuel']):[float(r[k] or 0) for k in ('power_TJ','fuel_to_power_TJ','heat_TJ','fuel_to_heat_TJ')] for r in csv.DictReader(open(CSV))}
G=list(dict.fromkeys(k[2] for k in V)); out={}
for y in (2022,2023):
    for g in G+['All']:
        o,n=[[sum(V[e,y,k][i] for k in (G if g=='All' else [g])) for i in range(4)] for e in ('count','workb')]; F0,F1=o[1]+o[3],n[1]+n[3]
        d=dict(P=[o[0],n[0]],H=[o[2],n[2]],F=[F0,F1],to_power=[o[1],n[1]],to_heat=[o[3],n[3]],d_to_power=n[1]/o[1]-1,d_to_heat=n[3]/o[3]-1,factor_power=[o[1]/o[0],n[1]/n[0]],factor_heat=[o[3]/o[2],n[3]/n[2]],heat_efficiency=[o[2]/o[3],n[2]/n[3]],mix_old_power_new_heat=(o[1]+n[3])/F1,mix_new_power_old_heat=(n[1]+o[3])/F1); out[f'{g}|{y}']=d
        print(f"{y} {g:13s} F {F0:7.0f} {F1:9.1f} P {o[0]:6.0f} {n[0]:8.1f} H {o[2]:6.0f} {n[2]:8.1f} | to power {o[1]:6.0f} {n[1]:8.1f} {100*d['d_to_power']:+6.1f}% to heat {o[3]:6.0f} {n[3]:8.1f} {100*d['d_to_heat']:+6.1f}% | heat eff {o[2]/o[3]:.3f} {n[2]/n[3]:.3f} | mixed {100*d['mix_old_power_new_heat']:.1f} {100*d['mix_new_power_old_heat']:.1f}")
f=lambda e,y:V[e,y,'Coal'][1]/V[e,y,'Coal'][0]
out['series']={e:dict(factor_2021=f(k,2021),factor_2022=f(k,2022),change=f(k,2022)/f(k,2021)-1) for e,k in (('count','count'),('workbook','workb'))}; print(out['series'])
json.dump(out,open('data/danish_revision.json','w'),indent=1)
