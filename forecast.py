"""One-day-ahead price backtest, historical workdays only."""
import pandas as pd,numpy as np,json
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
a=pd.read_csv('slots.csv')
p=a.q.to_numpy().reshape(-1,16)/400
dt=pd.DatetimeIndex(a.day.unique())
# Previous operating day and previous five available operating days only.
X=[];y=[]
for i in range(5,len(dt)):
 for h in range(16):
  X.append([h+6,dt[i].weekday(),dt[i].month,p[i-1,h],p[i-5,h],p[i-5:i,h].mean(),p[i-1].mean(),p[i-5:i].std()])
  y.append(p[i,h])
n=16*((dt.year<2025).sum()-5)
assert n==7936 and dt[5+n//16].year==2025
X=np.array(X);y=np.array(y)
with threadpool_limits(1):
 model=HistGradientBoostingRegressor(max_iter=120,max_leaf_nodes=15,learning_rate=.06,random_state=42,early_stopping=False)
 model.fit(X[:n],y[:n]);pred=model.predict(X[n:])
out=a.iloc[80+n:,:2].copy()
out['actual']=y[n:];out['previous']=X[n:,3];out['mean5']=X[n:,5];out['boost']=pred
assert len(out)==4016 and np.isfinite(pred).all()
out.to_csv('predictions.csv',index=False,float_format='%.6f')
def scores(z):
 return [[round(abs(z[k]-z.actual).mean(),2),round(np.mean((z[k]-z.actual)**2)**.5,2)] for k in ('previous','mean5','boost')]
results=[scores(out)]+[scores(z) for _,z in out.groupby(out.day.str[:7])]
print(results[0])
open('scores.js','w').write('const scores='+json.dumps(results)+';')
