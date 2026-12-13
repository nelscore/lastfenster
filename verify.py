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
for f in r.rglob('*.json'):
 obj=read(f);u=obj['$schema']
 Draft7Validator(reg.contents(u),registry=reg).validate(obj)
 if f.name=='visual.json':
  for p in obj['visual']['query']['queryState'].values():
   for proj in p['projections']:
    kind,info=next(iter(proj['field'].items()))
    assert info['Property'] in fields[info['Expression']['SourceRef']['Entity']][kind]
print('PASS Microsoft PBIR schemas, visual field bindings, relationships and embedded data:',len(list(r.rglob('*.json'))),'report files')
