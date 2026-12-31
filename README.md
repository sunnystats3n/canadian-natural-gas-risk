# Northline | Canadian natural gas market intelligence and trading risk

**Ogbonnaya Nzie Ezichi** · Python 3.10+ · Offline interactive HTML · Monthly research snapshot

What happens to a long Alberta gas exposure when Henry Hub moves faster? Compare the two benchmarks, inspect Canada's inventory cycle and attribute simulated gains and losses to each leg. All six charts run locally without an API key, server, CDN or Python installation once built.

## Open or rebuild

Download the repository, extract it and open **index.html** in a browser. Hover over points for details. Change the history, volatility lookback and signed positions. Expand the ledger or download the selected simulation as CSV.

From the repository root, rebuild with standard-library Python.

~~~sh
python dashboard.py
python -m unittest -v
node check_ui.cjs
~~~

Node 18+ is optional for the UI consistency check. Python writes index.html and ledger.csv. The latter includes volatility and the default simulation. The browser export contains the active quantities and individual leg attribution. Edit template.html for interface changes, then rebuild.

## A desk question

In November 2026, AECO rose US$0.06/MMBtu while Henry Hub rose US$0.20. Both prices rose, yet a long AECO and short Henry Hub position lost US$1,400 on equal 10,000 MMBtu legs. Try setting Henry Hub to zero. The same month now earns US$600, showing the difference between outright and relative exposure.

| Default simulation, December 2024 through November 2026 | Result |
|---|---:|
| Starting spread | −1.95 USD/MMBtu |
| Ending spread | −1.81 USD/MMBtu |
| AECO contribution | −700 USD |
| Henry Hub contribution | +2,100 USD |
| Cumulative change | +1,400 USD |
| Worst peak-to-trough drawdown | −9,700 USD |

The drawdown exceeds the ending gain several times over. This short sample cannot establish a profitable strategy. The October Canadian closing inventory was 30.694 Bcm. These national observations cannot establish what drove Alberta prices, and the report was published after the month ended.

## Inputs and provenance

Snapshot assembled 28 December 2026. The repository has no live feed.

* [Oil Sands Magazine, Oil and Gas Prices](https://www.oilsandsmagazine.com/energy-statistics/oil-and-gas-prices), monthly average natural gas prices. data/prices.csv contains 24 manually transcribed monthly pairs from December 2024 through November 2026. Both columns are already USD/MMBtu. AECO is near month. The publisher labels the other column Henry Hub. Matching contract tenors are unverified. Treat the spread as a benchmark comparison. Avoid substituting the Alberta government reference price or mixing CAD/GJ with USD/MMBtu.
* [Statistics Canada, Table 25-10-0086-01](https://doi.org/10.25318/2510008601-eng), Natural gas supply and disposition, monthly, Canada, cubic metres × 1,000, release 21 December 2026. data/storage.csv has June–October 2026 closing inventories. May closing is inferred from June opening under inventory continuity. Divide reported thousands of cubic metres by 1,000,000 to get Bcm. Storage is displayed independently without forward filling. This is national inventory, not Alberta-only working capacity. Adapted from Statistics Canada under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/reference/licence). No endorsement implied.
* Source rights remain with the providers. Verify price redistribution permissions before publishing the bundled observations publicly, including the embedded HTML and derived ledger. Replace with appropriately licensed inputs if needed.

## Methodology and controls

1. Python rejects duplicate or skipped months, non-finite values and nonpositive prices. Negative gas prices are possible. This log-return model deliberately stops if one occurs. Consider modelling absolute price changes for such a series.
2. Spread = AECO minus Henry Hub. A negative number means Alberta trades at a discount on these marks.
3. Annualized volatility = sample standard deviation of 3, 6 or 12 monthly log returns × √12 × 100. The window ends at the plotted month. The chart uses earlier observations even if the display is shortened. Initial estimates remain blank until a full window exists. Monthly smoothing hides intramonth moves.
4. Monthly simulated P&L = signed AECO MMBtu × change in AECO + signed Henry Hub MMBtu × change in Henry Hub. Each price change is in USD/MMBtu. The first shown month establishes the reference, with zero P&L. Cumulative P&L is the sum of subsequent changes. Drawdown is cumulative P&L less its running peak, including starting zero. Equal and opposite positions reconcile to the change in spread times AECO quantity.
5. This is a fixed exposure sensitivity exercise. Monthly averages are not executable prices. There is no roll yield, liquidity, collateral, transaction cost, FX hedge, pipeline toll, storage optionality or funding model. No position was traded. No storage observation is used to trade ahead of its release.

## Refresh and publish

Append matching monthly averages to data/prices.csv in YYYY-MM order. Check source units and revise overlapping observations if needed. Run the optional command below to retrieve longer storage history from Statistics Canada's public CSV archive. Verify the returned geography, units and coverage before committing. If access or schema validation fails, retain the supplied file and update manually from the table.

~~~sh
python refresh_storage.py
python dashboard.py
python -m unittest -v
node check_ui.cjs
~~~

Update the snapshot notes and example figures when extending the history. The optional browser test requires Python Playwright and Chromium. Run python -m pip install playwright, then python -m playwright install chromium and python browser_test.py. GitHub Actions runs the tests and uploads a screenshot on push.

Suggested repository name **canadian-natural-gas-risk**. Create an empty repository, then run the following inside the extracted folder after reviewing data permissions.

~~~sh
git init -b main
git add .
git commit -m "Build Canadian gas benchmark and portfolio dashboard"
git remote add origin https://github.com/sunnystats3n/canadian-natural-gas-risk.git
git push -u origin main
~~~

To serve the static dashboard, enable GitHub Pages from the main branch, root folder. The generated index.html embeds the data. No credentials are required by the application.
