import pandas as pd
from pathlib import Path

SUPPORTED = {".csv", ".xlsx", ".xls"}

def load_dataset(uploaded_file) -> pd.DataFrame:
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {suffix}")
    if suffix == ".csv":
        # Try multiple encodings gracefully
        for enc in ["utf-8", "latin1", "cp1252"]:
            try:
                return pd.read_csv(uploaded_file, encoding=enc)
            except UnicodeDecodeError:
                uploaded_file.seek(0)
    return pd.read_excel(uploaded_file)