import pandas as pd, holidays, duckdb,json,hashlib
from pathlib import Path
from decimal import Decimal
import numpy as np
import datetime as dt
from zoneinfo import ZoneInfo
rows=[]; audit=[]
for year in [2023,2024,2025]:
 f=Path(f'prices{year}.json')
 a=json.loads(f.read_text(),parse_float=Decimal)
 assert a['unit']=='EUR / MWh' and 'CC BY 4.0' in a['license_info']
 tz=ZoneInfo('Europe/Berlin')
 first=int(dt.datetime(year,1,1,tzinfo=tz).timestamp())
 last=int(dt.datetime(year+1,1,1,tzinfo=tz).timestamp())
 split=min(last,int(dt.datetime(2025,10,1,tzinfo=tz).timestamp()))
 assert a['unix_seconds']==list(range(first,split,3600))+list(range(split,last,900))
 assert len(a['price'])==len(a['unix_seconds']) and all(p!=None and p*100==int(p*100) for p in a['price'])
 q=[int(x*100) for x in a['price']]
 k=(split-first)//3600
 hourly=[4*x for x in q[:k]]+[sum(q[j:j+4]) for j in range(k,len(q),4)]
 cal=holidays.Germany(years=year,subdiv='NW')
 work={}
 for i,v in enumerate(hourly):
  t=dt.datetime.fromtimestamp(first+i*3600,tz)
  if t.weekday()<5 and t.date() not in cal and 6<=t.hour<22:
   work.setdefault(str(t.date()),[]).append(v)
 assert all(len(v)==16 for v in work.values())
 rows.extend([[day,*v] for day,v in work.items()])
 audit.append([year,len(q),len(hourly),len(work),round(sum(hourly)/len(hourly)/400,2),sum(v<0 for v in hourly),sum(round(Decimal(v)/400,2)<0 for v in hourly),hashlib.sha256(f.read_bytes()).hexdigest()])
print(audit)
pd.DataFrame(audit,columns='year native hours workdays mean negative negative_rounded sha256'.split()).to_csv('audit.csv',index=False)
Path('data.js').write_text('const data='+json.dumps(rows,separators=(',',':'))+';')
slots=pd.DataFrame([(r[0],6+i,x) for r in rows for i,x in enumerate(r[1:])],columns=['day','hr','q'])
slots.to_csv('slots.csv',index=False)
con=duckdb.connect()
con.register('slots',slots)
df=con.execute(Path('windows.sql').read_text()).df()
def cost(r,h):return 2*sum(r[h-5:h-1])
H=range(6,19)
best=min(H,key=lambda h:sum(cost(r,h) for r in rows if r[0]<'2025'))
assert best==con.execute('select * from fixed').fetchone()[0]
for r,t in zip([r for r in rows if r[0]>='2025'],df.itertuples(),strict=True):
 b=cost(r,best)
 m,h=min((cost(r,h),h) for h in H)
 assert (t.day,t.baseline_eur,t.fixed_eur,t.min_eur,t.start_hour,t.flex_eur)==(r[0],cost(r,8)/400,b/400,m/400,h if b-m>48000 else best,min(b,m+48000)/400)
df.to_csv('schedule.csv',index=False)
print(best,df.sum(numeric_only=True),sum(df.start_hour!=best))
print((df.baseline_eur-df.fixed_eur).groupby(df.day.str[:7]).sum())
print(df.loc[(df.fixed_eur-df.flex_eur).idxmax()])
