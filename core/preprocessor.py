import pandas as pd
from sklearn.preprocessing import LabelEncoder

def preprocess(df: pd.DataFrame, schema: dict) -> pd.DataFrame:
    df = df.copy()
    for col, meta in schema.items():
        # Auto-parse temporal columns
        if meta["role"] == "temporal":
            try:
                df[col] = pd.to_datetime(df[col], infer_datetime_format=True, errors="coerce")
            except Exception:
                pass
        # Numeric imputation with median
        if meta["role"] == "numeric":
            df[col] = df[col].fillna(df[col].median())
        # Categorical imputation with mode
        if meta["role"] == "categorical":
            mode = df[col].mode()
            if not mode.empty:
                df[col] = df[col].fillna(mode[0])
    return df
import pandas as pd


def preprocess(df, schema):

    df = df.copy()

    # =====================================================
    # CONVERT TEMPORAL COLUMNS
    # =====================================================
    for col, meta in schema.items():

        if meta["role"] == "temporal":

            try:

                df[col] = pd.to_datetime(
                    df[col],
                    dayfirst=True,
                    errors="coerce",
                )

            except Exception:
                pass

    return df