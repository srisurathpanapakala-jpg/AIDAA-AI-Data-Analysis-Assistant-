from config import TEMPERATURE_CODE

# ── System prompt: forces code-only output ───────────────────
CODE_SYSTEM = """You are an expert Python data analyst. 
You MUST output ONLY executable Python code. 
STRICT RULES — violation will break the system:
- Output ONLY raw Python code. No markdown. No backticks. No explanations.
- The LAST line of your code MUST assign to: result
- result must be a scalar, list, pd.Series, or pd.DataFrame
- Do NOT use print(). Do NOT import anything — pd and np are already available.
- Do NOT write try/except blocks.
- If a chart is needed, set result = "CHART:<type>:<x_col>:<y_col>" (types: bar, line, scatter, hist, pie, box)
- If the question cannot be answered with the available columns, set result = "CLARIFY:<reason>"
- ALWAYS store final output in variable named `result`
- NEVER return plain expressions
- NEVER omit the result variable

Example output (no explanation, no markdown):
result = df.groupby('product')['revenue'].sum().sort_values(ascending=False)
"""

INSIGHT_SYSTEM = """You are a senior {domain} analyst. 
Write 4-5 sharp, specific, actionable insights about the data analysis result shown.
Use bullet points. No generic statements. Reference actual numbers when visible.
Domain context: {domain_hint}"""

DOMAIN_HINTS = {
    "sales":      "Focus on revenue drivers, product performance, regional patterns, seasonality.",
    "healthcare": "Focus on patient demographics, treatment outcomes, diagnosis patterns, risk factors.",
    "finance":    "Focus on returns, volatility, portfolio allocation, risk-adjusted metrics.",
    "hr":         "Focus on workforce composition, salary equity, attrition risk, performance trends.",
    "student":    "Focus on academic performance, pass/fail rates, subject difficulty, improvement areas.",
    "ecommerce":  "Focus on conversion, basket size, return rates, customer segments.",
    "iot":        "Focus on sensor drift, anomalies, equipment health, threshold breaches.",
    "general":    "Focus on key patterns, outliers, correlations, and trends.",
}


def build_code_prompt(
    question: str,
    schema_context: str,
    history: list,
    intent: str,
    missing_col_hint: str = "",
) -> str:
    hist_block = ""
    if history:
        turns = history[-6:]
        hist_block = "\n\nRecent conversation (for context only):\n"
        for h in turns:
            hist_block += f"User: {h['question']}\nResult type: {h.get('result_type','unknown')}\n"

    missing_hint = ""
    if missing_col_hint:
        missing_hint = f"\nNote: {missing_col_hint}"

    intent_guidance = {
        "chart":    "Generate code to prepare data for a chart. Set result = 'CHART:<type>:<x>:<y>'.",
        "forecast": "Prepare a clean time series: result = df with date and value columns sorted by date.",
        "anomaly":  "Detect outliers using z-score or IQR. result = DataFrame of anomalous rows.",
        "compare":  "Group and rank the data. result = a sorted DataFrame or Series.",
        "aggregate":"Compute the requested metric. result = scalar or small DataFrame.",
        "insight":  "Compute a relevant summary DataFrame. result = DataFrame with key stats.",
    }.get(intent, "Compute what is asked. result = the answer.")

    return f"""{schema_context}
{hist_block}{missing_hint}

Task: {intent_guidance}

Question: {question}

Write ONLY the Python code. First line must be a comment: # intent: {intent}
"""


def build_insight_prompt(
    question: str, result_str: str, schema_context: str, domain: str
) -> str:
    hint = DOMAIN_HINTS.get(domain, DOMAIN_HINTS["general"])
    system = INSIGHT_SYSTEM.format(domain=domain, domain_hint=hint)
    prompt = f"""Dataset context:
{schema_context}

Question asked: {question}

Analysis result:
{result_str[:1500]}

Write 4-5 specific insights based on this result."""
    return system, prompt