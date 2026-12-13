"""Download a complete DE-LU local day, validate then atomically replace latest.csv."""
from datetime import datetime,timedelta,time
from zoneinfo import ZoneInfo
import csv,json,math,sys,urllib.request,os
from pathlib import Path
zone=ZoneInfo('Europe/Berlin')
def normalize(a,day):
 start=datetime.combine(day,time(),zone);end=start+timedelta(days=1)
 n=len(a['price']);duration=int(end.timestamp()-start.timestamp())
 assert n and duration%n==0 and duration//n in (900,3600)
 step=duration//n
 assert a['unit']=='EUR / MWh' and a['unix_seconds']==list(range(int(start.timestamp()),int(end.timestamp()),step))
 assert all(isinstance(v,(float,int)) and math.isfinite(v) for v in a['price'])
 return [(datetime.fromtimestamp(t,zone).isoformat(),v) for t,v in zip(a['unix_seconds'],a['price'])]
if __name__=='__main__':
 day=datetime.fromisoformat(sys.argv[1]).date() if len(sys.argv)>1 else datetime.now(zone).date()-timedelta(days=1)
 url=f'https://api.energy-charts.info/price?bzn=DE-LU&start={day}&end={day}'
 with urllib.request.urlopen(url,timeout=30) as r: rows=normalize(json.load(r),day)
 with open('latest.tmp','w',newline='') as f:
  w=csv.writer(f);w.writerow(['berlin','EUR_MWh']);w.writerows(rows)
 os.replace('latest.tmp','latest.csv')
 print(day,len(rows))
