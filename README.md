# LASTFENSTER 4.1 | Industrial energy decisions

**[Download the complete v4.1 source](Lastfenster-v4.zip)** · [Hosted test runs](https://github.com/nelscore/lastfenster/actions/workflows/validate.yml)

Browse [dashboard](dashboard), [SQL models](dbt/models), [Power BI](powerbi), [deployment](deploy) and [documentation](docs) directly on main. Clone the repository or extract the full release ZIP into an empty folder. Run `sh run.sh` after dependency installation.

[Linux validation](https://github.com/nelscore/lastfenster/actions/workflows/validate.yml) rebuilds the analytics, replays the PostgreSQL load, reconciles dbt and checks the container over HTTP. [Windows acceptance](https://github.com/nelscore/lastfenster/actions/workflows/desktop.yml) tests Power BI Desktop separately. [Desktop kit](LASTFENSTER-Desktop.zip) · [DAX assertions](DesktopChecks.dax) · [Test instructions](START-HERE.md). Static validation covers 43 report files. Check the Windows job for actual rendering and DAX results.

**Should a German manufacturer change its shift, automate scheduling or invest in storage?** Test a noon start first. At the illustrative tariff, the battery destroys value. A trial must demonstrate that the batch can move without compromising output or raising the site's billing peak.

[Open the dashboard](https://lastfenster-nelsan.refreshingdate256.chatgpt.site/)

![Executive dashboard](LASTFENSTER-Overview.jpg)

## Start the Linux AMD64 image

Download [Lastfenster-linux-amd64.tar.gz](Lastfenster-linux-amd64.tar.gz), then in the same folder run

```sh
docker load -i Lastfenster-linux-amd64.tar.gz
docker run --rm --read-only --cap-drop=ALL -p 127.0.0.1:8080:8080 lastfenster:4.1
```

Open http://127.0.0.1:8080/ or check /healthz. [Power BI native report](PowerBI.zip) includes the ten-page PBIP, [Desktop checks](DESKTOP.md) and [DAX queries](acceptance.dax).

See docs/CASE.md, docs/METHODS.md, docs/VALIDATION.md and docs/PORTFOLIO.md inside the archive.

## Evidence

| Question | Evidence | Boundary |
|---|---|---|
| Could a site support the proposed batch? | 50 German plant profiles, 2016–17 | Whole-site readings cannot isolate machines |
| How much might timing matter? | 2023–24 fixed-hour selection, 2025 spot replay | Simulated NRW batch with no labor impact |
| Which demand model transfers across horizons? | 35,040 German grid intervals, 191 common targets | National load, no site extrapolation |
| Should finance approve storage? | 502 daily Pyomo/HiGHS solves, 10-year cash flows | Assumed capex, rates and billing coincidence |

Independent portfolio project by Nelsan Meher, developed with AI assistance. All operating and financial outcomes are scenarios. No customer engagements, invoices or realized savings are represented.

## Run locally

Unpack the release, then open dashboard/index.html. No API key or web server is required. Classic dashboard retains the original bilingual workspace and dated market refresh. Downloads on the hosted version point to the release itself. In an extracted copy the report is in powerbi/ and the investment model is in dashboard/.

For a deterministic analytics rebuild use Python 3.12, tzdata and Node 22 on Linux. Keep Python assertions enabled.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
sh run.sh
python fetch.py && python verify.py
```

The last line fetches Microsoft schemas and needs network access. [Download Power BI](https://lastfenster-nelsan.refreshingdate256.chatgpt.site/PowerBI.zip) · [Docker image](https://lastfenster-nelsan.refreshingdate256.chatgpt.site/Lastfenster-linux-amd64.tar.gz)

For container setup and CI checks see docs/DEPLOYMENT.md in the extracted project. Static hosting needs only the dashboard directory with its release downloads. No credentials ship to browsers.

- **Fresh market day** — python refresh.py fetches the preceding Berlin date and atomically updates latest.csv. Rebuild with python pipeline.py to update the classic offline copy. The 2025 case stays frozen.
- **Grid revision** — python grid.py downloads 2025 again. Run in a separate checkout to review upstream revisions against the frozen tests.
- **Plants** — python plants.py requires Zenodo access or the two source CSVs. It verifies MD5s and creates plant_daily.csv. Then python site_forecast.py fits separate daily models per site. This optional path is unverified here. The default release uses audited v3 aggregates.
- **PostgreSQL 16** — export DATABASE_URL from a secret store, then python warehouse.py --latest. Without it, python warehouse.py --sql emits standalone SQL. Do not load unvalidated external files. For a validated daily delta only, use python refresh.py followed by python warehouse.py --latest-only.
- **dbt** — install dbt-duckdb and dbt-postgres in a separate environment. From dbt/ run `dbt build --profiles-dir .` for DuckDB or append `--target production` after loading PostgreSQL and setting PGHOST, PGUSER, PGDATABASE and PGPASSWORD.
- **BI** — The native Power BI report has ten pages including an annual investment comparison. The web dashboard has nine. Use DESKTOP.md in PowerBI.zip. Power Query imports embedded snapshots. Rebuild the report with python bi.py after changing inputs. The Excel model ships calculated and editable. Its optional builder investment.mjs requires the OpenAI artifact-tool JS runtime. The original shift workbook remains available separately.
- **Delivery** — GitHub Actions includes the existing daily snapshot and a v4 validation workflow with a PostgreSQL service and downloadable static artifact. Hosting is a separate deployment, with no automatic promotion from GitHub.

Earlier release notes in HISTORY.md describe the old versions only.
