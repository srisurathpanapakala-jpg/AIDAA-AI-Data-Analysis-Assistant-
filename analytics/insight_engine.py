import pandas as pd
import numpy as np
from nlq.ollama_client import query_ollama
from nlq.prompt_builder import build_insight_prompt
from core.schema_analyzer import schema_to_prompt_context

def generate_auto_insights(df: pd.DataFrame, schema: dict) -> str:
    context = schema_to_prompt_context(df, schema)
    numeric_cols = [c for c, m in schema.items() if m["role"] == "numeric"]
    summaries = []
    for col in numeric_cols[:4]:

        try:

            s = pd.to_numeric(
                df[col],
                errors="coerce",
            ).dropna()

            if len(s) == 0:
                continue

            summaries.append(
                f"{col}: "
                f"mean={float(s.mean()):.2f}, "
                f"median={float(s.median()):.2f}, "
                f"std={float(s.std()):.2f}, "
                f"min={float(s.min()):.2f}, "
                f"max={float(s.max()):.2f}"
            )

        except Exception:
            pass
    prompt = f"""You are a senior analyst. Dataset summary:
{context}

Key statistics:
{chr(10).join(summaries)}

Generate 5 business insights, anomalies, or patterns. Be specific and actionable."""
    return query_ollama(prompt, temperature=0.3)

def detect_anomalies(df: pd.DataFrame, col: str) -> pd.DataFrame:
    s = df[col].dropna()
    z = (s - s.mean()) / s.std()
    return df[z.abs() > 3][[col]]