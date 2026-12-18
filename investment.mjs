import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs/promises'
const w=Workbook.create(),[s,c,l]=['Decision','Cashflows','Replay'].map(k=>w.worksheets.add(k))
const val=(t,a,v)=>t.getRange(a).values=[[v]],fo=(t,a,v)=>t.getRange(a).formulas=[['='+v]],fmt=(t,a,p)=>t.getRange(a).setNumberFormat(p)
const money='#,##0.00;[Red](#,##0.00);"-"',pct='0.00%;[Red](0.00%);"-"'
function band(t,a,label){let r=t.getRange(a);r.merge();r.values=[[label]];r.format.fill='#113849';r.format.font={bold:true,color:'#FFFFFF',size:13};r.format.rowHeight=27}
function head(t,a,row){let r=t.getRange(a);r.values=[row];r.format.fill='#C8EDE0';r.format.font={bold:true,color:'#123C42'};r.format.rowHeight=22}
for(let t of [s,c,l]){
 t.showGridLines=false;t.getRange('A1:H32').format.columnWidth=17;t.getRange('A1:A32').format.columnWidth=26
 t.getRange('A1:H32').format.rowHeight=19;t.freezePanes.freezeRows(4)
}
band(l,'A1:H1','03    /    Historical replay     •     NRW batch, 2025     /     EUR')
band(l,'A2:H2','Source    /    ledger.csv    •    modeled costs, 251 operating days')
head(l,'A4:H4',['Day','08:00','Noon','Flexible','Peak cap','Forecast','PV MWh','Noon gain'])
let rows=JSON.parse((await fs.readFile('dashboard/results.js','utf8')).slice(8,-1)).days
l.getRange('A5:G255').values=rows.map(r=>[r.day,r.baseline_eur,r.fixed_eur,r.flex_eur,r.shave,r.expected,r.pv])
l.getRange('H5:H255').formulas=rows.map((_,i)=>['=B'+(i+5)+'-C'+(i+5)])
fmt(l,'B5:H256',money);val(l,'A256','Full year')
for(let k of 'BCDEFGH')fo(l,k+256,'SUM('+k+'5:'+k+'255)')
l.getRange('A256:H256').format.fill='#C8EDE0'
band(s,'A1:H1','01    /    LASTFENSTER     •     Peak shaving investment     /     EUR')
band(s,'A2:H2','Simulated 2025 dispatch    /    Fixed noon reference    /    Edit blue cells only')
head(s,'A4:B4',['Assumption','Value'])
head(s,'D4:E4',['Decision KPI','Result'])
s.getRange('D1:D25').format.columnWidth=27
s.getRange('B5:B11').format.fill='#E1F0FF';s.getRange('B5:B11').format.font.color='#1257AA'
let assumptions=[['Capex · EUR',250000],['O&M · EUR/year',4000],['Discount rate',.07],['Demand · EUR/kW/yr',100],['Realization',.85],['Budget · EUR/MWh',70],['Offer · EUR/MWh',90]]
s.getRange('A5:B11').values=assumptions;fmt(s,'B5:B11',money)
for(let a of ['B7','B9'])fmt(s,a,pct)
for(let i=0;i<7;i++){let a=s.getRange('B'+(5+i));a.dataValidation={rule:{type:'decimal',operator:'between',formula1:i===0?1:0,formula2:i===2||i===4?1:10000000}}}
for(let [i,[name,f]] of [['Gross benefit / yr','Replay!C256-Replay!E256+B13*B8'],['Net benefit / yr','E5-(1-B9)*ABS(E5)-B6'],['NPV','NPV(B7,Cashflows!B6:B15)-B5'],['ROI · 10 years','SUM(Cashflows!B5:B15)/B5'],['Annual IRR','IF(E6>0,IRR(Cashflows!B5:B15,-0.05),"N/A")'],['Payback · years','IF(E6<=0,"None",IF(B5/E6>10,"Beyond life",B5/E6))'],['Recommendation','IF(E7>0,"Validate","Defer")']].entries()){val(s,'D'+(5+i),name);fo(s,'E'+(5+i),f)}
fmt(s,'E5:E10',money);fmt(s,'E8:E9',pct);s.getRange('D11:E11').format.fill='#C8EDE0'
s.getRange('A13:B14').values=[['Avoided peak · kW',400],['MWh / batch',8]]
head(s,'A16:F16',['Demand scenario','EUR/kW/yr','Gross EUR','Net EUR','NPV','Decision'])
for(let i=17;i<=19;i++){
 val(s,'A'+i,['Half rate','Base rate','1.5 × rate'][i-17]);fo(s,'B'+i,'$B$8*'+[.5,1,1.5][i-17]);fo(s,'C'+i,'Replay!C256-Replay!E256+$B$13*B'+i)
 fo(s,'D'+i,'C'+i+'-(1-$B$9)*ABS(C'+i+')-$B$6');fo(s,'E'+i,'IF($B$7=0,10*D'+i+',D'+i+'*(1-(1+$B$7)^(-10))/$B$7)-$B$5');fo(s,'F'+i,'IF(E'+i+'>0,"Validate","Defer")')
}
fmt(s,'B17:E19',money)
head(s,'A21:F21',['Energy only','MWh','Budget','Forecast','Spot replay','Fixed offer'])
val(s,'A22','Noon · EUR');['COUNT(Replay!C5:C255)*B14','B22*B10','Replay!F256','Replay!C256','B22*B11'].forEach((x,i)=>fo(s,'BCDEF'[i]+'22',x));fmt(s,'B22:F22',money)
for(let [i,line] of ['Assumptions are illustrative. A 2 MW batch falls to a 1.6 MW cap only in this model.','Confirm the billing peak coincides with production. No site-wide peak reduction is guaranteed.','Ten equal year-end flows. Realization cuts upside and increases downside. No tax, residual value or inflation.','Replay includes battery wear at EUR 10 per discharged MWh. Demand charges enter separately.','Forecast uses the prior operating day. Spot replay is modeled spend at historical prices.'].entries()){
 let r=s.getRange('A'+(24+i)+':H'+(24+i));r.merge();r.values=[[line]];r.format.font.color='#49616B'
}
band(c,'A1:F1','02    /    Discounted cash flow     •     EUR')
head(c,'A4:E4',['Year','Net flow','PV factor','PV','Cumulative PV'])
for(let i=5;i<=15;i++){val(c,'A'+i,i-5);fo(c,'B'+i,i===5?'-Decision!B5':'Decision!$E$6');fo(c,'C'+i,'1/(1+Decision!$B$7)^A'+i);fo(c,'D'+i,'B'+i+'*C'+i);fo(c,'E'+i,'SUM($D$5:D'+i+')')}
fmt(c,'B5:E15',money);fmt(c,'C5:C15','0.0000')
head(c,'A17:B17',['Checks','Difference'])
val(c,'A18','NPV vs. decision');fo(c,'B18','E15-Decision!E7');val(c,'A19','NPV vs. base');fo(c,'B19','E15-Decision!E18');fmt(c,'B18:B19',money)
for(let v of [250000,100000,250000]){val(s,'B5',v);w.recalculate();console.log(s.getRange('E5:E11').values,c.getRange('B18:B19').values)}
await (await SpreadsheetFile.exportXlsx(w)).save('dashboard/Investment.xlsx')
