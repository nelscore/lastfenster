# Release review | 18 December 2026

## Inherited system audit

Compared the GitHub default branch at 5fb7ed7 with the v3 archive and the hosted static build. Git contained older release ZIPs and a newer daily price file. The standalone dashboard, plants.js and editable report folders were missing from the checkout. Restored them from v3. Preserved the classic dashboard, workday SQL, calendar, historical pricing and price backtest. Rebuilt derived outputs and checked the old schedule constraints. The original €66,537.405 result reconciled. No correction to that headline was warranted.

- The existing forecast measured price only. Added a separate load backtest. The original price booster had €28.28/MWh MAE against €27.72 for the previous operating day. The cost forecast uses the simpler predictor.
- The earlier fixed-gain calculation did not price storage, demand charges or discounting. Added a separate capacity-constrained optimization and discounted investment analysis. The legacy workbook remains a shift-fee tool.
- Removed the duplicate root workflow template and redundant intermediate writes in bi.py. The classic assets remain static copies required for hosting. pipeline.py resynchronizes them. fetch.py now creates its missing schema directory.
- The old negative-price counts differ when rounded. The 2025 release uses 576 strictly negative hourly means before rounding. Only 573 remain negative after rounding to cents.
- The market snapshot is dated. A successful 17 December 2026 refresh returned 96 values. It has no effect on the frozen case.

## Executed checks

| Test | Result |
|---|---|
| run.sh with Python 3.12 | Rebuilt historical prices, windows, price predictions, dispatch, load models, reporting snapshots and PBIP. All checks passed. |
| checks.py | 251 days, 31 changes, shift totals, spring and fall transitions, missing price rejection, dimensions and 4,016 price predictions passed. |
| test_release.py | Five suites passed including duplicate/gap/NaN rejection, grid total 465,817,672.75 MWh, horizon cutoffs, seasonal predictions, metrics, battery state and balances, source checksums, BI data, workbook cache and reporting extracts. |
| Storage | Both runs optimal across 251 days each. No simultaneous charge/discharge. Grid caps, hourly power, usable state and end-of-day reset passed. |
| PostgreSQL 16.2 | Executed generated SQL twice in single-user mode. 365 local dates, 35,040 intervals, 92–100 slots daily, 50 plants, €66,537.405 gain. Separate incremental replay also tested. |
| dbt with DuckDB | Monthly table and reconciliation test both passed, 12 months. The PostgreSQL target also passed locally over TCP. |
| verify.py | 42 PBIR JSON files checked against Microsoft schemas. Embedded tables, visual references and relationship keys validated. |
| test_ui.cjs | Nine views, all month filters on four views, 50 site profiles, finance edge cases and default controls passed in Node. |
| Chrome preview | Navigated dashboard, checked demand and method tables, changed January filter and capex. Saved overview and investment screenshots. |
| Excel | 331 formulas across three sheets. No cached error cells. NPV changed from −€127,413.55 to +€22,586.45 at €100,000 capex and returned when reset. Discounted cash and sensitivity controls reconciled to within one cent. |

## Boundaries

Zenodo denied fresh raw downloads with HTTP 403. Original reading-level hashes were not independently reproduced during v4. Plant benchmarks use preserved derived measurements. Site forecast scripts require original dated files. The national results cannot establish plant accuracy. No actual plant telemetry, production volumes or customer tariff were supplied.

The initial release was assessed without Power BI Desktop or Excel Desktop. See the later native test record below. Static verification does not execute M, DAX or native application rendering. Local Docker Engine was unavailable. In v4.1 a local TCP server enabled psycopg replay and dbt against PostgreSQL. Both passed. No Fabric or SAP deployment. No penetration, concurrency or production reliability certification. The connector rejected direct Git writes. Check the repository Actions tab for hosted run status.

## 4.1 acceptance evidence

- Power BI now includes an annual tariff page. The original 42 report files passed individual schema checks. This missed a required file. Each of ten pages contains three visuals. The accuracy chart now has a unique category for each method and horizon so the default combined view has values. Microsoft.AnalysisServices 19.120.4 deserialized and serialized the semantic model under .NET 8 with nine tables, three relationships and 37 measures. Reference NPVs for all three tariffs passed independently of the DAX engine.
- PostgreSQL 16.2 accepted two psycopg loads. dbt-postgres 1.11.0 produced 12 reporting months and passed reconciliation. This was an isolated local instance.
- Both workflows passed actionlint 1.7.7 and the Compose file passed Docker Compose 2.36.0 config validation. Use the Actions tab for live workflow evidence.
- Built a Linux AMD64 Docker archive directly with go-containerregistry. Crane validated the image. Its extracted entrypoint served the health check, homepage and all assets with byte equality. Docker Engine socket access was denied here. Container execution and Dockerfile build remain unverified.

## Windows acceptance follow-up

Power BI Desktop 2.161.851.0 ran on a disposable Windows runner. The first attempt revealed a report opening problem. Adding definition/version.json made the project open. The second attempt activated ten tabs but left empty visuals. The third reached the DAX engine and caught the reserved name Cases. The generator and both DAX files now quote it.

- [Windows run 4](https://github.com/nelscore/lastfenster/actions/runs/50272775875) refreshed the model, produced ten populated page screenshots and returned 24 PASS rows. Its final warning check failed because stale accessibility text remained after the visible refresh banner disappeared. The follow-up checks all nine row counts, visible warning controls and distinct screenshots.
- Run [the Windows acceptance job](https://github.com/nelscore/lastfenster/actions/workflows/desktop.yml) on the matching source commit. Inspect the DesktopResults.csv values and the ten report PNGs in its artifact. Never interpret tab activation as proof of data refresh.
- Local verification checks 43 files, 30 visual bindings and the missing-version regression. The refreshed pipeline compares model definitions exactly and tolerates only small floating point differences in embedded source snapshots.
- [The Linux job](https://github.com/nelscore/lastfenster/actions/workflows/validate.yml) also tests PostgreSQL, dbt and Docker. Passes on earlier snapshot builds do not cover later code changes.
## Final native acceptance

[Windows run 6](https://github.com/nelscore/lastfenster/actions/runs/50274561056) passed on 18 December 2026. All nine imported tables returned their expected row counts. All 24 DAX checks passed. The runner captured ten distinct default pages. Each screenshot has visible data, including the three investment cases. The screenshots show the runner's English locale and a reduced zoom level.

[Results CSV](DesktopResults.csv) · [Original screenshots, CSV and hashes](Windows.zip) · [Direct-source Linux build](https://github.com/nelscore/lastfenster/actions/runs/50273833607)

The checks cover the supplied snapshot and selected filter contexts. They do not validate every slicer interaction, print layout, sign-in, cloud refresh or save/reopen behavior. The NPV of −€127,413.55 for the €100/kW-year case is a scenario output.
