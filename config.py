# ── Model ────────────────────────────────────────────────────
OLLAMA_BASE_URL  = "http://127.0.0.1:11434"
OLLAMA_MODEL     = "deepseek-coder:6.7b-instruct-q4_K_M"
OLLAMA_TIMEOUT   = 120
TEMPERATURE_CODE = 0.0    # deterministic for code generation
TEMPERATURE_CHAT = 0.3    # slight creativity for insights

# ── Execution ────────────────────────────────────────────────
MAX_RETRIES      = 3
EXEC_TIMEOUT_SEC = 30
MAX_ROWS_DISPLAY = 500
MAX_PROMPT_CHARS = 3000   # compress schema if larger

# ── Memory ──────────────────────────────────────────────────
MAX_HISTORY_TURNS = 6