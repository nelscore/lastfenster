# LASTFENSTER Desktop verification

Extract the ZIP on Windows. Open powerbi/Lastfenster.pbip in a current Power BI Desktop release. Refresh the model, then clear all slicers.

The included report generated ten populated pages and 24 passing checks in Windows Desktop on 18 December 2026. See https://github.com/nelscore/lastfenster/tree/main/docs for evidence.

1. Open DAX Query View, create a query, paste the entire contents of DesktopChecks.dax and select Run. Review all 24 rows. A blank is a failure even when zero is expected. Copy the results with headers into a CSV or spreadsheet.
2. Alternatively, in Windows PowerShell run the optional Verify-Desktop.ps1 from this folder while the refreshed report is open. It queries only the local model through MSOLAP and saves DesktopResults.csv. If your machine lacks MSOLAP, blocks scripts or cannot discover the report port, use DAX Query View. No security settings need changing.
3. Open each of the ten pages. Check the controls and exact figures listed in DESKTOP.md. Export all pages from Power BI Desktop to PDF. A successful numeric test alone does not establish correct rendering.
4. Compare the results with the matching commit on https://github.com/nelscore/lastfenster/actions/workflows/desktop.yml. Only a completed run with a matching report and all 24 checks passing establishes numeric acceptance. Review the images separately.
