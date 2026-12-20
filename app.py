"""Morocco macroeconomic risk dashboard, using the user's Colab CSV exports."""
from pathlib import Path

import pandas as pd
import plotly.express as px
from scipy.stats import norm
import streamlit as st


st.set_page_config(page_title="Morocco | Macroeconomic Risk", layout="wide")
BASE = Path(__file__).resolve().parent
INDICATORS = ["GDP_Growth", "Inflation", "Unemployment", "Trade_Balance", "Oil_Growth"]
LABELS = {
    "GDP_Growth": "GDP growth",
    "Inflation": "Inflation",
    "Unemployment": "Unemployment",
    "Trade_Balance": "Trade balance / GDP",
    "Oil_Growth": "Brent price growth",
}
DIRECTIONS = pd.Series([-1, 1, 1, -1, 1], index=INDICATORS)
WEIGHTS = pd.Series(0.2, index=INDICATORS)
PALETTE = ["#174E63", "#437C83", "#8DB3AD", "#D5AB6B", "#AD6558"]


def read_quarters(path):
    table = pd.read_csv(path, index_col="Quarter")
    table.index = pd.PeriodIndex(table.index, freq="Q")
    return table.sort_index()


def classify(value):
    if value <= 35:
        return "Low"
    if value <= 65:
        return "Moderate"
    return "High"


st.title("Morocco | Macroeconomic Risk Dashboard")
st.caption("Independent research project · quarterly macroeconomic data · HCP and World Bank")

try:
    macro = read_quarters(BASE / "macro_data.csv")
    data = macro[INDICATORS].dropna()
except (OSError, ValueError, KeyError) as exc:
    st.error(f"Place macro_data.csv next to app.py. Details: {exc}")
    st.stop()

if data.empty:
    st.error("No quarter has all five required indicators.")
    st.stop()

oriented = data.mul(DIRECTIONS, axis=1)
reference = oriented.loc["2018Q1":"2025Q4"]
means, stds = reference.mean(), reference.std()
if len(reference) < 2 or stds.isna().any() or (stds == 0).any():
    st.error("The fixed 2018–2025 reference sample is incomplete or has zero variance.")
    st.stop()


def score(values):
    z = (values.mul(DIRECTIONS, axis=1) - means) / stds
    return pd.DataFrame(norm.cdf(z) * 100, index=values.index, columns=values.columns)


scores = score(data)
risk = scores.dot(WEIGHTS)
latest_quarter = data.index[-1]
latest = data.iloc[-1]
latest_risk = risk.iloc[-1]
gdp = macro["GDP_Growth"].dropna()

a, b, c, d = st.columns(4)
a.metric(f"Risk score · {latest_quarter} · {classify(latest_risk)}", f"{latest_risk:.1f}/100")
b.metric(f"GDP growth · {gdp.index[-1]}", f"{gdp.iloc[-1]:.2f}%")
c.metric(f"Inflation · {latest_quarter}", f"{latest['Inflation']:.2f}%")
d.metric(f"Unemployment · {latest_quarter}", f"{latest['Unemployment']:.1f}%")

overview, forecasting, stress = st.tabs(["Risk monitoring", "GDP forecasting", "Stress testing"])

with overview:
    history = pd.DataFrame({"Quarter": risk.index.to_timestamp(), "Risk score": risk.to_numpy()})
    fig = px.line(history, x="Quarter", y="Risk score", markers=True, title="Historical macroeconomic risk")
    fig.update_traces(line=dict(color=PALETTE[0], width=3))
    for lo, hi, color in [(0, 35, "#7BAA8A"), (35, 65, "#D5AB6B"), (65, 100, "#AD6558")]:
        fig.add_hrect(y0=lo, y1=hi, fillcolor=color, opacity=0.14, line_width=0)
    fig.update_yaxes(range=[0, 100], title="Score (0–100)")
    fig.update_layout(margin=dict(l=10, r=10, t=45, b=10))
    st.plotly_chart(fig)

    selected = st.selectbox("Quarter to examine", [str(x) for x in data.index[::-1]])
    quarter = pd.Period(selected, freq="Q")
    left, right = st.columns(2)
    with left:
        contribution = scores.loc[quarter].mul(WEIGHTS).rename(index=LABELS)
        bar = px.bar(x=contribution.values, y=contribution.index, orientation="h", title="Risk contributions (points)", color=contribution.index, color_discrete_sequence=PALETTE)
        bar.update_layout(showlegend=False, xaxis_title="Risk index points", yaxis_title=None)
        st.plotly_chart(bar)
    with right:
        summary = pd.DataFrame({"Indicator value (%)": data.loc[quarter], "Risk score": scores.loc[quarter], "Contribution (points)": scores.loc[quarter] * WEIGHTS}).rename(index=LABELS)
        st.dataframe(summary.round(2))
        st.caption(f"Total risk score: {risk.loc[quarter]:.1f}/100.")

