"""One transaction per batch. Idempotent correction-aware upserts."""
import os,json,logging,sys
from pathlib import Path
import pandas as pd
from grid import check

def history():
    g=pd.read_csv('grid.csv',index_col=0,parse_dates=True)
    check(g)
    yield 'grid',g.reset_index()
    yield 'plant',pd.read_csv('plants.csv')[['plant','days','MWh','peak_kW']]
    yield 'dispatch',pd.read_csv('schedule.csv')[['day','baseline_eur','fixed_eur','flex_eur','start_hour']]
    for year in [2023,2024,2025]:
        data=json.load(open(f'prices{year}.json'))
        times=pd.to_datetime(data['unix_seconds'],unit='s',utc=True)
        yield 'price',pd.DataFrame(dict(utc=times,price=data['price'],step=[60 if x<pd.Timestamp('2025-10-01',tz='Europe/Berlin') else 15 for x in times]))

def batches():
    if '--latest-only' not in sys.argv:
        yield from history()
    if '--latest' in sys.argv or '--latest-only' in sys.argv:
        a=pd.read_csv('latest.csv')
        t=pd.to_datetime(a.berlin,utc=True)
        from refresh import normalize,zone
        normalize({'price':a.EUR_MWh.tolist(),'unix_seconds':(t.astype('int64')//10**9).tolist(),'unit':'EUR / MWh'},t[0].tz_convert(zone).date())
        yield 'price',pd.DataFrame(dict(utc=t,price=a.EUR_MWh,step=int((t[1]-t[0]).total_seconds()/60)))

def statements():
    yield from (s.strip()+';' for s in Path('warehouse.sql').read_text().split(';') if s.strip())
    for name,d in batches():
        if d.isna().any().any() or d.iloc[:,0].duplicated().any(): raise ValueError(name)
        key={'dispatch':'day','plant':'plant'}.get(name,'utc')
        cols={'dispatch':'baseline_eur fixed_eur flex_eur start_hour','plant':'days mwh peak_kw','grid':'load_mw solar_mw renew_pct','price':'eur_mwh minutes'}[name].split()
        update=','.join(f'{c}=excluded.{c}' for c in cols)
        for i in range(0,len(d),400):
            # Fixed table whitelist. Quote CSV text as SQL literals for standalone replay.
            vals=','.join('('+','.join("'"+str(v).replace("'","''")+"'" for v in row)+')' for row in d.iloc[i:i+400].itertuples(index=False,name=None))
            yield f'INSERT INTO lf.{name} AS old VALUES {vals} ON CONFLICT({key}) DO UPDATE SET {update} WHERE old IS DISTINCT FROM excluded;'
        logging.info('%s validated %d',name,len(d))

if __name__=='__main__':
    logging.basicConfig(level=logging.INFO)
    if '--sql' in sys.argv:
        print('BEGIN;')
        for stmt in statements(): print(stmt.replace('\n',' '))
        print('COMMIT;')
    else:
        import psycopg
        with psycopg.connect(os.environ['DATABASE_URL']) as con:
            for stmt in statements(): con.execute(stmt)
