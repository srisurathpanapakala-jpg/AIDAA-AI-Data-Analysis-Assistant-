import re

INTENT_PATTERNS = {
    "forecast":   r"\b(predict|forecast|future|next\s+\d|project|trend\s+ahead|estimate)\b",
    "anomaly":    r"\b(anomal|outlier|unusual|spike|drop|irregular|weird)\b",
    "chart":      r"\b(plot|chart|graph|visuali[sz]e|show\s+(me\s+)?a?\s*(chart|graph|plot|trend|distribution)|histogram|bar|line|scatter|pie)\b",
    "compare":    r"\b(compar|vs\.?|versus|difference|better|worse|rank|top|bottom|best|worst)\b",
    "aggregate":  r"\b(total|sum|count|average|mean|median|max|min|how\s+many|how\s+much)\b",
    "insight":    r"\b(insight|why|explain|reason|cause|recommend|suggest|analyse|analyze|pattern|what\s+does)\b",
    "converse":   r"^(hi|hello|thanks|thank you|what can you|help me|what is|who are)",
}

def classify_intent(question: str) -> str:
    q = question.lower().strip()
    for intent, pattern in INTENT_PATTERNS.items():
        if re.search(pattern, q):
            return intent
    return "aggregate"  # safe default: compute something


def needs_visualization(intent: str) -> bool:
    return intent in {"chart", "forecast", "anomaly"}


def is_conversational(intent: str) -> bool:
    return intent == "converse"