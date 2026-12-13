# Lastfenster 3.0 | Measured German industrial demand
[Open dashboard](https://lastfenster-nelsan.refreshingdate256.chatgpt.site/) · [Current source and offline report](https://lastfenster-nelsan.refreshingdate256.chatgpt.site/Lastfenster-v3.zip) · [Power BI project](https://lastfenster-nelsan.refreshingdate256.chatgpt.site/PowerBI.zip)

**How representative is a 2 MW batch?** Only four of 50 sites reached a four-hour mean of at least 2 MW during the tested weekday windows (hourly starts 06–18). 35 sites had lower average daily peaks at 12–16 than at 08–12. Whole-site demand cannot identify controllable machines or prove customer savings. The 2025 prices and fictional plant are a separate case.

**Praxischeck.** Die 50 Betriebe sind keine repräsentative Stichprobe. Nur vier erreichten im untersuchten Zeitfenster einen Vierstundenmittelwert von mindestens 2 MW. Eine verschiebbare Last ist damit nicht nachgewiesen.

Source: Fritz Braeuer (2020), [Load profile data of 50 industrial plants in Germany for one year](https://doi.org/10.5281/zenodo.3899018), version 1.0, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Two disjoint groups of 20 (2016) and 30 (2017). MD5 verified. Converted interval ends to starts. Removed clock-change dates and 30–31 December 2017 (100 blank intervals). Retained 1,738,560 quarter-hour values. Weekdays include holidays. Daily peak = maximum quarter-hour average in each four-hour window. Comparisons use unrounded data.

Run python plants.py to fetch the two CSVs, verify and aggregate. Then run python bi.py, python checks.py, python fetch.py and python verify.py. See DESKTOP.md for Windows acceptance checks. The third report page uses a separate Plants table. The PBIR schema checks passed. Desktop rendering and DAX engine results remain unverified. Earlier v2 archives retain the two-page report.

## Lastfenster 2.0 | Industrial energy planning
[Interactive dashboard · Deutsch / English](https://lastfenster-nelsan.refreshingdate256.chatgpt.site/)
 
**Decision.** Pilot the noon shift before buying dispatch software. In the simulated 2025 case the move from 08:00 saves €66,537 (34.1%). Flexibility beyond noon adds €2,774 after 31 moves at €120 each. This does not cover the illustrative €5,000 IT budget. The additional €6,000 initial investment is a scenario input. Five-year ROI = (5 × annual net benefit − upfront cost) / upfront cost. No discounting.

**Empfehlung.** Zunächst den Start um 12 Uhr testen. Bei 251 Arbeitstagen in Nordrhein-Westfalen spart die feste Verschiebung im Modell 34,1 % der Großhandelskosten. Die zusätzliche Flexibilität deckt die angenommenen IT-Kosten nicht. Vor einem Pilotversuch Lastgang, Vertrag und Schichtplan prüfen.

## Data flow
1. Energy-Charts snapshots → build.py → validated Berlin workdays → DuckDB windows.sql → schedule.csv → independent Python checks.
2. Run python forecast.py for the 2025 hourly backtest. Training uses 7,936 rows and strictly lagged workday features. The previous workday MAE is 27.72 €/MWh versus 28.28 for gradient boosting. These predictions never drive the cost analysis.
3. Run python bi.py and python checks.py. Open powerbi/Lastfenster.pbip in Power BI Desktop with project and enhanced report format support. Load the embedded snapshots with Refresh. Calendar and Shift filter Dispatch, with seven DAX measures. Inspect the monthly chart or use the Daily audit page for individual dates and chosen start hours. JSON and data checked, Desktop rendering unverified.
4. python refresh.py fetches yesterday in Berlin, or pass YYYY-MM-DD. A validated CSV replaces latest.csv only after successful download. Daily cron example: 15 7 * * * cd /path/to/Lastfenster && /path/to/venv/bin/python refresh.py. Browser Market tab requests yesterday on opening. Neither path changes historical results.
5. Carbon estimate uses [Umweltbundesamt](https://www.umweltbundesamt.de/themen/klima-energie/energieversorgung/strom-waermeversorgung-in-zahlen) 344 g CO₂/kWh for 2025. Annual factors cannot infer hourly avoided emissions.
 
# Lastfenster • Nelsan Meher
Independent, AI-assisted portfolio simulation. No client data or realized savings.
https://lastfenster-nelsan.refreshingdate256.chatgpt.site/

## Reproduce
Python 3.12, system tzdata. In this directory install with pip install -r requirements.txt then run python build.py and python excel.py. Use normal Python with assertions enabled. Compare audit.csv against the original before replacing inputs. windows.sql runs inside build.py against slots.csv. The latter stores local hour and q (EUR/MWh times 400). data.js contains these same 16 hourly values in order per date for browser use. schedule.csv is the default decision ledger. min_eur is an unconstrained-by-fee daily minimum. flex_eur includes the switching fee but not overhead. Workbook controls affect the fee and overhead only. Brief and QA checks refer to the frozen scenario.

## Provenance
Bundesnetzagentur | SMARD.de via Fraunhofer ISE Energy-Charts. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
For Y = 2023, 2024, 2025 the included pricesY.json snapshots are from
https://api.energy-charts.info/price?bzn=DE-LU&start=Y-01-01&end=Y-12-31
Derived hourly means, workday slices, transformed units, modelled costs and charts. No endorsement. Calendar from python-holidays Germany NW. Check raw timestamps in UTC including the switch to quarters from 2025-10-01 local time. Convert to local dates with Europe/Berlin. Hourly averages assume flat within-hour load. No intermediate price rounding. Use 2023–24 to select one fixed start, then simulate 2025 using next-day prices assumed available before schedule lock. The analysis is retrospective, not a live dispatch service or a preregistered forecast.

## Limits
Hypothetical NRW plant. One uninterrupted batch each eligible weekday. Full exposure to DE-LU spot, with negative prices passed through. No ramp, output change, staff cost, network tariff, tax, demand peak, closure, setup cost or hedging. No penalty for changing the standard shift once. Annual automation overhead is illustrative. Verify feasibility on interval meter data and obtain commercial sign-off before any trial. No future performance claim.

The Market tab checks a dated snapshot, then GitHub and Energy-Charts if stale. Always read the displayed date. The daily.yml template belongs at .github/workflows/daily.yml and targets 07:23 UTC. A failed validation preserves the previous file. PowerBI.zip contains the generated report project. For the complete offline dashboard extract Lastfenster-v2.zip and open dashboard/index.html.
