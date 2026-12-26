// Independent recomputation in JavaScript. Shares no code with the Python scripts and finds every constant by golden-section search.
const fs=require('fs');
const J=JSON.parse(fs.readFileSync('data/confirm_panels.json')), ref=JSON.parse(fs.readFileSync('data/confirm.json')), dev=JSON.parse(fs.readFileSync('data/validate.json'));
const model={A:(k,[F,P,H])=>H/(k*F),B:(k,[F,P,H])=>1-P/(k*F),C:(k,[F,P,H])=>H/(H+k*P)};
const rmse=(f,k,D)=>Math.sqrt(D.reduce((t,r)=>t+(model[f](k,r)-r[3])**2,0)/D.length);
function best(f,D){let g=(Math.sqrt(5)-1)/2,a=1e9,at=0;const L=[];for(let i=0;i<=60;i++)L.push(Math.log(0.05)+i*Math.log(1000)/60);
  L.forEach((x,i)=>{const e=rmse(f,Math.exp(x),D);if(e<a){a=e;at=i}});let lo=L[Math.max(0,at-1)],hi=L[Math.min(60,at+1)];
  for(let i=0;i<120;i++){const x=hi-g*(hi-lo),y=lo+g*(hi-lo);if(rmse(f,Math.exp(x),D)<rmse(f,Math.exp(y),D))hi=y;else lo=x}const k=Math.exp((lo+hi)/2);return[k,rmse(f,k,D)]}
function verdict(R,n){const o=Object.entries(R).sort((p,q)=>p[1][1]-q[1][1]);if(n<5)return'too few';if(o[0][1][1]>0.05)return'NONE';return o[0][1][1]<0.5*o[1][1][1]?o[0][0]:'TIE'}
const us=(a,b)=>J.US.filter(r=>+r[1]>=a&&+r[1]<=b).map(r=>r.slice(3,7).map(Number));
const csv=fs.readFileSync('data/valid_panels.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>{const c=l.split(',');return{p:c[0],y:+c[c.length-5],v:c.slice(-4).map(Number)}});
const sel=(p,f=()=>true)=>csv.filter(r=>r.p===p&&f(r.y)).map(r=>r.v);
const T={'DE total CHP 2003-2024':J.DE,'DE general supply 2003-2024':J.DEG,'SE energy method 2014-2020':J.SE,'SE alternative method 2014-2020':J.SE2,'US 1997-2003':us(1997,2003),'US 2004-2008':us(2004,2008),
 'DK coal 1999-2021':sel('DK coal',y=>y>=1999&&y<=2021),'DK coal 1999-2021 excl. 2019':sel('DK coal',y=>y>=1999&&y<=2021&&y!==2019),'DK coal 2022-2025':sel('DK coal',y=>y>=2022&&y<=2025),'UK national 1994-2025':sel('UK national'),'UK technology x fuel':sel('UK technology'),'US eGRID 2023 plants':sel('US eGRID plants')};
let worst=0,where='',bad=0;
for(const[n,D]of Object.entries(T)){const R={};for(const f of'ABC')R[f]=best(f,D);const r=(ref[n]||dev[n]);
  for(const f of'ABC'){if(r.fit[f][0]<45&&r.fit[f][0]>.06){const d=Math.abs(R[f][0]/r.fit[f][0]-1);if(d>worst){worst=d;where=n+' '+f}}}
  const v=verdict(R,D.length);if(ref[n]&&ref[n].verdict!==v)bad++;
  console.log(n.padEnd(34),String(D.length).padStart(4),'ABC'.split('').map(f=>`${f} ${R[f][0].toFixed(3)}/${(100*R[f][1]).toFixed(2)}`).join('  '),v,ref[n]?'paper '+ref[n].verdict:'');}
console.log('largest relative difference in a constant',worst.toExponential(2),where,'| confirmation verdicts that differ',bad);
