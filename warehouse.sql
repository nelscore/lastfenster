CREATE SCHEMA IF NOT EXISTS lf;
CREATE TABLE IF NOT EXISTS lf.price (utc timestamptz PRIMARY KEY,eur_mwh numeric(12,4) NOT NULL, minutes smallint NOT NULL CHECK(minutes IN (15,60)));
CREATE TABLE IF NOT EXISTS lf.grid (utc timestamptz PRIMARY KEY,load_mw double precision NOT NULL CHECK(load_mw>0), solar_mw double precision NOT NULL CHECK(solar_mw>=0),renew_pct double precision NOT NULL);
CREATE TABLE IF NOT EXISTS lf.plant (plant text PRIMARY KEY,days integer NOT NULL CHECK(days>0),mwh double precision NOT NULL,peak_kw double precision NOT NULL CHECK(peak_kw>0));
CREATE TABLE IF NOT EXISTS lf.dispatch (day date PRIMARY KEY,baseline_eur numeric NOT NULL,fixed_eur numeric NOT NULL,flex_eur numeric NOT NULL,start_hour smallint CHECK(start_hour BETWEEN 6 AND 18));
CREATE OR REPLACE VIEW lf.daily AS
WITH h AS (SELECT date_trunc('hour',utc AT TIME ZONE 'UTC') AS hour_utc,sum(minutes*eur_mwh)/60 price FROM lf.price GROUP BY 1 HAVING sum(minutes)=60)
SELECT (g.utc AT TIME ZONE 'Europe/Berlin')::date AS day, sum(g.load_mw)/4 mwh,max(g.load_mw) peak_mw,avg(h.price) mean_price,count(*) intervals
FROM lf.grid g JOIN h ON h.hour_utc=date_trunc('hour',g.utc AT TIME ZONE 'UTC') GROUP BY 1;
CREATE OR REPLACE VIEW lf.benchmark AS
SELECT *,mwh*1000/(24*days*peak_kw) AS load_factor,percent_rank() OVER (PARTITION BY left(plant,4) ORDER BY mwh/days) AS energy_rank FROM lf.plant;
