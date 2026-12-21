import pandas as pd
import numpy as np
from difflib import SequenceMatcher

# ── Semantic alias dictionary for column mapping ─────────────
COLUMN_ALIASES = {
    "revenue":    ["sales", "income", "amount", "turnover", "receipts", "rev"],
    "cost":       ["expense", "expenditure", "spending", "cogs", "price", "cost_price"],
    "profit":     ["margin", "gain", "net", "earnings", "pnl"],
    "quantity":   ["qty", "units", "count", "volume", "num", "number"],
    "date":       ["order_date", "timestamp", "time", "created_at", "dt", "day", "period"],
    "product":    ["item", "sku", "goods", "service", "product_name", "category"],
    "customer":   ["client", "buyer", "user", "account", "member"],
    "region":     ["location", "area", "territory", "zone", "city", "country", "state"],
    "age":        ["years", "age_group"],
    "salary":     ["pay", "wage", "compensation", "income", "ctc"],
    "score":      ["grade", "marks", "rating", "result", "gpa"],
    "employee":   ["staff", "worker", "person", "emp", "associate"],
}

DOMAIN_SIGNATURES = {
    "sales":      ["revenue", "sales", "profit", "product", "region", "discount"],
    "healthcare": [ "patient","diagnosis","treatment","hospital","medical","doctor","disease"],
    "finance":    ["stock", "price", "volume", "ticker", "return", "portfolio"],
    "hr":         ["employee", "salary", "department", "hire_date", "performance"],
    "student":    ["score", "grade", "marks", "subject", "attendance", "gpa"],
    "ecommerce":  ["order", "cart", "sku", "shipping", "return", "rating"],
    "iot":        ["sensor", "device", "timestamp", "value", "temperature", "humidity"],
    "survey":     ["response", "question", "agree", "disagree", "rating", "feedback"],
}


def analyze_schema(df: pd.DataFrame) -> dict:
    schema = {}
    for col in df.columns:
        s = df[col]
        is_num  = pd.api.types.is_numeric_dtype(s)
        is_dt   = pd.api.types.is_datetime64_any_dtype(s)
        nuniq   = int(s.nunique())
        nulls   = int(s.isnull().sum())
        n       = len(df)

        if is_dt:
            role = "temporal"
        elif _looks_like_date(s):
            role = "temporal"
        elif is_num and nuniq == n:
            role = "identifier"
        elif is_num:
            role = "numeric"
        elif not is_num and nuniq <= min(50, n * 0.3):
            role = "categorical"
        else:
            role = "text"

        stats = {}
        if is_num:
            stats = {
                "mean":   round(float(s.mean()), 4),
                "median": round(float(s.median()), 4),
                "std":    round(float(s.std()), 4),
                "min":    round(float(s.min()), 4),
                "max":    round(float(s.max()), 4),
            }

        schema[col] = {
            "dtype":       str(s.dtype),
            "role":        role,
            "missing":     nulls,
            "missing_pct": round(nulls / n * 100, 2),
            "unique":      nuniq,
            "sample":      s.dropna().head(4).tolist(),
            "stats":       stats,
            "semantic":    _infer_semantic(col),
        }
    return schema


def _looks_like_date(s: pd.Series) -> bool:

    if s.dtype != object:
        return False

    sample = s.dropna().head(20).astype(str)

    hits = 0

    for v in sample:

        try:

            parsed = pd.to_datetime(
                v,
                dayfirst=True,
                errors="coerce",
            )

            if pd.notna(parsed):
                hits += 1

        except Exception:
            pass

    return hits >= len(sample) * 0.7


def _infer_semantic(col_name: str) -> str:
    col_lower = col_name.lower().replace(" ", "_").replace("-", "_")
    for concept, aliases in COLUMN_ALIASES.items():
        if col_lower == concept or col_lower in aliases:
            return concept
        for alias in aliases:
            ratio = SequenceMatcher(None, col_lower, alias).ratio()
            if ratio >= 0.8:
                return concept
    return col_lower


def detect_domain(schema: dict) -> str:

    col_semantics = {
        str(meta.get("semantic", "")).lower()
        for meta in schema.values()
    }

    col_names = {
        str(col).lower()
        for col in schema.keys()
    }

    all_signals = col_semantics | col_names

    scores = {}

    for domain, keywords in DOMAIN_SIGNATURES.items():

        score = 0

        for kw in keywords:

            if kw in all_signals:
                score += 1

        scores[domain] = score

    # PRIORITY RULES

    if scores.get("hr", 0) >= 2:
        return "hr"

    if scores.get("sales", 0) >= 2:
        return "sales"

    if scores.get("finance", 0) >= 2:
        return "finance"

    if scores.get("student", 0) >= 2:
        return "student"

    if scores.get("healthcare", 0) >= 2:
        return "healthcare"

    if scores.get("ecommerce", 0) >= 2:
        return "ecommerce"

    best = max(scores, key=scores.get)

    return best if scores[best] > 0 else "general"


def detect_kpis(schema: dict, domain: str) -> list[str]:
    numeric_cols = [col for col, m in schema.items() if m["role"] == "numeric"]
    kpi_hints = {
        "sales":      ["revenue", "profit", "sales", "quantity"],
        "hr":         ["salary", "score", "age"],
        "student":    ["score", "grade", "marks"],
        "healthcare": ["age"],
        "finance":    ["price", "return"],
        "ecommerce":  ["revenue", "quantity", "rating"],
    }
    hints = kpi_hints.get(domain, [])
    kpis = []
    for col in numeric_cols:
        sem = schema[col]["semantic"]
        if any(h in sem for h in hints):
            kpis.append(col)
    return kpis or numeric_cols[:3]


def find_column_by_concept(concept: str, schema: dict) -> str | None:
    """Return best matching column name for a semantic concept."""
    best_col, best_score = None, 0.0
    for col, meta in schema.items():
        if meta["semantic"] == concept:
            return col
        score = SequenceMatcher(None, concept.lower(), meta["semantic"].lower()).ratio()
        if score > best_score:
            best_score, best_col = score, col
    return best_col if best_score >= 0.6 else None


def schema_to_context(df: pd.DataFrame, schema: dict, max_chars: int = 3000) -> str:
    domain = detect_domain(schema)
    kpis   = detect_kpis(schema, domain)
    lines  = [
        f"Dataset: {len(df)} rows × {len(df.columns)} columns",
        f"Domain: {domain}",
        f"Key KPIs: {', '.join(kpis)}",
        "",
        "Columns (name | role | dtype | sample values | semantic):",
    ]
    for col, m in schema.items():
        sample_str = str(m["sample"])[:60]
        lines.append(
            f"  '{col}' | {m['role']} | {m['dtype']} | {sample_str} | semantic='{m['semantic']}'"
        )
        if m["role"] == "numeric" and m["stats"]:
            st = m["stats"]
            lines.append(
                f"    stats: mean={st['mean']}, min={st['min']}, max={st['max']}"
            )
    ctx = "\n".join(lines)
    if len(ctx) > max_chars:
        ctx = ctx[:max_chars] + "\n... [schema truncated]"
    return ctx
schema_to_prompt_context = schema_to_context