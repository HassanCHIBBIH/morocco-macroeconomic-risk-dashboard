# Morocco Macroeconomic Risk Dashboard

An independent applied economics research project that monitors Morocco's macroeconomic vulnerabilities, evaluates simple GDP forecasting models, and explores hypothetical economic shocks through an interactive Streamlit dashboard.

## Research objectives

- Construct a quarterly database from official economic statistics.
- Measure historical macroeconomic pressure using a transparent composite index.
- Compare simple GDP forecasting approaches on a chronological test period.
- Evaluate the sensitivity of the risk index to alternative weights and scenario assumptions.

## Results from the initial data snapshot

| Metric | Result |
| --- | ---: |
| Latest complete risk observation (2025 Q4) | 43.6/100 (moderate) |
| Real GDP growth, year-on-year (2026 Q2) | 3.99% |
| Inflation, year-on-year (2025 Q4) | -0.17% |
| Unemployment (2025 Q4) | 12.9% |
| Forecast test RMSE: naive benchmark | 0.996 pp |
| Forecast test RMSE: AR(1) | 1.219 pp |
| Forecast test RMSE: multiple regression | 1.285 pp |

The naive benchmark achieved the lowest RMSE in the final eight-quarter exploratory comparison. This is reported transparently rather than claiming that a more complicated regression is automatically superior.

## Data and provenance

| Series | Provider | Source |
| --- | --- | --- |
| Real quarterly GDP (2014 base) | Haut-Commissariat au Plan | [HCP open data I4276](https://www.data.gov.ma/data/dataset/data_i4276) |
| Nominal GDP, exports, and imports of goods and services | Haut-Commissariat au Plan | [HCP open data I4275](https://www.data.gov.ma/data/dataset/data_i4275) |
| Monthly consumer price index (2017 base) | Haut-Commissariat au Plan | [HCP open data I4166](https://www.data.gov.ma/data/dataset/data_i4166) |
| Quarterly national unemployment | Haut-Commissariat au Plan | [HCP open data I4252](https://www.data.gov.ma/data/dataset/data_i4252) |
| Monthly Brent crude oil prices, USD | World Bank, Commodity Price Data (Pink Sheet) | [World Bank Commodity Markets](https://www.worldbank.org/en/research/commodity-markets) |

GDP observations extend from 2014 Q1 through 2026 Q2. The CPI series starts in 2017. The common sample for the composite risk index is 2018 Q1–2025 Q4 (32 quarters). Monthly CPI and Brent prices are averaged only over complete three-month quarters; annual growth rates compare a quarter with the corresponding quarter one year earlier. The trade balance is exports less imports of goods and services, divided by nominal GDP.

These data have been cleaned, transposed, aggregated, joined, and transformed for this independent project. The HCP data portal identifies its relevant datasets under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/). World Bank datasets are subject to their specific data-use conditions; see [World Bank data access and licensing](https://datacatalog.worldbank.org/public-licenses). Consult dataset-specific terms before redistributing any source or combined database. Source datasets retain their own rights and are not relicensed by this repository.

## Methodology

The risk index combines growth, inflation, unemployment, the trade balance as a percentage of GDP, and Brent oil price growth. Growth and the trade balance are reversed so greater values consistently represent greater pressure. Z-scores use a fixed 2018Q1–2025Q4 reference period and are transformed through the standard normal cumulative distribution function to a 0–100 scale. The baseline index assigns 20% to each component; alternative domestic- and external-risk weights are explored in the analysis notebook.

The GDP forecasting exercise compares a persistence benchmark, an AR(1) specification, and a multiple OLS regression with lagged GDP growth, inflation, and oil price growth. Each test-quarter forecast is generated from earlier available rows; the last eight quarters are held out for exploratory evaluation. Because revised historical data are used and the holdout is reused for model comparison, this is not a genuine real-time or independent prospective validation. HAC standard errors are used for the reported regression inference.

The scenario tool adds hypothetical changes to the latest complete observation and recalculates its risk index using the fixed reference distribution. Scenario changes are assumptions, not structural or causal estimates.

## Run locally

1. Install Python and the package requirements:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Download the official data from the source links above and execute the analysis notebook to generate `macro_data.csv` and `forecast_evaluation.csv`. Place both beside `app.py`. The first CSV must have a `Quarter` index and the five indicator columns; the forecast CSV must include `Actual`, `Forecast`, `AR1_Forecast`, and `Naive_Forecast`.

3. Start the dashboard:

   ```bash
   python -m streamlit run app.py
   ```

## Limitations and future work

- The composite score is an illustrative measure of economic pressure, not a calibrated crisis probability or an official HCP index.
- Equal weights and risk-category thresholds are modelling assumptions. The indicators may overlap.
- High inflation is treated as upward pressure; the score does not separately measure deflation risk.
- Brent in USD is an imperfect proxy for domestic energy costs and does not account for exchange rates.
- The historical reference and small sample constrain generalization; missing unemployment data limit the latest complete risk observation.
- Future improvements could use real-time data vintages, additional climate and external-demand indicators, and genuinely unseen forecasts.

This is a personal portfolio project; it is not an official publication or forecast of HCP or the World Bank.
