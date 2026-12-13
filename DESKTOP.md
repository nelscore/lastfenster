# Power BI Desktop acceptance test
Open powerbi/Lastfenster.pbip in Windows Power BI Desktop with project and enhanced report format support. The embedded snapshots need no local CSV paths. Select Refresh and check all three pages for visual errors. These steps have not yet been performed in Desktop.

1. Shift economics — clear filters. Expected annual fixed gain €66,537.41 (unrounded €66,537.405), 31 moves, 2,008 MWh. Allow one cent for decimal rounding.
2. Daily audit — select 2025-11 and 18:00. On 2025-11-25 the flexible cost including the fee is €1,830.265 before rounding. Clear filters.
3. German plants — select 2016 · LG 15. Expected mean morning and noon daily maxima are 2,625.34 and 2,644.60 kW. Clear the filter. Lower noon sites totals 35.
4. Run this in DAX Query View and check the result is 50, 35, 31, 2008. Save, close and reopen the report.

    EVALUATE ROW("Sites", [Sites], "Lower", [Lower noon sites], "Changes", [Moves], "Energy", [MWh])

Static verification: python fetch.py downloads the Microsoft JSON schemas for the report. Run python verify.py to check the 14 PBIR documents, visual references, embedded snapshots and dimension keys. This does not execute M or DAX.
