let cap=6000,factor=344,month=0,marketData=null,fail=false,loading=false
document.getElementById('theme').onclick=()=>document.body.classList.toggle('night')
function quick(){return card('<div class="row">'+title(T('Capital planning','Investitionsplanung'),T('Does the project pay back?','Wann amortisiert sich das Projekt?'))+btn(T('Test ROI & CO₂','ROI & CO₂ prüfen'),'go(3)')+'</div>'+line(T('Annual volume','Jahresvolumen'),N(251*v[0]*v[1])+' MWh')+line(T('Upfront cost assumption','Angenommene Einmalkosten'),E(cap)))}
function invest(){
 let benefit=s.extra-v[4],mw=251*v[0]*v[1],cf=i=>benefit*i-cap
 return card(title(T('Automation vs fixed','Automatisierung gegenüber fest'),T('Five-year cash flow','Zahlungsüberschuss über fünf Jahre'))+'<p>'+T('Assumes the 2025 result repeats each year. Undiscounted, no terminal value.','Annahme eines gleichbleibenden Ergebnisses wie 2025. Nicht abgezinst, ohne Restwert.')+'</p><label>'+T('Initial investment','Anfangsinvestition')+sel([1000,3000,6000,10000,20000],cap,'cap=+this.value;render()',x=>E(x))+'</label><div class="num">'+E(cf(5))+'</div>'+line(T('Annual net benefit','Jährlicher Nettovorteil'),E(benefit))+line(T('Simple payback','Amortisationsdauer'),benefit>0?N(cap/benefit,1)+T(' years',' Jahre'):T('No payback','Keine Amortisation'))+line(T('5-year ROI','ROI nach 5 Jahren'),N(100*cf(5)/cap,1)+'%')+range(6).map(i=>'<div class="cash"><span>'+T('Year ','Jahr ')+i+'</span><div><b style="background:'+(cf(i)<0?'#ed9963':'#19ae83')+';width:'+100*Math.abs(cf(i))/Math.max(cap,Math.abs(cf(5)))+'%"></b></div><b>'+E(cf(i))+'</b></div>').join(''))+
 card(title(T('Annual emissions','Jahresemissionen'),T('Carbon footprint','CO₂-Fußabdruck'))+'<div class="num">'+N(mw*factor/1000,1)+' t CO₂</div><p>'+N(mw)+' MWh × '+factor+' g CO₂/kWh</p><label>'+T('Intensity','Intensität')+sel([200,300,344,400,500],factor,'factor=+this.value;render()',x=>x+' g/kWh')+'</label><p>'+T('The German 2025 average is 344 g CO₂/kWh. Other values are scenarios. All schedules consume the same energy. An annual factor cannot measure the effect of shifting hours.','Der deutsche Mittelwert 2025 beträgt 344 g CO₂/kWh. Andere Werte sind Szenarien. Alle Pläne verbrauchen gleich viel Strom. Der Jahreswert zeigt keine stündlichen Effekte.')+'</p><a href="https://www.umweltbundesamt.de/themen/klima-energie/energieversorgung/strom-waermeversorgung-in-zahlen">Umweltbundesamt · 2025</a>')+
 card(title(T('Sensitivity / 5-year net €','Sensitivität / 5 Jahre netto €'),T('Switching fee × annual IT','Wechselgebühr × jährliche IT-Kosten'))+'<div class="scroll"><table><tr><th>'+T('Fee / IT','Gebühr / IT')+'</th>'+[0,1000,2000,5000,10000].map(x=>'<th>'+E(x)+'</th>').join('')+'</tr>'+[0,60,120,180,240].map(f=>{let gross=sum(s.days.map(a=>Math.max(0,a.f-Math.min(...a.costs)/400-f)));return '<tr><th>'+E(f)+'</th>'+[0,1000,2000,5000,10000].map(i=>'<td class="'+(5*(gross-i)>cap?'light':'warn')+'">'+N(5*(gross-i)-cap)+'</td>').join('')+'</tr>'}).join('')+'</table></div>','wide')
}
function forecast(){
 let names=[T('Previous workday','Letzter Arbeitstag'),T('5-day average','5-Tage-Mittel'),'Gradient boosting'],z=scores[month],best=z.map(x=>x[0]).indexOf(Math.min(...z.map(x=>x[0])))
 return card(title(T('Test set / 2025','Testdaten / 2025'),T('Hourly price errors','Stündliche Preisfehler'))+'<p>'+T('Lower is better · €/MWh','Kleiner ist besser · €/MWh')+'</p>'+sel(range(13),month,'month=+this.value;render()',x=>x?mon(x-1):'2025')+'<table><tr><th>'+T('Model','Modell')+'</th><th>MAE</th><th>RMSE</th></tr>'+z.map((a,i)=>'<tr><th>'+names[i]+'</th><td class="'+(i==best?'light':'')+'">'+N(a[0],2)+'</td><td>'+N(a[1],2)+'</td></tr>').join('')+'</table><div class="tag">'+T('Lowest mean absolute error','Kleinster mittlerer absoluter Fehler')+'</div><h2>'+names[best]+'</h2>')+
 card(title(T('Method','Methode'),T('What was known?','Was war bekannt?'))+'<p>'+T('7,936 hourly samples from 2023–24 train a fixed model. For each of 4,016 hours in 2025 it uses calendar features and prices from the last five completed operating days. RMSE gives more weight to large errors.','7.936 Stunden aus 2023–24 dienen zum Training. Für 4.016 Stunden 2025 nutzt das Modell Kalendermerkmale und Preise der letzten fünf abgeschlossenen Arbeitstage. Der RMSE gewichtet große Fehler stärker.')+'</p><a class="link" href="predictions.csv">CSV · 4,016</a>')+
 card(title(T('Decision boundary','Einsatzbereich'),T('Use published prices for scheduling','Veröffentlichte Preise zur Planung nutzen'))+'<p>'+T('The previous workday wins on annual MAE. Forecasts are a separate planning experiment. The dispatch comparison uses known day-ahead prices, so model errors do not enter the reported savings.','Der letzte Arbeitstag liefert den besten Jahres-MAE. Die Prognose ist ein separates Experiment. Die Einsatzplanung nutzt veröffentlichte Preise, daher beeinflussen Prognosefehler die berechneten Einsparungen nicht.')+'</p>','wide')
}
function yesterday(){let date=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Berlin'}).format(new Date());return new Date(Date.parse(date)-86400000).toISOString().slice(0,10)}
async function snapshot(url){
 const r=await fetch(url,{signal:AbortSignal.timeout(6000),cache:'no-store'})
 if(!r.ok)throw Error()
 const rows=(await r.text()).trim().split('\n').slice(1).map(l=>l.split(',')),d=rows[0][0].slice(0,10)
 if(![92,96,100].includes(rows.length)||!rows.every(([t,x],i)=>t.startsWith(d)&&Number.isFinite(parseFloat(x))&&Date.parse(t)===Date.parse(rows[0][0])+i*900000))throw Error()
 return {d,prices:rows.map(r=>+r[1]),labels:rows.map(r=>r[0].slice(11,16)),stored:true}
}
async function refresh(){
 if(loading)return
 loading=true;fail=false;let d=yesterday()
 try{
 if(!marketData){marketData=await snapshot('latest.csv').catch(()=>null);if(page===5)render()}
 if(marketData?.d===d)return
 let git=await snapshot('https://raw.githubusercontent.com/nelscore/lastfenster/main/latest.csv').catch(()=>null)
 if(git&&(!marketData||git.d>marketData.d))marketData=git
 if(marketData?.d===d)return
 let a=await (await fetch('https://api.energy-charts.info/price?bzn=DE-LU&start='+d+'&end='+d,{signal:AbortSignal.timeout(12000)})).json()
 let tm=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Berlin',dateStyle:'short',timeStyle:'short'}),times=a.unix_seconds,stamp=t=>tm.format(t*1000)
 if(a.unit!=='EUR / MWh'||![92,96,100].includes(times.length)||a.price.length!==times.length||!a.price.every(Number.isFinite)||!times.every((t,i)=>t===times[0]+i*900&&stamp(t).startsWith(d))||stamp(times[0]-900).startsWith(d)||stamp(times.at(-1)+900).startsWith(d))throw Error()
 marketData={d,prices:a.price,labels:times.map(t=>stamp(t).slice(-5))}
 }catch{fail=true}finally{loading=false;if(page===5)render()}
}
function market(){
 if(!marketData&&!fail&&!loading)refresh()
 let a=marketData
 return card(title('DE–LU / Energy-Charts',T('Latest complete day requested','Abfrage des Vortags')+' · '+yesterday())+'<p>'+T('Checks the dated snapshot first, then requests missing prices. Separate from the frozen 2025 case study. Berlin time.','Prüft zuerst den Datenstand und lädt fehlende Preise nach. Unabhängig von der Studie 2025. Berliner Zeit.')+'</p>'+(loading?T('Loading…','Laden…'):btn(T('Refresh','Aktualisieren'),'fail=false;refresh();render()'))+(fail?'<p class="pill warn">'+T('Latest feed unavailable. Check the snapshot date below.','Abruf fehlgeschlagen. Datum des Datenstands beachten.')+'</p>':'')+(a?'<h2>'+T('Data for ','Daten vom ')+a.d+'</h2>'+line(T('Average','Mittelwert'),E(sum(a.prices)/a.prices.length,2)+'/MWh')+line(T('Minimum','Minimum'),E(Math.min(...a.prices),2)+'/MWh')+line(T('Maximum','Maximum'),E(Math.max(...a.prices),2)+'/MWh')+line(T('Negative intervals','Negative Intervalle'),a.prices.filter(x=>x<0).length+' / '+a.prices.length):''),'wide')+(a?card(title('€/MWh',T('Quarter-hour profile','Viertelstundenprofil'))+'<div class="scroll"><table><tr><th>Berlin</th><th>+00</th><th>+15</th><th>+30</th><th>+45</th></tr>'+range(a.prices.length/4).map(i=>'<tr><th>'+a.labels[i*4]+'</th>'+a.prices.slice(i*4,i*4+4).map(x=>'<td>'+N(x,2)+'</td>').join('')+'</tr>').join('')+'</table></div>','wide'):'')
}