with forecasting:
    st.subheader("Forecast evaluation")
    try:
        evaluation = read_quarters(BASE / "forecast_evaluation.csv")
        required = ["Actual", "Forecast", "Naive_Forecast", "AR1_Forecast"]
        evaluation = evaluation[required].dropna()
        if evaluation.empty:
            raise ValueError("No complete forecast observations.")
        predictions = {"Forecast": "Multiple regression", "AR1_Forecast": "AR(1)", "Naive_Forecast": "Naive"}
        rmse = pd.Series({label: ((evaluation["Actual"] - evaluation[col]) ** 2).mean() ** 0.5 for col, label in predictions.items()})
        cols = st.columns(3)
        for col, (name, value) in zip(cols, rmse.items()):
            col.metric(name + " RMSE", f"{value:.3f}")
        chart = evaluation.rename(columns={**predictions, "Actual": "Actual GDP growth"}).copy()
        chart.index = chart.index.to_timestamp()
        st.plotly_chart(px.line(chart, markers=True, labels={"index": "Quarter", "value": "GDP growth (%)", "variable": "Series"}, title="Actual vs. pseudo-out-of-sample forecasts"))
        st.write(f"Lowest test-period RMSE: **{rmse.idxmin()}**.")
    except (OSError, ValueError, KeyError) as exc:
        st.info(f"Add forecast_evaluation.csv with Actual, Forecast, Naive_Forecast and AR1_Forecast columns. Details: {exc}")
    st.metric(f"Naive forecast · {gdp.index[-1] + 1}", f"{gdp.iloc[-1]:.2f}%")
    st.caption("The naive forecast repeats the last observed year-on-year growth figure; evaluation uses revised historical data and is not a prospective validation.")

with stress:
    st.subheader(f"Scenario assumptions relative to {latest_quarter}")
    preset = st.radio("Scenario", ["Optimistic", "Baseline", "Pessimistic", "Custom"], index=2, horizontal=True)
    shocks = {
        "Optimistic": [1, -1, -0.5, 1, -15],
        "Baseline": [0, 0, 0, 0, 0],
        "Pessimistic": [-2, 2, 1, -2, 25],
    }
    if preset == "Custom":
        controls = [st.slider(LABELS[name] + " change (pp)", float(-50 if name == "Oil_Growth" else -5), float(50 if name == "Oil_Growth" else 5), 0.0, 0.5) for name in INDICATORS]
    else:
        controls = shocks[preset]
    shock = pd.Series(controls, index=INDICATORS)
    stressed = latest + shock
    new_scores = score(pd.DataFrame([stressed], columns=INDICATORS)).iloc[0]
    new_risk = float(new_scores.dot(WEIGHTS))
    a, b = st.columns(2)
    a.metric("Baseline risk", f"{latest_risk:.1f}/100")
    b.metric("Scenario risk", f"{new_risk:.1f}/100", f"{new_risk-latest_risk:+.1f} points", delta_color="inverse")
    st.dataframe(pd.DataFrame({"Baseline (%)": latest, "Shock (pp)": shock, "Scenario (%)": stressed, "Scenario risk score": new_scores}).rename(index=LABELS).round(2))
    comparison = pd.DataFrame({"Scenario": ["Observed baseline", f"{preset} scenario"], "Risk score": [latest_risk, new_risk]})
    chart = px.bar(comparison, x="Scenario", y="Risk score", color="Scenario", color_discrete_sequence=[PALETTE[0], PALETTE[4]], text_auto=".1f")
    chart.update_yaxes(range=[0, 100])
    chart.update_layout(showlegend=False)
    st.plotly_chart(chart)
    st.caption("Hypothetical sensitivity exercise; not a causal model or a prediction of the joint evolution of these variables.")

with st.expander("Methodology and data limitations"):
    st.markdown("Five indicators, equally weighted, are oriented so that higher values indicate higher pressure. Z-scores use the fixed 2018Q1–2025Q4 reference sample, transformed through the standard normal CDF to a 0–100 scale. The 35 and 65 boundaries are illustrative. These scores are not crisis probabilities or official HCP assessments. Quarterly CPI and oil prices use complete three-month averages. The dashboard uses the latest quarter with all five indicators; individual GDP observations may be more recent. Brent in USD is a proxy for energy-cost exposure. Sources: HCP quarterly national accounts, CPI and unemployment; World Bank Pink Sheet.")
