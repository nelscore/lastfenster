import json,hashlib,base64,io
from pathlib import Path
from jsonschema import Draft7Validator
from referencing import Registry,Resource
import pandas as pd
def read(p):return json.loads(Path(p).read_text())
r=Path('powerbi/Lastfenster.Report/definition')
reg=Registry()
for u in read('schema/list.json'):
 sc=read('schema/'+hashlib.md5(u.encode()).hexdigest()+'.json')
 reg=reg.with_resource(u,Resource.from_contents(sc))
m=read('powerbi/Lastfenster.SemanticModel/model.bim')['model']
import re
for source in [Path('DesktopChecks.dax').read_text(),Path('acceptance.dax').read_text(),*(m['expression'] for t in m['tables'] for m in t['measures'])]:
 assert not re.search(r"(?<!')\bCases(?=\[|,)",source), 'Quote the DAX reserved name Cases'
fields={};frames={}
for t in m['tables']:
 name=t['name']
 b=t['partitions'][0]['source']['expression'].split('"')[1]
 frames[name]=pd.read_csv(io.BytesIO(base64.b64decode(b)))
 fields[name]={k: {c['name'] for c in t[v]} for k,v in [('Measure','measures'),('Column','columns')]}
 assert set(frames[name].columns)==fields[name]['Column']
for rel in m['relationships']:
 a=frames[rel['fromTable']][rel['fromColumn']];b=frames[rel['toTable']][rel['toColumn']]
 assert b.is_unique and a.isin(b).all()
pd.testing.assert_frame_equal(frames['Plants'],pd.read_csv('plants.csv'))
pd.testing.assert_frame_equal(frames['Dispatch'].drop(columns='move'),pd.read_csv('schedule.csv'))
assert sum(frames['Plants'].pm_kW<frames['Plants'].am_kW)==35
assert read(r/'version.json')=={'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json','version':'2.0.0'}
assert (r/'report.json').is_file()
for f in r.rglob('*.json'):
 obj=read(f);u=obj['$schema']
 Draft7Validator(reg.contents(u),registry=reg).validate(obj)
 if f.name=='visual.json':
  for p in obj['visual']['query']['queryState'].values():
   for proj in p['projections']:
    kind,info=next(iter(proj['field'].items()))
    assert info['Property'] in fields[info['Expression']['SourceRef']['Entity']][kind]
print('PASS Microsoft PBIR schemas, visual field bindings, relationships and embedded data:',len(list(r.rglob('*.json'))),'report files')
pages=read(r/'pages/pages.json')
assert len(set(pages['pageOrder']))==10 and pages['activePageName'] in pages['pageOrder']
for key in pages['pageOrder']:
 folder=r/'pages'/key
 assert read(folder/'page.json')['name']==key
 assert len(list(folder.glob('visuals/*/visual.json')))==3
assert frames['Accuracy'].series.is_unique
for c in frames['Cases'].itertuples():
 gross=c.rate*c.peak_delta+(frames['Options'].fixed_eur-frames['Options'].shave).sum()
 net=gross-(1-c.realization)*abs(gross)-c.opex
 npv=sum(net/(1+c.discount)**t for t in range(1,c.years+1))-c.capex
 assert abs(npv-{50:-246814,100:-127414,150:-8013}[c.rate])<1
print('PASS 10 pages, 30 visuals, 3 independent discounted cash-flow references')
