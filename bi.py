import pandas as pd,json,base64
from pathlib import Path
root=Path('powerbi')
def write(p,d):
 p=root/p;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(d,indent=2))
def meta(kind,ver='2.0.0',**kw):
 return {'$schema':f'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/{kind}/{ver}/schema.json',**kw}
write('Lastfenster.pbip',dict(version='1.0',artifacts=[dict(report=dict(path='Lastfenster.Report'))],settings=dict(enableAutoRecovery=True)))
write('Lastfenster.SemanticModel/definition.pbism',dict(version='1.0',settings={}))
write('Lastfenster.Report/definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../Lastfenster.SemanticModel'))))
d=pd.read_csv('schedule.csv');d['move']=(d.start_hour!=12).astype(int)
tables=[];rels=[]
def tab(name,df,measures={}):
 cols=[];casts=[]
 for k in df:
  typ,m={'O':('string','type text'),'f':('double','type number'),'i':('int64','Int64.Type')}[df[k].dtype.kind]
  cols.append(dict(name=k,dataType=typ,sourceColumn=k,summarizeBy='none'));casts.append('{"'+k+'",'+m+'}')
 b=base64.b64encode(df.to_csv(index=False).encode()).decode()
 expr='Table.TransformColumnTypes(Table.PromoteHeaders(Csv.Document(Binary.FromText("'+b+'",BinaryEncoding.Base64),[Delimiter=",",Encoding=65001])),{'+','.join(casts)+'},"en-US")'
 tables.append(dict(name=name,columns=cols,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))],measures=[dict(name=k,expression=v,formatString='#,0.00') for k,v in measures.items()]))
tab('Calendar',pd.DataFrame(dict(day=d.day,month=d.day.str[:7],weekday=pd.to_datetime(d.day).dt.day_name())))
tab('Shift',pd.DataFrame(dict(start_hour=range(6,19),label=[f'{i:02}:00' for i in range(6,19)])))
tab('Dispatch',d,{'Baseline EUR':'SUM(Dispatch[baseline_eur])','Fixed EUR':'SUM(Dispatch[fixed_eur])','Flex EUR':'SUM(Dispatch[flex_eur])','Fixed gain EUR':'[Baseline EUR] - [Fixed EUR]','Extra EUR':'[Fixed EUR] - [Flex EUR]','Moves':'SUM(Dispatch[move])','MWh':'8 * COUNTROWS(Dispatch)'})
for name,k in [('Calendar','day'),('Shift','start_hour')]:
 rels.append(dict(name='DispatchTo'+name,fromTable='Dispatch',fromColumn=k,toTable=name,toColumn=k))
write('Lastfenster.SemanticModel/model.bim',dict(name='Lastfenster',compatibilityLevel=1567,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables,relationships=rels)))
r=Path('Lastfenster.Report/definition')
write(r/'report.json',meta('report',themeCollection={}))
def uid(n):return f'{n:020}'
write(r/'pages/pages.json',meta('pagesMetadata','1.0.0',pageOrder=[uid(1),uid(2)],activePageName=uid(1)))
def field(s):
 t,k=s.split('.');return dict(field={('Measure' if (t=='Dispatch' or (t=='Plants' and k!='plant')) else 'Column'):dict(Expression=dict(SourceRef=dict(Entity=t)),Property=k)},queryRef=s,nativeQueryRef=k)
def visual(i,kind,pos,**fields):
 key=uid(10*j+i);x,y,w,h=pos
 write(path/'visuals'/key/'visual.json',meta('visualContainer','2.1.0',name=key,position=dict(x=x,y=y,width=w,height=h,z=i,tabOrder=i),visual=dict(visualType=kind,query=dict(queryState={k:dict(projections=[field(s) for s in v]) for k,v in fields.items()}))))
for j,name in enumerate(['Shift economics','Daily audit'],1):
 path=r/'pages'/uid(j)
 write(path/'page.json',meta('page',name=uid(j),displayName=name,displayOption='FitToPage',height=720,width=1280))
 visual(1,'slicer',(18,15,200,680),Values=['Calendar.month'])
 if j==1:
  visual(2,'clusteredColumnChart',(235,15,1020,355),Category=['Calendar.month'],Y=['Dispatch.Baseline EUR','Dispatch.Fixed EUR','Dispatch.Flex EUR'])
 else:
  visual(2,'slicer',(235,15,1010,140),Values=['Shift.label'])
 visual(3,'tableEx',(235,382 if j==1 else 170,1020,312 if j==1 else 525),Values=(['Calendar.month'] if j==1 else ['Calendar.day','Shift.label'])+['Dispatch.'+m['name'] for m in tables[-1]['measures']])
# Separate historical population: deliberately no relationships to simulated Dispatch.
tab('Plants',pd.read_csv('plants.csv'),{'Sites':'COUNTROWS(Plants)','Mean site peak kW':'AVERAGE(Plants[peak_kW])','Morning kW':'AVERAGE(Plants[am_kW])','Noon kW':'AVERAGE(Plants[pm_kW])','Observed MWh':'SUM(Plants[MWh])','Lower noon sites':'COUNTROWS(FILTER(Plants,Plants[pm_kW] < Plants[am_kW])) + 0'})
write('Lastfenster.SemanticModel/model.bim',dict(name='Lastfenster',compatibilityLevel=1567,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables,relationships=rels)))
write(r/'pages/pages.json',meta('pagesMetadata','1.0.0',pageOrder=[uid(1),uid(2),uid(3)],activePageName=uid(1)))
j=3;path=r/'pages'/uid(j)
write(path/'page.json',meta('page',name=uid(j),displayName='German plants | 2016–17 measured loads',displayOption='FitToPage',height=720,width=1280))
visual(1,'slicer',(18,15,215,675),Values=['Plants.plant'])
visual(2,'clusteredColumnChart',(250,15,1000,330),Category=['Plants.plant'],Y=['Plants.Morning kW','Plants.Noon kW'])
visual(3,'tableEx',(250,365,1000,335),Values=['Plants.plant','Plants.Mean site peak kW','Plants.Morning kW','Plants.Noon kW','Plants.Observed MWh','Plants.Lower noon sites'])
