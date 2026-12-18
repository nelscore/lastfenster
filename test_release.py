import unittest, json, io, base64, hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import pandas as pd
import numpy as np
from grid import check
from demand import scores

class Release(unittest.TestCase):
    def test_clock(self):
        g=pd.read_csv('grid.csv',index_col=0,parse_dates=True)
        check(g)
        for broken in [g.iloc[1:],pd.concat([g,g.iloc[-1:]]),g.assign(load=np.nan)]:
            with self.assertRaises(ValueError): check(broken)
        self.assertEqual(sorted(g.tz_convert('Europe/Berlin').resample('D').size().unique()),[92,96,100])
        self.assertAlmostEqual(g.load.sum()/4,465817672.75,4)

    def test_plants(self):
        a=pd.read_csv('plants.csv')
        self.assertEqual((a.pm_kW<a.am_kW).sum(),35)
        self.assertEqual((a.highest_4h_avg_kW>=2000).sum(),4)
        self.assertEqual(a.days.sum()*96,1738560)
        np.testing.assert_allclose(a.mean_kW*24*a.days/1e3,a.MWh,atol=.001)
        np.testing.assert_allclose(a.mean_kW/a.peak_kW*100,a.load_factor_pct,atol=.002)

    def test_soc(self):
        for cap in [1.6,2.0]:
            t=pd.read_csv(f'battery{cap}.csv')
            self.assertEqual(len(t),4016)
            self.assertTrue((t.grid.between(-1e-7,cap+1e-7)&t.soc_end.between(-1e-7,2+1e-7)).all())
            self.assertTrue((t.charge.between(-1e-7,.600001)&t.discharge.between(-1e-7,.600001)).all())
            self.assertLess(abs(t.charge*t.discharge).max(),1e-7)
            np.testing.assert_allclose(t.soc_end,(.95*t.charge-t.discharge/.95).groupby(t.day).cumsum(),atol=1e-7)
            np.testing.assert_allclose(t.groupby('day').soc_end.last(),0,atol=1e-7)
            np.testing.assert_allclose(t.grid,2*t.hr.between(12,15)+t.charge-t.discharge,atol=1e-7)
            self.assertAlmostEqual((t.grid*t.price+10*t.discharge).sum(),143257.656895 if cap<2 else 127165.956193,3)

    def test_forecast(self):
        t=pd.read_csv('demand.csv')
        delta=pd.to_datetime(t.date.str[:10])-pd.to_datetime(t.train_end.str[:10])
        self.assertTrue((delta.dt.days>=t.h).all())
        self.assertEqual(t.groupby(['h','model']).size().tolist(),[191]*6)
        self.assertTrue((t.low<=t.high).all())
        g=pd.read_csv('grid.csv',index_col=0,parse_dates=True).tz_convert('Europe/Berlin')
        y=g.load.resample('D').sum()/4
        t0=t[t.model=='Seasonal']
        np.testing.assert_allclose(t0.estimate,y.shift(7).reindex(pd.to_datetime(t0.date,utc=True)))
        pd.testing.assert_frame_equal(scores(t),pd.read_csv('metrics.csv'))

    def test_release(self):
        r=json.loads(Path('dashboard/results.js').read_text()[8:-1])
        for k,f in [('metrics','metrics'),('market','market'),('days','ledger'),('audit','audit')]:
            pd.testing.assert_frame_equal(pd.DataFrame(r[k]),pd.read_csv(f+'.csv'),check_dtype=False,atol=1e-7)
        d=pd.DataFrame(r['days'])
        self.assertAlmostEqual(d.pv.sum()*.344,154.265834,3)
        self.assertAlmostEqual(d.expected.sum(),128446.695,3)
        self.assertEqual(sum(x['negative'] for x in r['market']),576)
        for x in r['audit']:
            self.assertEqual(hashlib.sha256(Path('prices%d.json'%x['year']).read_bytes()).hexdigest(),x['sha256'])
        model=json.loads(Path('powerbi/Lastfenster.SemanticModel/model.bim').read_text())
        for table in model['model']['tables']:
            data=base64.b64decode(table['partitions'][0]['source']['expression'].split('"')[1])
            f={'Market':'market','Options':'ledger','Accuracy':'metrics','Quality':'audit'}.get(table['name'])
            if f:
                source=pd.read_csv(io.BytesIO(data))
                if f=='metrics':
                    self.assertTrue((source.pop('series')==source.days.astype(str)+'d | '+source.model).all())
                pd.testing.assert_frame_equal(source,pd.read_csv(f+'.csv')[source.columns])
        with ZipFile('dashboard/Investment.xlsx') as z:
            for i in range(1,4):
                sheet=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
                self.assertFalse(sheet.findall('.//{*}c[@t="e"]'))
                if i==1:self.assertAlmostEqual(float(sheet.find('.//{*}c[@r="E7"]/{*}v').text),-127413.553371,3)
if __name__=='__main__':unittest.main()
