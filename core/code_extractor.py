import re
import ast

FORBIDDEN_TOKENS = [
    "import os", "import sys", "import subprocess", "import shutil",
    "__import__", "open(", "exec(", "eval(", "compile(",
    "os.system", "os.path", "subprocess", "socket", "urllib",
    "requests", "http", "pathlib", "glob", "pickle",
    "__builtins__", "globals()", "locals()", "vars(",
    "getattr(", "setattr(", "delattr(",
]


def extract_code(llm_output: str) -> str:
    """
    Strips ALL markdown artifacts from LLM output.
    Handles: ```python ... ```, ``` ... ```, plain text with explanations.
    """
    text = llm_output.strip()

    # Remove fenced code blocks
    fenced = re.search(r"```(?:python)?\s*\n?(.*?)```", text, re.DOTALL)
    if fenced:
        return fenced.group(1).strip()

    # Remove any leading prose before first code line
    lines = text.split("\n")
    code_lines = []
    in_code = False
    for line in lines:
        stripped = line.strip()
        # Detect start of actual code
        if not in_code:
            is_code_line = (
                stripped.startswith("#")
                or stripped.startswith("result")
                or stripped.startswith("df")
                or re.match(r"^[a-zA-Z_]\w*\s*=", stripped)
                or stripped.startswith("import")
                or stripped.startswith("for ")
                or stripped.startswith("if ")
            )
            if is_code_line:
                in_code = True
        if in_code:
            code_lines.append(line)

    code = "\n".join(code_lines).strip()
    return code if code else text


def validate_syntax(code: str) -> tuple[bool, str]:
    """Returns (is_valid, error_message)."""
    try:
        ast.parse(code)
        return True, ""
    except SyntaxError as e:
        return False, f"Syntax error at line {e.lineno}: {e.msg}"


def check_safety(code: str) -> tuple[bool, str]:
    """Returns (is_safe, blocked_token)."""
    code_lower = code.lower()
    for token in FORBIDDEN_TOKENS:
        if token.lower() in code_lower:
            return False, token
    return True, ""


def has_result_assignment(code: str) -> bool:
    return bool(re.search(r"\bresult\s*=", code))


def validate_code(code: str) -> tuple[bool, str]:
    """Full validation pipeline. Returns (ok, error_message)."""
    if not code.strip():
        return False, "LLM returned empty code."
    safe, blocked = check_safety(code)
    if not safe:
        return False, f"Blocked operation detected: '{blocked}'"
    valid, err = validate_syntax(code)
    if not valid:
        return False, err
    if not has_result_assignment(code):
        return False, "Code does not assign to 'result'. LLM may have returned an explanation instead of code."
    return True, ""