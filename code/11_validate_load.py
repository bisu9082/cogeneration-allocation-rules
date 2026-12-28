"""Build validation panels: total fuel F, power P, heat H, published heat share s. Rule label is stored apart from the solver input."""
import openpyxl,warnings,csv,re; warnings.filterwarnings('ignore')
V='data/valid/'; rows=[]
def add(panel,unit,t,Fp,Fh,P,H):
    try: Fp,Fh,P,H=map(float,(Fp,Fh,P,H))
    except (TypeError,ValueError): return
    if min(Fp,Fh,P,H)>0: rows.append((panel,unit,t,Fp+Fh,P,H,Fh/(Fp+Fh)))
# UK
def sheet(f,s):
    out={};hdr=None
    for r in openpyxl.load_workbook(V+f,data_only=True)[s].iter_rows(values_only=True):
        if hdr is None:
            if len(r)>5 and str(r[5]).strip()[:4].isdigit(): hdr=[str(x)[:4] if x else '' for x in r]
            continue
        yield str(r[0]).strip() if r[0] else '',dict(zip(hdr[1:],r[1:]))
A={k:v for k,v in sheet('DUKES_7.1.xlsx','7.1.A')}
g=lambda s:next(v for k,v in A.items() if k.startswith(s))
for y in g('of which used to generate elec'):
    if y: add('UK national',"UK",y,g('of which used to generate elec')[y],g('of which used to generate heat')[y],g('of which qualifying electricity')[y],A['of which heat'][y])
L=[list(sheet('DUKES_7.3.xlsx',s)) for s in('7.3.A','7.3.B','7.3.E','7.3.F')]
print([len(x) for x in L])
def lab(rows_):
    d={};cur=''
    for n,v in rows_:
        n=re.sub(r'\s*\[.*?\]','',n); 
        if not n: continue
        tech=any(w in n.lower() for w in('turbine','engine','cycle','technolog'))
        if not tech: cur=n
        d[cur+('/'+n if tech else '')]=v
    return d
D=[lab(x) for x in L]
for k in D[0]:
    if all(k in d for d in D) and '/' in k:
        for y in D[0][k]:
            if y: add('UK technology',k,y,*[d[k].get(y) for d in D])
# Denmark, coal only (no material heat-only coal boilers): one published series that spans the 200% to 125% revision
wb=openpyxl.load_workbook(V+'dk8798.xlsx',data_only=True)
e={};h={}
for i,n,y,p,f,*_ in list(wb['El'].iter_rows(values_only=True))[1:]: e.setdefault((n,y),[0,0]); e[n,y][0]+=p or 0; e[n,y][1]+=f or 0
for r in list(wb['Fjernvarme'].iter_rows(values_only=True))[1:]:
    n,y,p,f=r[1],r[3],r[4],r[5]; h.setdefault((n,y),[0,0]); h[n,y][0]+=p or 0; h[n,y][1]+=f or 0
print(sorted({k[0] for k in e if 'kul' in k[0].lower()}))
coal=[n for n in {k[0] for k in e} if n in('Elværkskul','Anden stenkul')]
for y in range(1994,2026):
    s=[sum((d.get((n,y)) or [0,0])[i] for n in coal) for d in(e,h) for i in(0,1)]
    print(y,[round(x) for x in s], round(s[2]/s[3],3) if s[3] else None)
    add('DK coal',"DK",str(y),s[1],s[3],s[0],s[2])
# eGRID
ws=openpyxl.load_workbook(V+'egrid2023.xlsx',read_only=True,data_only=True)['PLNT23']; it=ws.iter_rows(values_only=True); a=next(it);b=next(it); ix={c:i for i,c in enumerate(b)}
print([ (c,a[ix[c]]) for c in b if any(w in c for w in('CHP','THR','ELCA','HTI','NGENAN'))])
for r in it:
    if r[ix['CHPFLAG']]!='Yes': continue
    al,H,P=r[ix['ELCALLOC']],r[ix['USETHRMO']],r[ix['PLNGENAN']]
    F=r[ix['UNHTIT']]  # total heat input before allocation, combustion and other units; UNHTI (combustion only) was used until 2026-12-27
    if None in(al,H,P) or not isinstance(al,(int,float)) : continue
    if F and 0<al<1 and H>0 and P>0: add('US eGRID plants',str(r[ix['ORISPL']]),'2023',F*al/3.412,F*(1-al)/3.412,P,H/3.412)
with open('data/valid_panels.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('panel unit year F P H s'.split()); w.writerows(rows)
from collections import Counter; print(Counter(r[0] for r in rows))
