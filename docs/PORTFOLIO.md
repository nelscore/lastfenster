# Portfolio materials | Nelsan Meher

## LinkedIn project description

**LASTFENSTER | Industrial energy planning for Germany**

Would you approve a battery, buy scheduling software or change the shift first?

I compared measured profiles from 50 German industrial sites with the scale of a hypothetical 2 MW batch. Only four sites reached that four-hour average in the windows I checked. That made machine-level validation the first question for operations.

Using historical DE–LU wholesale prices, I replayed 251 NRW workdays. Moving the modeled start from 08:00 to noon reduced energy cost by 34.1%. Dynamic scheduling added only €2,774 after switching fees. A separate Pyomo simulation cut the batch peak by 400 kW, but its discounted economics were negative at the assumed tariff.

I also compared Ridge, Extra Trees and a seasonal baseline on German grid demand. The best model changed with the forecast horizon.

Explore the assumptions and change the investment inputs at https://lastfenster-nelsan.refreshingdate256.chatgpt.site/

Independent portfolio simulation using Braeuer's industrial profiles and Fraunhofer ISE Energy-Charts data, including SMARD prices. No realized industrial savings are claimed.

## ATS resume bullets

- Built a Python, SQL and PostgreSQL energy analytics pipeline for 50 German plant profiles, 35,040 grid intervals and three years of DE–LU prices, with dbt reconciliation and time-zone validation.
- Backtested Ridge, Extra Trees and seasonal naive models on 191 common daily targets, achieving 2.82% day-ahead WAPE on German grid demand and measuring prediction interval coverage.
- Optimized 502 battery dispatch scenarios with Pyomo and HiGHS, evaluated 400 kW of simulated peak reduction using NPV, IRR and tariff sensitivity, and developed an editable Excel model and Power BI project.

## 75-second walkthrough

| Time | Action and narration |
|---|---|
| 0–12 s | Open Overview. “A plant can change its shift or invest in storage. I evaluated both with historical prices and a simulated production batch.” |
| 12–24 s | Open Plant performance and drill into LG 15. “Four of fifty sites reached the proposed four-hour load. Meter data still cannot identify which equipment can move.” |
| 24–36 s | Open Forecasting. “For national demand, Ridge wins tomorrow. A seasonal baseline wins seven days ahead. Each estimate has a historical error band.” |
| 36–50 s | Open Optimization. “Noon delivers most of the modeled gain. At €120 per change, flexibility adds less than the assumed annual software cost.” |
| 50–66 s | Open Investment. Change capex from 250000 to 100000 and leave the field. “This flips the NPV sign. Actual billing coincidence and equipment quotes determine feasibility.” |
| 66–75 s | Open Data and methods. “My recommendation is a metered pilot before procurement. The downloads contain the ledger and acceptance tests.” |

## Interview questions

**Why are there no plant IDs in the 2025 cost ledger?** The plant cohorts end in 2017. Assigning 2025 prices to those observations would create a counterfactual. I kept the hypothetical batch separate.

**Why use 2023–24?** Choosing the standard start on training years avoids selecting the winner on 2025. Flexible dispatch sees day-ahead prices under an explicit schedule-lock assumption.

**How do you avoid leakage?** Every feature uses information available at the forecast origin. I stop training labels at that cutoff and delay residuals used in calibration. The weekly model cannot use yesterday's realized load for its target.

**Why keep the naive model?** At seven days the same weekday last week achieved 3.60% WAPE versus 4.34% for Ridge. Added complexity did not improve that horizon.

**Can you guarantee 90% coverage?** No. Ridge reached 90.58% at one day and 88.48% at seven. These are empirical results. A shift in the demand distribution can break calibration.

**How did you prevent artificial profit at negative prices?** The battery can charge only before noon and discharge only during the batch. Power, energy, losses and terminal state are constrained. The restriction sacrifices some potential arbitrage.

**What could invalidate the battery benefit?** Another machine might set the annual site peak. If so, reducing batch power alone may avoid no billed demand. The screen assumes full coincidence before applying the haircut.

**How is a refresh recoverable?** Timestamp validation precedes replacement. The daily CSV is replaced atomically. PostgreSQL upserts only changed rows in one transaction with UTC primary keys.

**What would you request from a factory?** Quarter-hour meter and submeter data, order and machine histories, shift constraints, tariff clauses, production output, weather location and maintenance events. I would validate energy per tonne and billing peak on a controlled pilot.

**What is still unverified?** Raw plant-level forecast reproduction, manual save/reopen behavior and every possible filter combination. Windows Desktop rendered ten pages and executed 24 passing DAX checks. The Actions tab records container and hosted test status. Local PostgreSQL and dbt checks passed. The published dashboard is a historical decision tool.
