import pandas as pd
import numpy as np
from prophet import Prophet
import plotly.graph_objects as go

DATE_FORMATS = [
    "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y",
    "%Y/%m/%d", "%d %b %Y", "%b %d %Y", "%Y%m%d",
]

def parse_dates_robust(series: pd.Series) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(series):
        return series
    # Try pandas auto
    try:
        return pd.to_datetime(series, infer_datetime_format=True, errors="raise")
    except Exception:
        pass
    # Try explicit formats
    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(series, format=fmt, errors="raise")
        except Exception:
            continue
    # Last resort: coerce (invalid → NaT)
    return pd.to_datetime(series, errors="coerce")

def run_prophet(
    df: pd.DataFrame,
    date_col: str,
    value_col: str,
    periods: int = 30,
    freq: str = "D",
) -> tuple:
    ts = df[[date_col, value_col]].copy()
    ts[date_col] = parse_dates_robust(ts[date_col])
    ts = ts.dropna(subset=[date_col, value_col])
    ts = ts.rename(columns={date_col: "ds", value_col: "y"})
    ts["y"] = pd.to_numeric(ts["y"], errors="coerce")
    ts = ts.dropna()

    # Aggregate to requested frequency
    if freq == "M":
        freq = "ME"
    ts = ts.groupby("ds")["y"].sum().reset_index()
    ts = ts.set_index("ds").resample(freq)["y"].sum().reset_index()

    if len(ts) < 10:
        raise ValueError(f"Only {len(ts)} data points after aggregation. Need at least 10.")

    model = Prophet(
        yearly_seasonality="auto",
        weekly_seasonality="auto",
        daily_seasonality=False,
        changepoint_prior_scale=0.05,
    )
    model.fit(ts)
    future   = model.make_future_dataframe(periods=periods, freq=freq)
    forecast = model.predict(future)

    fig = go.Figure()
    fig.add_scatter(x=ts["ds"], y=ts["y"], name="Actual",
                    mode="lines+markers", line=dict(color="#378ADD"))
    fig.add_scatter(x=forecast["ds"], y=forecast["yhat"], name="Forecast",
                    mode="lines", line=dict(color="#1D9E75", dash="dash"))
    fig.add_scatter(x=forecast["ds"], y=forecast["yhat_upper"],
                    fill=None, mode="lines", line_color="rgba(0,0,0,0)", showlegend=False)
    fig.add_scatter(x=forecast["ds"], y=forecast["yhat_lower"],
                    fill="tonexty", mode="lines", line_color="rgba(0,0,0,0)",
                    name="Confidence interval", fillcolor="rgba(29,158,117,0.12)")
    fig.update_layout(
        title=f"{value_col} forecast — next {periods} {freq}",
        xaxis_title="Date",
        yaxis_title=value_col,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig, forecast