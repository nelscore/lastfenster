{{ config(materialized='table') }}
with base as (
{% if target.type == 'duckdb' %}
select * from read_csv_auto('../schedule.csv')
{% else %}
select * from lf.dispatch
{% endif %}
), agg as (
select date_trunc('month',day) as period,count(*) batches,sum(baseline_eur-fixed_eur) gain,sum(fixed_eur-flex_eur) incremental from base group by 1
)
select *,sum(gain) over(order by period rows unbounded preceding) ytd_gain from agg
