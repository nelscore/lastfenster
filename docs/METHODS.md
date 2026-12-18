# Data contracts and architecture

```mermaid
flowchart TD
 A[SMARD via Energy-Charts] --> B[Validate UTC and interval widths]
 B --> C[DuckDB operating windows]
 C --> D[Shift ledger and Pyomo dispatch]
 E[German public power] --> F[National daily load and solar proxy]
 F --> G[Rolling demand backtests]
 F --> D
 H[Zenodo plant cohorts] --> I[Independent site benchmarks]
 B --> J[(PostgreSQL)]
 D --> J
 I --> J
 J --> K[dbt monthly reconciliation]
 D --> L[Versioned reporting snapshots]
 G --> L
 I --> L
 L --> M[Web dashboard]
 L --> N[Power Query and DAX]
 D --> O[Excel investment model]
```

The web release uses frozen files. PostgreSQL is an optional parallel warehouse. No production site connects to it. The SQL DDL in warehouse.sql is authoritative.

| Object and grain | Fields and definition |
|---|---|
| lf.price, one UTC start | utc PK, eur_mwh in EUR/MWh, minutes 15 or 60. Average by duration before joining grid intervals. |
| lf.grid / grid.csv, UTC quarter hour | utc PK, load and solar MW, renewable share of domestic load in percent. Above 100% is possible. |
| lf.daily, Berlin day | UTC-hour join, sum MW × 0.25 h, max MW, interval-weighted mean price. DST days have 92 or 100 slots. |
| lf.plant / plants.csv, site in a single cohort | plant PK, days, weekdays, MWh, peak and mean kW. Load factor = mean / peak. Rank within year. No physical or economic efficiency claim without output. |
| plants.js, site × day type × local quarter | Weekday and weekend mean kW. AM and PM in plants.csv average each weekday's maximum from 08–12 and 12–16. lower_pct counts strictly smaller PM peaks. |
| lf.dispatch / schedule.csv, workday | day PK, baseline, fixed, minimum and flexible EUR, chosen start hour. 13 feasible hourly starts. A tie stays at noon after the fee. |
| slots.csv, day × hour | q is 400 times the hourly EUR/MWh price. Four consecutive slots × 2 MW give batch EUR after dividing by 400. |
| ledger.csv, day | dispatch plus expected EUR, concurrent PV MWh and value, shave and trade EUR including wear, and respective imported MWh. |
| battery*.csv, operating hour | grid, charge and discharge in MW for one hour. soc_end is stored MWh. price is EUR/MWh. |
| predictions.csv, workday × hour | 2025 price actual, previous day, five-day mean and boosting forecasts in EUR/MWh. |
| demand.csv, target date × horizon × method | National daily MWh actual, estimate, absolute error, low/high, last fit date. metrics.csv holds aggregate scores. |
| market.csv, month | Sample hourly standard deviation, arithmetic mean, empirical P95, maximum, negative hour count and average quarter-hour grid measures. |
| audit.csv and plant-audit.csv | Source counts, price digests, exclusions and retained days. dbt monthly rolls schedule into gain, incremental gain and cumulative gain. |

## Source register

- [Fritz Braeuer, 2020, v1.0](https://doi.org/10.5281/zenodo.3899018), CC BY 4.0. Twenty German industrial sites in 2016 and thirty others in 2017. Quarter-hour ends shifted to starts. Excluded both clock-change dates each year and 30–31 December 2017. No interpolation. The earlier extraction retained 1,738,560 readings represented by summary files here. Weekdays include holidays. Raw CSV downloads are separate.
- [Bundesnetzagentur / SMARD via Fraunhofer ISE](https://api.energy-charts.info/price?bzn=DE-LU&start=2025-01-01&end=2025-12-31), CC BY 4.0. Same annual query for 2023–24. Converted native prices to hourly means, including the switch to quarters on 1 October 2025. Negative prices pass through. German NW holidays use python-holidays. No rounding before dispatch.
- [Fraunhofer ISE Energy-Charts public power](https://api.energy-charts.info/public_power?country=de&start=2025-01-01&end=2025-12-31), API default CC BY 4.0. Selected 2025 German load, solar and renewable share of load. National public electricity statistics can be revised. [License and attribution](https://creativecommons.org/licenses/by/4.0/). No source endorses this analysis.
- [UBA Climate Change 16/2026, Table 2](https://www.umweltbundesamt.de/system/files/medien/11850/publikationen/2026-03/16_2026_CC.pdf), estimated German direct CO₂ factor excluding upstream emissions and trade balance, 344 g/kWh in 2025. Numeric citation only. This is a constant annual proxy. No measured emissions, hourly marginal abatement, market-based certification or lifecycle claim.
- DWD Climate Data Center station observations could support heating/cooling degree features after a plant location is supplied. Station selection and archived weather forecast vintages are unavailable. Actual future weather would leak. For hourly carbon, a generation-mix model would require fuel factors, imports and explicit boundaries. National renewables alone cannot estimate marginal emissions.

## Calculation notes

Daily load is sum of 15-minute MW divided by four. Use direct one- and seven-calendar-day horizons. Seven days means a single day a week ahead. Fit on expanding history every 28 targets after 112 valid training rows, with labels no later than the first forecast origin in each block. Ridge and Extra Trees use lags 7 and 14, latest available load, trailing seven days, weekday, weekend and month. Seasonal naive uses lag 7. Evaluation uses 191 common dates after calibration. No future observations appear as features. Data are retrospective revised values assumed available at day close.

MAE averages absolute errors. RMSE is root mean squared error. WAPE divides total absolute error by total actual demand. Empirical nominal 90% bands use the higher 90th percentile of absolute errors observed by the origin, minimum 42. Coverage is the fraction inside. Outside-band events are review flags, not confirmed equipment failures. Horizon winners are descriptive, selected on this backtest. Do not promise future performance.

Pyomo minimizes hourly imports × price plus €10 per MWh discharged. Only grid charging 06–12 and batch discharge 12–16 are allowed. Zero opening and closing usable state, 2 MWh capacity, 0.6 MW in either direction, 95% efficiency each way. SOC increments by 0.95 × charge − discharge / 0.95. No exports, simultaneous cycling, other loads or overnight trading. Fixed import ceilings 1.6 and 2 MW. No claim of globally optimal sizing. Prices are assumed known before scheduling.

Gross storage benefit = avoided billed kW × tariff + noon cost − peak-cap cost. Annual net = gross − absolute gross × (1 − realization) − O&M. NPV discounts end-year flows less upfront cash, IRR solves NPV = 0 and simple ROI divides lifetime net after capex by capex. Simple payback is capex / annual net when positive. No terminal cash or replacement. Realization is a stress assumption, not a probability. Budget and offer apply to 2,008 MWh only.

Solar is a separate proxy. Scale the national hourly solar mean by its annual quarter-hour maximum and the chosen 0–2 MW peak. Consume only during the four noon hours. No export or storage stacking. Estimated tonnes = grid MWh × g/kWh / 1,000. At 1 MW the concurrent proxy is 448.45 MWh and 154.27 t of estimated reduction. Ignore neither maintenance nor capital in a real solar proposal.
