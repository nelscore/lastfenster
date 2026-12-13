-- q = EUR/MWh multiplied by 400. Each batch uses 2 MW for 4 hours.
create temp table windows as
with w as (select day, hr, 2*sum(q) over(partition by day order by hr rows between current row and 3 following) cost
from slots)
select * from w where hr<=18;
create temp table fixed as
select hr from windows where day<'2025-01-01' group by hr order by sum(cost),hr limit 1;
with ranks as (
select day,hr,cost,
max(cost) filter(where hr=8) over(partition by day) legacy,
max(cost) filter(where hr=(select hr from fixed)) over(partition by day) standard,
row_number() over(partition by day order by cost,hr) r
from windows where day>='2025-01-01')
select day, legacy/400 as baseline_eur, standard/400 as fixed_eur, cost/400 as min_eur,
(case when standard-cost>48000 then hr else (select hr from fixed) end) start_hour,
least(standard,cost+48000)/400 as flex_eur
from ranks where r=1 order by day;
