"""Freeze and validate national load separately from site benchmarks."""
import json, urllib.request, logging, sys
import pandas as pd
import numpy as np
from pathlib import Path

URL='https://api.energy-charts.info/public_power?country=de&start=2025-01-01&end=2025-12-31'
def extract(source):
    data=json.loads(source)
    idx=pd.to_datetime(data['unix_seconds'],unit='s',utc=True)
    columns={x['name']:x['data'] for x in data['production_types']}
    frame=pd.DataFrame({k:columns[v] for k,v in [('load','Load'),('solar','Solar'),('renewable','Renewable share of load')]},index=idx)
    check(frame)
    return frame

def check(frame):
    expected=pd.date_range('2025-01-01','2026-01-01',tz='Europe/Berlin',freq='15min',inclusive='left').tz_convert('UTC')
    if not frame.index.equals(expected) or not np.isfinite(frame.values).all() or frame.load.min()<=0 or frame.solar.min()<0:
        raise ValueError('Invalid grid values, missing or repeated quarter hours')

if __name__=='__main__':
    raw=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(URL,timeout=60).read()
    df=extract(raw)
    df.to_csv('grid.tmp',index_label='utc')
    Path('grid.tmp').replace('grid.csv')
    print(df.describe())
