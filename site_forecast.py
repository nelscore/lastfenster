"""Optional dated plant series, only after verified raw files are loaded."""
import pandas as pd
from demand import backtest,scores
def run():
    rows=[]
    for plant,d in pd.read_csv('plant_daily.csv',parse_dates=['day']).groupby('plant'):
        y=d.set_index('day').MWh.sort_index()
        if not y.index.is_unique or y.isna().any() or len(y)<300:
            raise ValueError(plant)
        rows.append(backtest(y).assign(plant=plant))
    result=pd.concat(rows)
    result['review']=~result.actual.between(result.low,result.high)
    result.to_csv('plant_predictions.csv',index=False)
    pd.concat([scores(x).assign(plant=k) for k,x in result.groupby('plant')]).to_csv('plant_scores.csv',index=False)
if __name__=='__main__':run()
