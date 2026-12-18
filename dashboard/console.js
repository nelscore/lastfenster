const $=s=>document.querySelector(s), titles=['Executive overview','Plant performance','Energy consumption','Demand forecasting','Electricity market','Optimization simulator','Financial investment','Carbon & sustainability','Data quality & methods']
const icons=['M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z','M3 21V3h4v10l7-5v5l7-5v13z','M14 2 4 14h7l-1 8 10-12h-7z','M2 18l7-8 4 4 8-10m-7 0h7v7','M4 20V10m5 10V3m5 17v-6m5 6V7','M3 6h7m4 0h7M3 17h12m4 0h2M10 3v6h4V3zm5 11v6h4v-6z','M20 6a9 9 0 1 0 0 12M2 10h13M2 14h13','M3 21 16 8M6 18C0 5 12 5 21 3c0 13-5 19-15 15Z','M12 2 3 6v6q0 6 9 10 9-4 9-10V6zM7 12l3 3 6-6']
const months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],C=['#087d70','#5473bc','#df884e','#9b6494'],n=(x,d=0)=>Number(x).toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d}),eur=x=>n(x)+' €',sum=(a,k)=>a.reduce((t,r)=>t+r[k],0),date=x=>x.split('-').reverse().join('.')
let state={month:0,plant:14,week:0,de:0,h:1,fee:120,start:12,capital:250000,opex:4000,rate:7,years:10,demand:100,real:85,flat:90,budget:70,pv:1,factor:344}
const page=()=>/^[0-8]$/.test(location.hash.slice(1))?Number(location.hash.slice(1)):0
function set(k,v){state[k]=+v;render()}
const pick=(k,list)=>'<select aria-label="'+k+'" onchange="set(\''+k+'\',this.value)">'+list.map((v,i)=>'<option value="'+i+'" '+(i===state[k]?'selected':'')+'>'+v+'</option>').join('')+'</select>'
const inputs=arr=>'<div class="inputs">'+arr.map(([k,t,min,max,step=1])=>`<label>${t}<input type="number" step="${step}" min="${min}" max="${max}" value="${state[k]}" onchange="if(this.value && this.checkValidity())set('${k}',this.value);else this.reportValidity()"></label>`).join('')+'</div>'
const cards=(...a)=>'<div class="cards">'+a.map(([t,v,u])=>'<div class="card"><small>'+t+'</small><strong>'+v+'</strong><p>'+u+'</p></div>').join('')+'</div>'
const panel=(t,sub,body)=>'<article><h2>'+t+'</h2><p>'+sub+'</p>'+body+'</article>',split=(a,b)=>'<div class="split">'+a+b+'</div>',note=t=>'<div class="note">'+t+'</div>'
function table(head,rows){return '<div class="scroll"><table><thead><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function chart(labels,series,unit=''){
 const all=series.flatMap(r=>r[1]),min=Math.min(0,...all),max=Math.max(...all),x=i=>65+564*i/Math.max(1,labels.length-1),y=v=>204-185*(v-min)/(max-min||1)
 let a='<div class="legend">'+series.map(([name],i)=>'<span><i style="background:'+C[i]+'"></i>'+name+'</span>').join('')+'</div><div class="scroll"><svg class="chart" viewBox="0 0 655 243">'
 for(let i=0;i<=4;i++){let v=min+(max-min)*i/4;a+=`<path d="M65 ${y(v)}H629" stroke="#e3e9ee"/><text x="55" y="${y(v)+4}" text-anchor="end">${n(v)}</text>`}
 series.forEach(([name,b],j)=>{let line=b.map((v,i)=>x(i)+','+y(v)).join(' ')
 if(j===0)a+='<polygon points="65,204 '+line+' 629,204" fill="#087d7011"/>'
 a+=`<polyline fill="none" stroke="${C[j]}" stroke-width="3" points="${line}"/>`
 if(b.length<35)b.forEach((v,i)=>a+=`<circle r="4" cx="${x(i)}" cy="${y(v)}" fill="${C[j]}" stroke="white"/>`)})
 labels.forEach((l,i)=>{let w=564/(labels.length-1||1)
 if(i%Math.ceil(labels.length/12)===0)a+=`<text text-anchor="middle" x="${x(i)}" y="228">${l}</text>`
 a+=`<rect x="${x(i)-w/2}" y="10" width="${w}" height="200" fill="transparent"><title>${l} · ${series.map(([name,b])=>name+' '+n(b[i],2)+' '+unit).join(' / ')}</title></rect>`})
 return a+'</svg></div>'
}
function bars(arr){return arr.map(([k,v],i)=>'<div class="between"><span>'+k+'</span><b>'+eur(v)+'</b></div><div class="bar"><div style="background:'+C[i]+';width:'+Math.max(0,100*v/Math.max(1,...arr.map(r=>r[1])))+'%"></div></div>').join('')}
const filter=(a,m)=>a.filter(r=>!m||+r.day.slice(5,7)===m)
function heat(m){
 let rows=m?filter(R.days,m).map(r=>r.day):months
 return '<div class="scroll"><div class="heat"><span></span>'+Array.from({length:16},(_,i)=>'<span>'+(i+6)+'</span>').join('')+rows.map((v,i)=>{
 let a=m?R.hours.filter(r=>r.day===v):filter(R.hours,i+1)
 return '<span>'+(m?date(v).slice(0,5):v)+'</span>'+Array.from({length:16},(_,j)=>{let b=a.filter(r=>r.hr===6+j),p=sum(b,'q')/400/b.length
 return `<b style="background:${p<0?'#254c9c':p<50?'#6abba2':p<80?'#b2dfbc':p<110?'#f2d9a1':p<150?'#df9256':'#b54d34'}" title="${v} · ${j+6}:00 · ${n(p,2)} €/MWh"></b>`}).join('')}).join('')+'</div></div><p>Blue &lt; 0 · Teal 0–50 · Green 50–80 · Sand 80–110 · Orange 110–150 · Red ≥ 150 €/MWh</p>'
}
function view(i){
 const s=state,m=s.month,d=filter(R.days,m),b=sum(d,'baseline_eur'),f=sum(d,'fixed_eur'),g=sum(d,'flex_eur'),a=plants[s.plant],sel=pick('plant',plants.map(p=>p.plant)),period=pick('month',['Full year 2025',...months.map(x=>x+' 2025')])
 const scope=['Simulated batch · NRW', 'Metered · 2016–17','Metered · 2016–17','DE grid · 2025','DE–LU · 2025','Simulation · 2025','Annual model · 2025','Estimated · 2025','Release 4.1']
 let head='<div class="title"><h1>'+titles[i]+'</h1><span class="pill">'+scope[i]+'</span>'+([0,4,5,7].includes(i)?period:[1,2].includes(i)?sel:'')+'</div>'
 let body=''
 if(i===0){
 const labels=m?d.map(r=>r.day.slice(8)):months,vals=k=>m?d.map(r=>r[k]):months.map((_,j)=>sum(filter(d,j+1),k))
 body=cards(['Noon cost reduction',eur(b-f),n(100*(b-f)/b,1)+'% vs. 08:00'],['Noon energy cost',eur(f),'Wholesale exposure'],['Extra from flexibility',eur(f-g),'After €120 per move'],['Batch demand',n(d.length*8)+' MWh',d.length+' workdays × 8 MWh'])
 +split(panel('Production cost by '+(m?'workday':'month'),'Spot electricity · EUR · fixed 2 MW batch',chart(labels,[['12:00 start',vals('fixed_eur')],['08:00 start',vals('baseline_eur')]],'€')),
 panel('Schedule comparison','Energy and switching fees, before IT costs',bars([['Fixed noon',f],['Morning',b],['Flexible',g]])+'<p>'+d.filter(r=>r.start_hour!==12).length+' departures from noon. No network fees or tax.</p><br><button class="go" onclick="location.hash=5">Simulate schedule →</button>'))
 +panel('Executive decision · full year','',pick('de',['English','Deutsch'])+note(s.de?'Mittagsstart im Pilotbetrieb testen. Im Modell sinken die Stromkosten um 66.537 €. Die flexible Planung bringt zusätzlich 2.774 € und deckt das angenommene IT-Budget von 5.000 € nicht. Lastgang und Schichtplan vorab prüfen.':'Pilot the noon shift. It cuts modeled energy spend by €66,537. Flexible dispatch adds €2,774, below the assumed €5,000 annual IT cost. Confirm controllable load, staffing and tariff exposure first.'))
 +panel('Price windows','NRW operating days · Berlin time · average by hour',heat(m))
 }
 if(i===1||i===2){
 let cohort=plants.filter(p=>p.plant.slice(0,4)===a.plant.slice(0,4)),rank=cohort.filter(p=>p.load_factor_pct<=a.load_factor_pct).length
 body=cards(['Load factor',n(a.load_factor_pct,1)+'%','Mean / peak'],['Peak demand',n(a.peak_kW)+' kW','15-minute average'],['Observed use',n(a.MWh)+' MWh',a.days+' complete days'],['Lower noon peak',n(a.lower_pct,1)+'%',a.weekdays+' weekdays'])
 if(i===1)body+=panel('Site scorecard',a.plant+' · load factor rank '+rank+' of '+cohort.length+' (ascending). Utilization does not measure output efficiency.',note('35 of 50 sites had lower mean daily peaks at noon. Only four sustained a four-hour mean ≥ 2 MW in any tested window.')+table(['Site · drill through','MWh/day','Load factor','08–12 peak','12–16 peak','Max 4h kW'],cohort.map(p=>[`<a href="#2" onclick="state.plant=${plants.indexOf(p)}">${p.plant}</a>`,n(p.MWh/p.days,1),n(p.load_factor_pct,1)+'%',n(p.am_kW),n(p.pm_kW),n(p.highest_4h_avg_kW)])))
 else body+=panel('Mean quarter-hour demand','Local clock · kW · 96 interval starts',chart(profiles[s.plant][0].map((_,j)=>String(j>>2).padStart(2,'0')+':'+['00','15','30','45'][j%4]),[['Weekday',profiles[s.plant][0]],['Weekend',profiles[s.plant][1]]],'kW')+note('08–12 vs 12–16 mean weekday maxima: '+n(a.am_kW,2)+' vs '+n(a.pm_kW,2)+' kW. Site totals cannot establish machine flexibility.'))
 }
 if(i===3){
 let z=R.forecast,u=z.filter(x=>x.flag),k=z.map(x=>date(x.date).slice(0,5))
 body=panel('Daily German grid load','191 common target dates · 24.06–31.12.2025 · daily MWh, expanding training sets',table(['Horizon','Model','MAE · MWh','RMSE · MWh','WAPE','90% coverage'],R.metrics.map(r=>[r.days+'d',r.model,n(r.MAE),n(r.RMSE),n(r.WAPE,2)+'%',n(r.coverage,1)+'%']))+note('Ridge leads at one day. Last week’s same weekday wins at seven days. Coverage uses past absolute errors only. No plant forecast is implied.'))
 +panel('Day-ahead deviations','Daily GWh · Ridge · '+u.length+' outside empirical bounds',chart(k,['actual','estimate','low','high'].map(t=>[t,z.map(r=>r[t]/1000)]),'GWh')+table(['Review date','Actual GWh','Estimate','Low','High'],u.map(r=>[date(r.date),...['actual','estimate','low','high'].map(t=>n(r[t]/1000,1))])))
 }
 if(i===4){
 const w=m?[R.market[m-1]]:R.market
 body=cards(['Spot mean',n(w.reduce((q,r)=>q+r.mean*r.hours,0)/sum(w,'hours'),2)+' €','per MWh'],['Negative hours',n(sum(w,'negative')),'Unrounded means'],['Max hourly price',eur(Math.max(...w.map(x=>x.max))),'per MWh'],['Grid hours',n(sum(w,'hours')),'All calendar days'])
 +panel('Wholesale exposure','Operating window · Berlin time · workdays only',heat(m))+panel('Market risk','All hours · €/MWh · sample standard deviation',table(['Month','Mean','Std. dev.','P95','Max','Below zero'],w.map(r=>[months[r.month-1],...[r.mean,r.sd,r.p95,r.max].map(v=>n(v,2)),r.negative])))
 }
 if(i===5){
 let shifts=d.map(r=>{let h=R.hours.filter(t=>t.day===r.day),price=sum(h.slice(s.start-6,s.start-2),'q')/200
 return [r.day,price,Math.min(price,r.min_eur+s.fee),r.min_eur+s.fee<price?h.find(t=>t.hr<=18&&Math.abs(sum(h.slice(t.hr-6,t.hr-2),'q')/200-r.min_eur)<.00001).hr:s.start]})
 let fixed=sum(shifts,1),flex=sum(shifts,2)
 body=panel('Shift rules','Uninterrupted four-hour batch · 2 MW · 06:00–22:00. Flexible moves are relative to your chosen start.',inputs([['start','Standard hour',6,18],['fee','Fee per change · €',0,5000]]))
 +cards(['Flexible gain',eur(fixed-flex),'Before fixed overhead'],['Standard',eur(fixed),s.start+':00 start'],['Flexible',eur(flex),'Including fees'],['Changes',shifts.filter(r=>r[3]!==s.start).length,'Out of '+d.length+' days'])
 +panel('Battery alternatives · fixed noon only','2 MWh usable · 600 kW inverter · 95% efficiency each way · €10/MWh discharged. Energy costs include wear. Demand fees are separate.',table(['Strategy','Import MWh','Peak limit','Cost'],[['No storage',d.length*8,'2 MW',eur(f)],['Price only',n(sum(d,'trade_mwh'),2),'2 MW',eur(sum(d,'trade'))],['Peak shaving',n(sum(d,'shave_mwh'),2),'1,6 MW',eur(sum(d,'shave'))]])+'<p><a href="#6">Evaluate battery investment →</a></p>')
 +panel('Dispatch ledger','Hourly starts · full day-ahead prices assumed available',table(['Date','Standard','Flexible','Start'],shifts.map(r=>[date(r[0]),eur(r[1]),eur(r[2]),r[3]+':00'])))
 }
 if(i===6){
 let gross=f-sum(d,'shave')+400*s.demand,calc=(v)=>investment(v,s.capital,s.opex,s.rate/100,s.years,s.real/100),v=calc(gross),budget=2008*s.budget
 body=panel('Peak shaving · investment screen','Annual 400 kW billing reduction assumed. Flat year-end cash flows, no taxes or residual value. Downside haircut applies to gross benefit.',inputs([['capital','Capex · €',1,10000000],['opex','O&M · €/yr',0,1000000],['rate','Discount · %',0,50,.5],['years','Life · years',1,30],['demand','€/kW/year',0,500],['real','Realization · %',0,100]]))
 +cards(['Risk-adjusted NPV',eur(v.npv),v.npv>0?'Validate with metering':'Defer at these terms'],['Simple ROI',n(v.roi,1)+'%','Over '+s.years+' years'],['IRR',v.irr===null?'N/A':n(v.irr,2)+'%','Annual return'],['Payback',v.payback===null||v.payback>s.years?'Beyond life':n(v.payback,1)+' yr',eur(v.annual)+' net / yr'])
 +panel('Tariff sensitivity','Incremental to fixed noon · demand reduction must coincide with the site billing peak.',table(['Demand rate','Gross benefit','Annual net','NPV'],[.5,1,1.5].map(t=>{let g=gross+400*s.demand*(t-1),a=calc(g);return [n(s.demand*t,1)+' €/kW',eur(g),eur(a.annual),eur(a.npv)]})))
 +panel('Energy budget vs. replay','Noon schedule only · historical price replay, no customer invoice. Forecast uses previous operating day prices. Mean absolute daily error is €203.19.',inputs([['budget','Budget · €/MWh',0,1000],['flat','Fixed tariff · €/MWh',0,1000]])+table(['Budget','Forecast','Spot replay','Over budget','Fixed offer'],[[budget,sum(d,'expected'),f,f-budget,s.flat*2008].map(eur)]))
 }
 if(i===7){
 let q=sum(d,'pv')*s.pv,e=8*d.length
 body=panel('On-site solar scenario','Fixed noon · synthetic capacity scaled to observed German solar output. Only concurrent generation counts. No export value.',inputs([['pv','Solar peak · MW',0,2,.1],['factor','Grid · g CO₂/kWh',0,1200]]))
 +cards(['Grid CO₂ estimate',n((e-q)*s.factor/1000,1)+' t','After solar'],['PV consumed',n(q,1)+' MWh',n(100*q/e,1)+'% of batch'],['Estimated reduction',n(q*s.factor/1000,1)+' t','vs. grid only'],['Energy value',eur(sum(d,'pv_eur')*s.pv),'Before solar costs'])
 +panel('Grid context · full year','Monthly mean renewable share of German load · %',chart(months,[['Renewable share',R.market.map(r=>r.renew)]],'%')+note('The default UBA annual estimate is 344 g CO₂/kWh. Moving a shift alone gives zero reduction under this constant factor. Grid share is not a procurement claim.'))
 }
 if(i===8)body=panel('Source register','Snapshot analysis · Europe/Berlin · attribution under CC BY 4.0','<ul><li><a href="https://doi.org/10.5281/zenodo.3899018">Fritz Braeuer, Zenodo</a> · 50 plants, separate 2016 and 2017 cohorts. Retained aggregates from v3. Clock changes and two incomplete dates excluded.</li><li><a href="https://api.energy-charts.info/">Fraunhofer ISE Energy-Charts</a> · Bundesnetzagentur / SMARD DE–LU prices, 2023–25. German public load, solar and renewable share, 35,040 intervals in 2025.</li><li><a href="https://www.umweltbundesamt.de/system/files/medien/11850/publikationen/2026-03/16_2026_CC.pdf">UBA Climate Change 16/2026</a> · annual electricity CO₂ factor, estimated.</li></ul>'+table(['Year','Native slots','Hours','NRW days','Negative hours'],R.audit.map(r=>[r.year,n(r.native),n(r.hours),r.workdays,r.negative]))+note('No meter is joined to 2025 spot prices. Output, labor, network charges and shift feasibility require site validation.'))
 +panel('Downloads','Source, methods, validation, editable models and interview notes','<ul><li><a href="Lastfenster-v4.zip">Repository and case study</a></li><li><a href="Investment.xlsx">Investment workbook</a></li><li><a href="PowerBI.zip">Power BI Desktop · 10 pages · 24 DAX checks passed</a></li><li><a href="https://github.com/nelscore/lastfenster/tree/main/docs">Desktop results and screenshots</a></li><li><a href="https://lastfenster-nelsan.refreshingdate256.chatgpt.site/Lastfenster-linux-amd64.tar.gz">Docker image · Linux AMD64</a></li><li><a href="plants.csv">Plant scorecards</a></li><li><a href="classic.html">Classic dashboard and market refresh</a></li></ul>')
 return head+body
}
function render(){
 let i=page()
 $('nav').innerHTML=titles.map((t,j)=>(['Monitor','','','Analyze','','Decide','','','Reference'][j]?'<small>'+['Monitor','','','Analyze','','Decide','','','Reference'][j]+'</small>':'')+`<a class="${i===j?'active':''}" href="#${j}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="${icons[j]}"/></svg>${['Overview','Plant performance','Consumption','Forecasting','Electricity market','Optimization','Investment','Sustainability','Data & methods'][j]}</a>`).join('')
 $('#body').innerHTML=view(i)
 if(location.protocol==='file:'){
 for(const a of document.querySelectorAll('#body a')){
 if(a.getAttribute('href')==='Lastfenster-v4.zip')a.href='../README.md'
 if(a.getAttribute('href')==='PowerBI.zip')a.href='../PowerBI.zip'
 }
 }
}
if(location.protocol==='file:'){
 document.querySelector('.end a:last-of-type').href='../README.md'
 document.querySelector('.end a:last-of-type').textContent='Project guide'
}
let saved
try{saved=JSON.parse(localStorage.getItem('lf4'))}catch{}
$('#restore').hidden=!saved
$('#bookmark').onclick=()=>{saved=[page(),{...state}];try{localStorage.setItem('lf4',JSON.stringify(saved))}catch{}$('#restore').hidden=false;$('#bookmark').textContent='✓ Saved';setTimeout(()=>$('#bookmark').textContent='☆ Save view',1400)}
$('#restore').onclick=()=>{state={...saved[1]};location.hash=saved[0];render()}
window.onhashchange=()=>{render();window.scrollTo(0,0);if(innerWidth<790)$('.active').scrollIntoView({inline:'center',block:'nearest'})}
render()
