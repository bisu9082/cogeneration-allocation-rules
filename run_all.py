"""Run every analysis and figure from the inputs and compare the results with those used in the paper.
Usage: python run_all.py     (Python 3.10+, numpy, openpyxl, matplotlib; about five minutes)
Writes run_report.txt. Nothing in expected/ is changed."""
import json,math,os,platform,shutil,subprocess,sys,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy,matplotlib
env=dict(os.environ,PYTHONUTF8='1',MPLBACKEND='Agg'); log=[]; ok=True
def say(s): print(s,flush=True); log.append(s)
say(f'{time.strftime("%Y-%m-%d %H:%M")}  Python {platform.python_version()}  NumPy {numpy.__version__}  Matplotlib {matplotlib.__version__}  {platform.system()}')
os.makedirs('figure',exist_ok=True)
for s in '12_validate_inverse 13_validate_extra 16_confirm 18_simulate 46_aggregation 47_simulate_nocap 48_danish_revision 49_dependent_errors 50_leave_one_out_windows 51_revision_mixing_fig 17_confirm_fig 19_sim_fig 27_fig2_fig3 21_stakes_fig1 29_mixing 35_mixing_typical 36_mixing_within_family 22_gulf_fig5 30_sensitivity 44_constant_share 53_family_c_shift'.split():
    t=time.time(); r=subprocess.run([sys.executable,f'code/{s}.py'],capture_output=True,text=True,encoding='utf-8',env=env)
    say(f'{s}: exit {r.returncode}, {time.time()-t:.0f} s')
    if r.returncode: say(r.stderr[-1500:]); ok=False
def flat(x,p=''):
    if isinstance(x,dict):
        for k,v in x.items(): yield from flat(v,f'{p}/{k}')
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from flat(v,f'{p}[{i}]')
    else: yield p,x
num=lambda x: isinstance(x,(int,float)) and not isinstance(x,bool)
tot=0
for n in sorted(os.listdir('expected')):
    if not n.endswith('.json'): continue
    if not os.path.exists(f'data/{n}'): say(f'{n}: no output'); ok=False; continue
    a=dict(flat(json.load(open(f'expected/{n}')))); b=dict(flat(json.load(open(f'data/{n}'))))
    bad=[k for k in a.keys()|b.keys() if k not in a or k not in b or (a[k]!=b[k] and not (num(a[k]) and num(b[k]) and math.isclose(a[k],b[k],rel_tol=1e-6,abs_tol=1e-9)))]
    say(f'{n}: {len(a)} values, {len(bad)} differ'); ok&=not bad; tot+=len(a)
    for k in bad[:10]: say(f'   {k}: paper {a.get(k)}  here {b.get(k)}')
if shutil.which('node'):
    r=subprocess.run(['node','code/42_independent_check.js'],capture_output=True,text=True,encoding='utf-8'); say(f'independent check in JavaScript: exit {r.returncode}'); ok&=r.returncode==0
say(f'RESULT: '+(f'all {tot} values reproduced' if ok else 'DIFFERENCES FOUND'))
open('run_report.txt','w',encoding='utf-8').write('\n'.join(log)+'\n')
