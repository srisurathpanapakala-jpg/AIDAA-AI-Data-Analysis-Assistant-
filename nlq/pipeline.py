import pandas as pd

from config import (
    MAX_RETRIES,
    TEMPERATURE_CODE,
    TEMPERATURE_CHAT,
)

from nlq.ollama_client import query_ollama

from nlq.intent_classifier import (
    classify_intent,
    is_conversational,
)

from nlq.prompt_builder import (
    build_code_prompt,
    build_insight_prompt,
    CODE_SYSTEM,
)

from core.code_extractor import (
    extract_code,
    validate_code,
)

from core.code_executor import safe_exec

from core.schema_analyzer import (
    analyze_schema,
    detect_domain,
    schema_to_context,
    find_column_by_concept,
)


class QueryPipeline:

    def __init__(self, df: pd.DataFrame):

        self.df = df

        self.schema = analyze_schema(df)

        self.domain = detect_domain(self.schema)

        self.context = schema_to_context(
            df,
            self.schema,
        )

        self.history = []

        self.col_memory = {}

    # ─────────────────────────────────────────────────────────
    # MAIN PIPELINE
    # ─────────────────────────────────────────────────────────
    def run(
        self,
        question: str,
        col_overrides: dict | None = None,
    ) -> dict:

        try:

            # ── Detect intent ────────────────────────────────
            intent = classify_intent(question)

            # ── Conversational Queries ──────────────────────
            if is_conversational(intent):

                reply = query_ollama(
                    prompt=f"""
User said:
{question}

Reply naturally in 2 concise sentences.
""",
                    system="""
You are a professional AI data analytics assistant.
Be concise and helpful.
""",
                    temperature=TEMPERATURE_CHAT,
                )

                return self._pack(
                    intent=intent,
                    code="",
                    result=reply,
                    rtype="converse",
                    insight=reply,
                    error_msg="",
                    missing_cols=[],
                    retries=0,
                )

            # ── Apply user column overrides ─────────────────
            if col_overrides:
                self.col_memory.update(col_overrides)

            # ── Detect missing semantic columns ─────────────
            missing, missing_hint = self._detect_missing_columns(
                question,
                intent,
            )

            if missing and not col_overrides:

                return self._pack(
                    intent=intent,
                    code="",
                    result=None,
                    rtype="clarify",
                    insight=f"""
I could not confidently identify these concepts:
{", ".join(missing)}

Please select the most appropriate columns.
""",
                    error_msg="",
                    missing_cols=missing,
                    retries=0,
                )

            # ── Build AI prompt ─────────────────────────────
            prompt = build_code_prompt(
                question=question,
                schema_context=self.context,
                history=self.history,
                intent=intent,
                missing_col_hint=missing_hint            )

            code = ""
            exec_result = {}
            retries = 0
            error_feedback = ""

            # ── Retry loop ──────────────────────────────────
            for attempt in range(MAX_RETRIES):

                retries = attempt + 1

                retry_prompt = prompt

                if error_feedback:

                    retry_prompt += f"""

Previous attempt failed with error:
{error_feedback}

Fix the issue and rewrite COMPLETE executable code.
"""

                raw_response = query_ollama(
                    prompt=retry_prompt,
                    system=CODE_SYSTEM,
                    temperature=TEMPERATURE_CODE,
                )

                code = extract_code(raw_response)

                # ── Validate generated code ────────────────
                valid, validation_error = validate_code(code)

                if not valid:

                    error_feedback = validation_error

                    continue

                # ── Ensure result variable exists ──────────
                if "result" not in code:

                    error_feedback = """
Generated code does not create variable `result`.
Always store final output in `result`.
"""

                    continue

                # ── Execute safely ─────────────────────────
                exec_result = safe_exec(
                    code,
                    self.df,
                )

                if (
                    exec_result.get("error") is None
                    and not exec_result.get("timed_out", False)
                ):
                    break

                error_feedback = exec_result.get(
                    "error",
                    "Execution timed out.",
                )

            # ── Final execution failure ────────────────────
            if (
                exec_result.get("error")
                or exec_result.get("timed_out", False)
            ):

                friendly = self._friendly_error(
                    exec_result.get(
                        "error",
                        "Execution timed out.",
                    )
                )

                return self._pack(
                    intent=intent,
                    code=code,
                    result=None,
                    rtype="error",
                    insight="",
                    error_msg=friendly,
                    missing_cols=[],
                    retries=retries,
                )

            # ── Extract result ─────────────────────────────
            result = exec_result.get("result")

            # ── Missing result handling ────────────────────
            if result is None:

                return self._pack(
                    intent=intent,
                    code=code,
                    result=None,
                    rtype="error",
                    insight="",
                    error_msg="""
AI generated code did not produce a valid result.
Try rephrasing your question.
""",
                    missing_cols=[],
                    retries=retries,
                )

            # ── Clarification flow ─────────────────────────
            if (
                isinstance(result, str)
                and result.startswith("CLARIFY:")
            ):

                reason = result.replace(
                    "CLARIFY:",
                    "",
                ).strip()

                return self._pack(
                    intent=intent,
                    code=code,
                    result=None,
                    rtype="clarify",
                    insight=reason,
                    error_msg="",
                    missing_cols=missing,
                    retries=retries,
                )

            # ── Chart signal ───────────────────────────────
            if (
                isinstance(result, str)
                and result.startswith("CHART:")
            ):

                return self._pack(
                    intent=intent,
                    code=code,
                    result=result,
                    rtype="chart",
                    insight="",
                    error_msg="",
                    missing_cols=[],
                    retries=retries,
                )

            # ── Detect result type ─────────────────────────
            rtype = self._detect_result_type(result)

            # ── Generate AI insight ────────────────────────
            insight = self._generate_insight(
                question,
                result,
            )

            # ── Store history ──────────────────────────────
            self.history.append(
                {
                    "question": question,
                    "intent": intent,
                    "result_type": rtype,
                    "answer_preview": str(result)[:300],
                }
            )

            # ── Final response ─────────────────────────────
            return self._pack(
                intent=intent,
                code=code,
                result=result,
                rtype=rtype,
                insight=insight,
                error_msg="",
                missing_cols=[],
                retries=retries,
            )

        except Exception as e:

            return self._pack(
                intent="error",
                code="",
                result=None,
                rtype="error",
                insight="",
                error_msg=str(e),
                missing_cols=[],
                retries=0,
            )

    # ─────────────────────────────────────────────────────────
    # RESULT TYPE DETECTION
    # ─────────────────────────────────────────────────────────
    def _detect_result_type(self, result):

        if isinstance(result, pd.DataFrame):
            return "dataframe"

        if isinstance(result, pd.Series):
            return "series"

        if isinstance(result, (int, float)):
            return "scalar"

        if isinstance(result, str):

            if result.startswith("CHART:"):
                return "chart"

            return "narrative"

        return "narrative"

    # ─────────────────────────────────────────────────────────
    # AI INSIGHT GENERATION
    # ─────────────────────────────────────────────────────────
    def _generate_insight(
        self,
        question,
        result,
    ):

        try:

            if isinstance(result, pd.DataFrame):
                preview = result.head(10).to_string()

            else:
                preview = str(result)

            insight_system, insight_prompt = build_insight_prompt(
                question,
                preview[:1200],
                self.context,
                self.domain,
            )

            insight = query_ollama(
                prompt=insight_prompt,
                system=insight_system,
                temperature=TEMPERATURE_CHAT,
            )

            return insight

        except Exception:

            return "Analysis completed successfully."

    # ─────────────────────────────────────────────────────────
    # MISSING COLUMN DETECTION
    # ─────────────────────────────────────────────────────────
    def _detect_missing_columns(
        self,
        question,
        intent,
    ):

        concepts_needed = []

        q_lower = question.lower()

        concept_triggers = {
            "profit": ["profit", "margin", "net"],
            "cost": ["cost", "expense", "spending"],
            "revenue": ["revenue", "sales", "income"],
            "date": [
                "trend",
                "forecast",
                "monthly",
                "weekly",
                "daily",
                "over time",
            ],
            "quantity": [
                "quantity",
                "qty",
                "units sold",
            ],
        }

        for concept, triggers in concept_triggers.items():

            if any(t in q_lower for t in triggers):

                col = (
                    self.col_memory.get(concept)
                    or find_column_by_concept(
                        concept,
                        self.schema,
                    )
                )

                if col is None:
                    concepts_needed.append(concept)

        hints = []

        for concept in concepts_needed:

            available = [
                c
                for c, m in self.schema.items()
                if m["role"] == "numeric"
            ][:5]

            hints.append(
                f"No '{concept}' column found. Available numeric columns: {available}"
            )

        return concepts_needed, "\n".join(hints)

    # ─────────────────────────────────────────────────────────
    # FRIENDLY ERRORS
    # ─────────────────────────────────────────────────────────
    def _friendly_error(self, raw_error: str):

        if raw_error is None:
            return "Unknown error occurred."

        raw_error = str(raw_error)

        if "KeyError" in raw_error:

            import re

            match = re.search(
                r"KeyError: '?([^'\"]+)'?",
                raw_error,
            )

            col = match.group(1) if match else ""

            return f"""
Column '{col}' was not found in your dataset.

Try:
- using another column name
- selecting a column manually
- rephrasing your question
"""

        if "NameError" in raw_error:

            return """
A variable or column used in the generated analysis does not exist.
"""

        if "SyntaxError" in raw_error:

            return """
The AI generated invalid Python code.
Please try rephrasing your question more clearly.
"""

        if "TypeError" in raw_error:

            return """
The operation failed because of incompatible data types.
"""

        if "timed out" in raw_error.lower():

            return """
The analysis took too long to execute.
Try using a simpler or more specific query.
"""

        return f"Analysis failed: {raw_error}"

    # ─────────────────────────────────────────────────────────
    # STANDARD RESPONSE FORMAT
    # ─────────────────────────────────────────────────────────
    @staticmethod
    def _pack(
        intent,
        code,
        result,
        rtype,
        insight,
        error_msg,
        missing_cols,
        retries,
    ):

        return {
            "intent": intent,
            "code": code,
            "result": result,
            "result_type": rtype,
            "insight": insight,
            "error_msg": error_msg,
            "missing_cols": missing_cols,
            "retries": retries,
        }