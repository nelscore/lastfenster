import logging,json,shutil
from pathlib import Path
import numpy as np
import pandas as pd
from grid import check
from demand import backtest,scores

def assemble():
    g=pd.read_csv('grid.csv',index_col=0,parse_dates=True)
    check(g)
    g=g.tz_convert('Europe/Berlin')
    y=g.load.resample('D').sum()/4
    forecasts=backtest(y)
    forecasts.to_csv('demand.csv',index=False)
    metrics=scores(forecasts)
    metrics.to_csv('metrics.csv',index=False)
    logging.info('\n%s',metrics)
    best=forecasts.query("h==1 and model=='Ridge'").copy()
    best['flag']=~best.actual.between(best.low,best.high)
    best.date=best.date.dt.strftime('%Y-%m-%d')
    best=best.drop(columns=['train_end','model','h','error'])
    a=json.load(open('prices2025.json'))
    p=pd.Series(a['price'],index=pd.to_datetime(a['unix_seconds'],unit='s',utc=True)).resample('h').mean().tz_convert(g.index.tz)
    assert p.index.equals(g.resample('h').mean().index)
    ms=[]
    for month,v in p.groupby(p.index.month):
        b=g[g.index.month==month]
        ms.append([int(month),v.mean(),v.std(),v.quantile(.95),int((v<0).sum()),v.max(),b.renewable.mean(),b.load.mean(),len(v)])
    market=pd.DataFrame(ms,columns='month mean sd p95 negative max renew load hours'.split())
    market.to_csv('market.csv',index=False)
    a=pd.read_csv('slots.csv').query("day>='2025'").copy()
    t=pd.to_datetime(a.day).dt.tz_localize(g.index.tz)+pd.to_timedelta(a.hr,unit='h')
    a['pv']=g.solar.resample('h').mean().reindex(t).to_numpy()/g.solar.max()
    a['pv_eur']=a.pv*a.q/400
    solar=a.query('12<=hr<16').groupby('day')[['pv','pv_eur']].sum()
    s=pd.read_csv('schedule.csv').set_index('day').join(solar)
    for cap,name in [(1.6,'shave'),(2.0,'trade')]:
        d=pd.read_csv(f'battery{cap}.csv')
        d['eur']=d.grid*d.price+d.discharge*10
        s[name]=d.groupby('day').eur.sum()
        s[name+'_mwh']=d.groupby('day').grid.sum()
    pred=pd.read_csv('predictions.csv').query('12<=hr<16')
    s['expected']=2*pred.groupby('day').previous.sum()
    assert np.isfinite(s.values).all()
    s.reset_index().to_csv('ledger.csv',index=False)
    logging.info('\n%s',s.sum())
    out=dict(market=market,days=s.reset_index(),metrics=metrics,forecast=best,
             hours=a[['day','hr','q']],audit=pd.read_csv('audit.csv'))
    for name in ['data.js','scores.js','plants.js','predictions.csv','latest.csv','plants.csv','plant-audit.csv','Lastfenster.xlsx','Lastfenster.pdf']:
        shutil.copy(name,'dashboard')
    Path('dashboard/results.js').write_text('const R='+json.dumps({k:json.loads(v.to_json(orient='records',double_precision=9)) for k,v in out.items()},separators=(',',':'))+';')
if __name__=='__main__':
    logging.basicConfig(level=logging.INFO)
    assemble()
