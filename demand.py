"""Rolling direct forecasts of daily MWh at the close of the origin date."""
import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def backtest(y):
    # Missing dates stay missing. All load features finish on/before t-h.
    y=y.asfreq('D')
    results=[]
    for h in [1,7]:
        past=y.shift(h)
        x=pd.DataFrame(dict(lag7=y.shift(7),lag14=y.shift(14),last=past,
                            week=past.rolling(7).mean(),weekend=(y.index.weekday>=5).astype(int),
                            dow=y.index.weekday,month=y.index.month),index=y.index)
        z=x.assign(actual=y).dropna()
        for origin in range(112,len(z),28):
            test=z.iloc[origin:origin+28]
            train=z.loc[:test.index[0]-pd.Timedelta(days=h)]
            X=train.drop(columns='actual')
            T=test.drop(columns='actual')
            models={'Seasonal':None,'Ridge':make_pipeline(StandardScaler(),Ridge(alpha=5)),
                    'Extra trees':ExtraTreesRegressor(n_estimators=80,min_samples_leaf=3,random_state=42)}
            for name,model in models.items():
                pred=test.lag7.values if model is None else model.fit(X,train.actual).predict(T)
                results.extend(zip(test.index,[h]*len(test),[name]*len(test),test.actual,pred,[train.index[-1]]*len(test)))
    df=pd.DataFrame(results,columns='date h model actual estimate train_end'.split())
    df['error']=abs(df.actual-df.estimate)
    parts=[]
    for (_,h),d in df.groupby(['model','h']):
        d=d.set_index('date').sort_index().copy()
        # Use only residuals already observable at each forecast origin.
        q=d.error.expanding(min_periods=42).quantile(.9,interpolation='higher').shift(h)
        d['low']=(d.estimate-q).clip(lower=0)
        d['high']=d.estimate+q
        parts.append(d.dropna().reset_index())
    out=pd.concat(parts,ignore_index=True)
    return out[out.date.isin(set.intersection(*(set(a.date) for _,a in out.groupby(['h','model']))))].copy()

def scores(f):
    rows=[]
    for (h,m),d in f.groupby(['h','model']):
        e=d.actual-d.estimate
        rows.append([h,m,len(d),abs(e).mean(),np.sqrt((e**2).mean()),100*abs(e).sum()/d.actual.sum(),100*d.actual.between(d.low,d.high).mean()])
    return pd.DataFrame(rows,columns='days model n MAE RMSE WAPE coverage'.split())
