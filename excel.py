import pandas as pd,xlsxwriter as x
d=pd.read_csv('schedule.csv')
w=x.Workbook('Lastfenster.xlsx')
s=w.add_worksheet('Decision');t=w.add_worksheet('Daily');a=w.add_worksheet('Audit')
def sty(bg,fg='#112F2B',size=11,fmt='General'):
 return w.add_format(dict(bg_color=bg,font_color=fg,bold=True,font_size=size,num_format=fmt,valign='vcenter'))
head=sty('#103632','white',13);title=sty('#103632','#C0F965',20);label=sty('#E6EFE8');money='€#,##0.00;[Red](€#,##0.00);–'
m=w.add_format({'num_format':money});edit=sty('#CCFF77','#11362A',12,money)
for tab in [s,t,a]:
 tab.hide_gridlines(2);tab.set_landscape();tab.fit_to_pages(1,0);tab.set_default_row(22);tab.set_column('A:J',18)
s.merge_range('A1:H2','  LASTFENSTER    /    2025     •     NRW     /     2 MW × 4 h',title)
s.merge_range('A3:H3','  EDIT GREEN CELLS     /     251 batches     •     08:00 baseline     •     12:00 trained start     •     EUR',head)
s.write('A5','Fee per move',label);s.write('B5',120,edit);s.write('D5','Annual overhead',label);s.write('E5',5000,edit)
for cell in ['B5','E5']:s.data_validation(cell,dict(validate='decimal',criteria='between',minimum=0,maximum=1000000))
t.write_row(0,0,['Date','08:00 €','12:00 €','Cheapest €','Gross gap €','Move (1/0)','Flex incl. fee €','Fixed gain €','Extra gain €','Cheapest hour'],label)
import numpy as np
p=pd.read_csv('slots.csv').query("day>='2025-01-01'").q.values.reshape(-1,16)
for i,(date,b,f,c,start,g) in enumerate(d.itertuples(index=False,name=None),2):
 t.write(i-1,0,date)
 t.write_row(i-1,1,[b,f,c],m)
 for j,(expr,v) in enumerate([(f'ROUND(C{i}-D{i},4)',round(f-c,4)),(f'--(E{i}>Decision!$B$5)',int(round(f-c,4)>120)),(f'IF(F{i},D{i}+Decision!$B$5,C{i})',g),(f'B{i}-C{i}',b-f),(f'C{i}-G{i}',f-g)],4):
  t.write_formula(i-1,j,'='+expr,None if j==5 else m,v)
 t.write(i-1,9,int(np.argmin(np.convolve(p[i-2],np.ones(4),'valid')))+6)
t.autofilter('A1:J252');t.freeze_panes(1,1);t.conditional_format('I2:I252',dict(type='data_bar',bar_color='#70CE94'))
s.write_row('A7',['Month','08:00','12:00','Flex incl. fee','Moves','Fixed gain','Flex extra','After overhead¹'],label)
for i,(mo,z) in enumerate(d.groupby(d.day.str[:7]),8):
 s.write('A'+str(i),mo,label)
 for j,(col,v) in enumerate(zip('BCGFHI',[z.baseline_eur.sum(),z.fixed_eur.sum(),z.flex_eur.sum(),sum(z.start_hour!=12),(z.baseline_eur-z.fixed_eur).sum(),(z.fixed_eur-z.flex_eur).sum()]),1):
  s.write_formula(i-1,j,f'=SUMIF(Daily!A2:A252,A{i}&"*",Daily!{col}2:{col}252)',None if col=='F' else m,v)
 s.write_formula(f'H{i}',f'=G{i}-$E$5/12',m,v-5000/12)
s.write('A20','YEAR',head)
for col,v in zip('BCDEFGH',[195034.535,128497.13,125722.735,31,66537.405,2774.395,-2225.605]):
 s.write_formula(col+'20',f'=SUM({col}8:{col}19)',label if col=='E' else m,v)
ch=w.add_chart({'type':'column'})
for col,color in zip('BC',['#194E4B','#80BF37']):
 ch.add_series(dict(name='=Decision!$'+col+'$7',categories='=Decision!$A$8:$A$19',values=f'=Decision!${col}$8:${col}$19',fill={'color':color},border={'none':True}))
ch.set_title({'name':'Monthly wholesale cost   /   08:00 vs 12:00 (€)'});ch.set_size({'width':950,'height':280});s.insert_chart('A22',ch)
s.merge_range('A33:H33','¹ Flex vs fixed, overhead spread evenly. Hypothetical plant, full spot exposure. Excludes tariffs, taxes, peak and staffing costs.',label)
s.merge_range('A34:H34','Nelsan Meher   /   Bundesnetzagentur | SMARD.de via Energy-Charts   /   CC BY 4.0   /   See Audit for lineage.',label)
a.set_column('H:H',78)
for i,line in enumerate(open('audit.csv')):a.write_row(i,0,line.strip().split(','),label if not i else None)
for i,l in enumerate(['Source   https://api.energy-charts.info/price?bzn=DE-LU&start=2025-01-01&end=2025-12-31   (also 2023 and 2024)','License   https://creativecommons.org/licenses/by/4.0/   •   Hourly means, local workdays and model outputs derived from raw prices.','Europe/Berlin   •   Weekdays excluding NRW holidays. 06–22 operating hours. 2023–24 cheapest common start locked for 2025.','Move only when gross gap exceeds fee. Cheapest hour is before fees. Flex includes fees, excludes annual overhead.','Daily table is a fixed-geometry model. Use the web app to resize batches.'],6):a.merge_range(i,0,i,7,l,label)
w.close()
