import pandas as pd
import numpy as np
import threading
import traceback

from config import EXEC_TIMEOUT_SEC


SAFE_BUILTINS = {
    "len": len,
    "range": range,
    "list": list,
    "dict": dict,
    "set": set,
    "tuple": tuple,
    "str": str,
    "int": int,
    "float": float,
    "bool": bool,
    "round": round,
    "abs": abs,
    "min": min,
    "max": max,
    "sum": sum,
    "sorted": sorted,
    "enumerate": enumerate,
    "zip": zip,
    "isinstance": isinstance,

    # Disable print
    "print": lambda *a, **k: None,

    "__builtins__": {},
}


def safe_exec(code: str, df: pd.DataFrame) -> dict:

    local_ns = {
        "df": df.copy(),
        "pd": pd,
        "np": np,

        # VERY IMPORTANT
        "result": None,
    }

    result_container = {
        "success": False,
        "result": None,
        "error": None,
        "timed_out": False,
    }

    def _run():

        try:

            compiled = compile(
                code,
                "<analyst>",
                "exec",
            )

            exec(
                compiled,
                SAFE_BUILTINS,
                local_ns,
            )

            result_container["result"] = local_ns.get(
                "result",
                None,
            )

            result_container["success"] = True

        except Exception:

            result_container["error"] = traceback.format_exc()

            result_container["success"] = False

    thread = threading.Thread(
        target=_run,
        daemon=True,
    )

    thread.start()

    thread.join(timeout=EXEC_TIMEOUT_SEC)

    if thread.is_alive():

        result_container["timed_out"] = True

        result_container["success"] = False

        result_container["error"] = (
            f"Execution timed out after "
            f"{EXEC_TIMEOUT_SEC} seconds."
        )

    return result_container