"""Restricted charge/discharge windows prevent cycling at negative prices."""
import pyomo.environ as p
import numpy as np
import pandas as pd

def dispatch(prices,limit=1.6):
    m=p.ConcreteModel()
    H=list(range(6,22))
    m.rate=p.Param(H,mutable=True,initialize=0)
    m.grid=p.Var(H,bounds=(0,limit))
    m.soc=p.Var(range(6,23),bounds=(0,2))
    m.soc[6].fix(0)
    m.soc[22].fix(0)
    m.c=p.Var(H,bounds=lambda m,t:(0,.6 if t<12 else 0))
    m.d=p.Var(H,bounds=lambda m,t:(0,.6 if 12<=t<16 else 0))
    m.balance=p.Constraint(H,rule=lambda m,t:m.grid[t]==2*(12<=t<16)+m.c[t]-m.d[t])
    m.state=p.Constraint(H,rule=lambda m,t:m.soc[t+1]==m.soc[t]+.95*m.c[t]-m.d[t]/.95)
    m.bill=p.Objective(expr=sum(m.rate[t]*m.grid[t]+10*m.d[t] for t in H))
    solver=p.SolverFactory('appsi_highs')
    rows=[]
    for day,a in prices.groupby('day'):
        assert list(a.hr)==H
        for t,r in zip(H,a.q/400): m.rate[t]=r
        p.assert_optimal_termination(solver.solve(m))
        for t in H:
            rows.append([day,t,*map(p.value,[m.rate[t],m.grid[t],m.c[t],m.d[t],m.soc[t+1]])])
    return pd.DataFrame(rows,columns='day hr price grid charge discharge soc_end'.split())

if __name__=='__main__':
    s=pd.read_csv('slots.csv')
    for cap in [1.6,2.0]:
        d=dispatch(s[s.day>='2025'],cap)
        d.to_csv(f'battery{cap}.csv',index=False)
        print(cap,d.grid.max(),(d.grid*d.price+10*d.discharge).sum())
