from pathlib import Path
import json,csv
p=Path(__file__).resolve().parents[1]
def read(name):
    with (p/'03_Results'/name).open() as f:return [[float(v) for v in row] for row in list(csv.reader(f))[1:]]
s="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Review capacity | Fraud detection</title>
<style>*{box-sizing:border-box}body{margin:30px auto;max-width:1160px;padding:0 20px;font:16px/1.5 Segoe UI,Arial;color:#142945;background:#f1f4f8}header{background:#132944;color:white;padding:26px 32px;border-radius:18px}h1,h2,p{margin:4px 0}h1{font-size:36px}small{color:#74e8ca;font-weight:bold;letter-spacing:2px}h2{font-size:20px}button{padding:8px 18px;border-radius:20px;border:1px solid #c3cfdc;background:white;color:#143350;font:inherit;cursor:pointer;margin:4px}button[aria-pressed=true]{background:#173456;color:white}section,article{margin-top:15px;border:1px solid #dfe4ea;background:white;border-radius:15px;padding:19px 23px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:10px}strong{display:block;font-size:31px}#chart{height:218px;display:flex;align-items:end;gap:1.7%;padding:0 6px;background:repeating-linear-gradient(0deg,#eef3f8 0 1px,white 1px 46px)}.col{flex:1;text-align:center;font-size:14px;font-weight:bold}i{display:block;background:#07816e;color:white;font-style:normal}em{display:block;background:#f7b672;font-style:normal}span{display:inline-block;padding:2px 9px;border-radius:5px}#note{color:#096958;font-weight:600}footer{padding:12px 4px;color:#425773;font-size:14px}table{width:100%;text-align:right;border-collapse:collapse}td,th{padding:6px;border-bottom:1px solid #ddd}summary{cursor:pointer}@media(max-width:640px){#chart,details{overflow:auto}.col{min-width:28px}}</style>
<header><small>FRAUD OPERATIONS / HISTORICAL BACKTEST</small><h1>How many alerts can the team review?</h1>92,576 transactions · 115 fraud labels · Final 12 elapsed hours · Weighted logistic regression</header>
<section><h2>Reviews per hour</h2><div id=buttons></div><p id=note></p></section><main id=cards></main>
<section><h2>Fraud by elapsed hour at five reviews per hour</h2><p><span style="background:#07816e;color:white">Detected</span> <span style="background:#f7b672">Missed</span> &nbsp; Fixed benchmark across all scenarios</p><div id=chart></div><p>Hour 42 had 18 frauds. Even a perfect ranking could only surface five with this limit.</p></section>
<section><details><summary>Compare all review budgets</summary><table><thead><tr><th>Per hour</th><th>Reviews</th><th>Detected</th><th>Missed</th><th>False alerts</th><th>Precision</th><th>Recall</th></tr></thead><tbody id=grid></tbody></table></details></section>
<footer>MLG–ULB credit card benchmark · Hourly batches scored after each hour ends · No live payment decisions</footer>
<script>
const data=CAPACITY, hours=HOURLY,el=id=>document.getElementById(id),pct=v=>(v*100).toFixed(1)+'%';
function show(c){
let [k,r,f,m,a,p,t]=c;
el('cards').innerHTML=['Detected','Missed','False alerts','Precision','Recall'].map((n,i)=>'<article>'+n+'<strong>'+[f,m,a,pct(p),pct(t)][i]+'</strong></article>').join('');
el('note').textContent=r+' reviews across 12 hours. '+(k===5?'At the same capacity, sorting by amount found zero frauds.':'Compared with five per hour, '+Math.abs(f-45)+(k>5?' more':' fewer')+' frauds surfaced and '+Math.abs(a-15)+(k>5?' more':' fewer')+' false alerts required review.');
for(let b of el('buttons').children)b.setAttribute('aria-pressed',+b.textContent===k)}
for(let c of data){let b=document.createElement('button');b.textContent=c[0];b.onclick=()=>show(c);el('buttons').append(b);el('grid').innerHTML+='<tr>'+c.map((v,i)=>'<td>'+(i>4?pct(v):v)+'</td>').join('')+'</tr>'}
for(let [h,v,n,r,f,m] of hours)el('chart').innerHTML+='<div class=col><em style="line-height:'+m*10+'px">'+m+'</em><i style="line-height:'+f*10+'px">'+(f||'')+'</i>'+h+'</div>';
show(data[location.hash==='#ten'?5:3]);if(location.hash==='#ten')document.querySelector('details').open=true
</script></html>"""
(p/'Dashboard.html').write_text(s.replace('CAPACITY',json.dumps(read('capacity.csv'))).replace('HOURLY',json.dumps(read('hourly.csv'))),encoding='utf8')
