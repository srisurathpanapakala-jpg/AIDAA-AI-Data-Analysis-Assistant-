import requests
from config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT
)

def query_ollama(
    prompt: str,
    system: str = "",
    temperature: float = 0.0,
    model: str = None,
) -> str:

    model = model or OLLAMA_MODEL

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": system
            },
            {
                "role": "user",
                "content": prompt
            },
        ],
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_gpu": 99,
            "num_thread": 4,
            "num_ctx": 4096,
            "repeat_penalty": 1.1,
        },
    }

    try:

        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=OLLAMA_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()

        return data["message"]["content"].strip()

    except requests.exceptions.ConnectionError:

        return (
            "⚠️ Cannot connect to Ollama.\n\n"
            "Please run:\n"
            "`ollama serve`"
        )

    except requests.exceptions.Timeout:

        return (
            "⚠️ Model response timed out.\n\n"
            "Try using a smaller or quantized model."
        )

    except Exception as e:

        return f"⚠️ Ollama Error: {str(e)}"
call_ollama = query_ollama