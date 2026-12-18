"""Fritz Braeuer (2020), Zenodo 3899018, CC BY 4.0. Derived operating profiles."""
from pathlib import Path
import pandas as pd,numpy as np,json,hashlib,urllib.request
out=[]; profiles=[]; audit=[]; daily=[]
for year,n,md,excluded in [(2016,20,'9552cb604242bb4aa778c76d574f93e8',['03-27','10-30']),(2017,30,'a79655288e18f84dddb242134353ab2f',['03-26','10-29'])]:
 f=Path(f'LoadProfile_{n}IPs_{year}.csv')
 if not f.exists():urllib.request.urlretrieve('https://zenodo.org/records/3899018/files/'+f.name+'?download=1',f)
 assert hashlib.md5(f.read_bytes()).hexdigest()==md
 x=pd.read_csv(f,sep=';',skiprows=1,index_col=0)
 x.index=pd.to_datetime(x.index.str[:19],format='%d.%m.%Y %H:%M:%S')-pd.Timedelta(minutes=15)
 days=x.index.normalize()
 valid=(x.notna().all(axis=1).groupby(days).sum()==96)&(x.groupby(days).size()==96)
 dates=valid[valid & ~valid.index.strftime('%m-%d').isin(excluded)].index
 keep=x[days.isin(dates)]
 assert len(dates)==(364 if year==2016 else 361)
 assert (keep.index==pd.DatetimeIndex([d+pd.Timedelta(minutes=15*i) for d in dates for i in range(96)])).all()
 assert np.isfinite(keep.values).all() and keep.min().min()>=0
 audit.append(dict(year=year,plants=n,rows=len(x),empty_intervals=int(x.isna().all(axis=1).sum()),used_days=len(dates),excluded_dates=' '.join(valid.index.difference(dates).strftime('%Y-%m-%d'))))
 for j,k in enumerate(x.columns):
  a=keep[k].values.reshape(-1,96);wd=a[dates.weekday<5];we=a[dates.weekday>=5]
  daily.append(pd.DataFrame(dict(day=dates,plant=f'{year} · LG {j+1:02}',MWh=a.sum(axis=1)/4000)))
  def peak(h):return wd[:,h*4:(h+4)*4].max(axis=1)
  am=peak(8);pm=peak(12)
  out.append(dict(plant=f'{year} · LG {j+1:02}',days=len(a),weekdays=len(wd),MWh=a.sum()/4000,peak_kW=a.max(),mean_kW=a.mean(),load_factor_pct=100*a.mean()/a.max(),am_kW=am.mean(),pm_kW=pm.mean(),lower_days=int((pm<am).sum()),lower_pct=100*(pm<am).mean(),highest_4h_avg_kW=max(wd[:,i:i+16].mean(axis=1).max() for i in range(24,73,4))))
  profiles.append([z.mean(axis=0).round(3).tolist() for z in [wd,we]])
d=pd.DataFrame(out).round(4);d.to_csv('plants.csv',index=False);pd.DataFrame(audit).to_csv('plant-audit.csv',index=False)
Path('plants.js').write_text('const plants='+json.dumps(d.to_dict('records'),allow_nan=False)+';const profiles='+json.dumps(profiles)+';')
print(audit);print(d.loc[d.peak_kW.idxmax()]);print((d.pm_kW<d.am_kW).sum(),(d.peak_kW>=2000).sum(),(d.highest_4h_avg_kW>=2000).sum())

pd.concat(daily).to_csv('plant_daily.csv',index=False)
