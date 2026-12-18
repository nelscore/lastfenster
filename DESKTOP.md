# Power BI Desktop acceptance test
Open powerbi/Lastfenster.pbip in Windows Power BI Desktop with project and enhanced report format support. The embedded snapshots need no local CSV paths. Select Refresh and check all ten pages for visual errors. Windows acceptance rendered all ten default pages and evaluated 24 DAX assertions on 18 December 2026. The instructions below also include manual interactions and save/reopen checks outside that automated scope. For results see https://github.com/nelscore/lastfenster/tree/main/docs.

1. Shift economics — clear filters. Expected annual fixed gain €66,537.41 (unrounded €66,537.405), 31 moves, 2,008 MWh. Allow one cent for decimal rounding.
2. Daily audit — select 2025-11 and 18:00. On 2025-11-25 the flexible cost including the fee is €1,830.265 before rounding. Clear filters.
3. German plants — select 2016 · LG 15. Expected mean morning and noon daily maxima are 2,625.34 and 2,644.60 kW. Clear the filter. Lower noon sites totals 35.
4. Run this in DAX Query View and check the result is 50, 35, 31, 2008. Save, close and reopen the report.

    EVALUATE ROW("Sites", [Sites], "Lower", [Lower noon sites], "Changes", [Moves], "Energy", [MWh])

Static verification: python fetch.py downloads the Microsoft JSON schemas for the report. Run python verify.py to check the 42 PBIR documents, visual references, embedded snapshots and dimension keys. This does not execute M or DAX.

For pages 4–9, confirm peak-cap cost of €143,257.66, forecast of €128,446.70, estimated solar reduction of 154.27 t, 576 negative hours and 8,760 converted hours in 2025. Page 8 displays both horizons by default. For one day, Ridge WAPE should be 2.82 percentage points. The table includes the horizon even when the chart has no single selection.

Page 10 compares annual demand charges of €50, €100 and €150 per kW. Expected NPVs are approximately −€246,814, −€127,414 and −€8,013. Use acceptance.dax to test the measures. Payback years on this page is the uncapped simple ratio, including results longer than the asset life. The web simulator labels those results as beyond life. No annual scenario should respond to a monthly date filter.
