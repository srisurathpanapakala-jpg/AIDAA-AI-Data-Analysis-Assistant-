import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render_chart(chart_signal: str, df: pd.DataFrame):
    """
    Parses 'CHART:<type>:<x_col>:<y_col>' and renders Plotly figure.
    """
    parts   = [p.strip() for p in chart_signal.replace("CHART:", "").split(":")]
    ctype   = parts[0].lower() if len(parts) > 0 else "bar"
    x_col   = parts[1] if len(parts) > 1 and parts[1] in df.columns else None
    y_col   = parts[2] if len(parts) > 2 and parts[2] in df.columns else None

    try:
        if ctype == "bar" and x_col and y_col:
            fig = px.bar(df.head(50), x=x_col, y=y_col,
                         color_discrete_sequence=["#378ADD"])
        elif ctype == "line" and x_col and y_col:
            d = df.sort_values(x_col) if x_col in df.columns else df
            fig = px.line(d, x=x_col, y=y_col, markers=True)
        elif ctype == "scatter" and x_col and y_col:
            fig = px.scatter(df, x=x_col, y=y_col, opacity=0.7)
        elif ctype == "hist" and x_col:
            fig = px.histogram(df, x=x_col, nbins=30)
        elif ctype == "pie" and x_col and y_col:
            agg = df.groupby(x_col)[y_col].sum().reset_index()
            fig = px.pie(agg, names=x_col, values=y_col)
        elif ctype == "box" and y_col:
            fig = px.box(df, y=y_col, x=x_col if x_col else None)
        else:
            # Smart auto fallback
            num_cols = df.select_dtypes("number").columns.tolist()
            cat_cols = df.select_dtypes("object").columns.tolist()
            if num_cols and cat_cols:
                fig = px.bar(
                    df.groupby(cat_cols[0])[num_cols[0]].sum()
                      .sort_values(ascending=False)
                      .head(20)
                      .reset_index(),
                    x=cat_cols[0], y=num_cols[0]
                )
            elif len(num_cols) >= 2:
                fig = px.scatter(df.head(500), x=num_cols[0], y=num_cols[1])
            else:
                fig = go.Figure()
                fig.add_annotation(text="Could not determine chart type from the result.",
                                   showarrow=False, font_size=14)
        fig.update_layout(
            margin=dict(t=40, b=20, l=20, r=20),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        return fig
    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(text=f"Chart error: {e}", showarrow=False)
        return fig


def recommend_chart(df_result: pd.DataFrame, schema: dict) -> str:
    """Suggest best chart type for a result DataFrame."""
    if df_result is None or df_result.empty:
        return "No result to visualize."
    num_cols = df_result.select_dtypes("number").columns
    cat_cols = df_result.select_dtypes("object").columns
    if len(num_cols) == 1 and len(cat_cols) == 1:
        if len(df_result) <= 20:
            return "bar"
        return "bar"
    if len(num_cols) >= 2:
        return "scatter"
    return "bar"