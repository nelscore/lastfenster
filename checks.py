import pandas as pd,json,datetime as dt,base64
from pathlib import Path
from refresh import normalize
d=pd.read_csv('schedule.csv')
assert len(d)==251 and d.day.is_unique and (d.start_hour!=12).sum()==31
assert abs((d.baseline_eur-d.fixed_eur).sum()-66537.405)<1e-6
assert abs((d.fixed_eur-d.flex_eur).sum()-2774.395)<1e-6
for day,count in [('2025-03-30',23),('2025-10-26',100),('2025-11-25',96)]:
 a=json.load(open('prices2025.json'));from refresh import zone
 ix=[i for i,t in enumerate(a['unix_seconds']) if str(dt.datetime.fromtimestamp(t,zone).date())==day]
 for k in ['price','unix_seconds']:a[k]=[a[k][i] for i in ix]
 assert len(normalize(a,dt.date.fromisoformat(day)))==count
 a['price'][0]=None
 try: normalize(a,dt.date.fromisoformat(day))
 except AssertionError:pass
 else:raise ValueError('null accepted')
for p in Path('powerbi').rglob('*'):
 if p.is_file() and p.suffix in ['.bim','.json','.pbip','.pbir','.pbism']:json.loads(p.read_text())
m=json.load(open('powerbi/Lastfenster.SemanticModel/model.bim'))['model']
for t in m['tables']:
 b=t['partitions'][0]['source']['expression'].split('"')[1]
 assert len(base64.b64decode(b).splitlines())==1+({'Shift':13,'Plants':50,'Market':12,'Accuracy':6,'Quality':3,'Cases':3}.get(t['name'],251))
z=pd.read_csv('predictions.csv')
assert len(z)==4016 and round((z.actual-z.boost).abs().mean(),2)==28.28
print('PASS schedule, DST boundaries, null rejection, BI snapshots, forecast')
