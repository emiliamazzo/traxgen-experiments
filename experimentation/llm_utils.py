from openai import OpenAI
from datetime import datetime
from typing import Tuple, Dict
import time

def call_open_source_models(
    prompt: str,
    api_key: str,
    model: str = "meta-llama/llama-4-maverick:free",
) -> Tuple[str, float, Dict[str,int]]:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    """
    Sends a prompt to an open-source language model via OpenRouter and returns the response,
    execution time, and token usage statistics.

    Parameters:
    -----------
    prompt : str
        The user prompt to send to the model.
    api_key : str
        The API key for authenticating with OpenRouter.
    model : str, optional
        The model identifier to use (default is "meta-llama/llama-4-maverick:free").

    Returns:
    --------
    Tuple[str, float, Dict[str, int]]
        A tuple containing:
            - The model's response (or error message string if failed),
            - The time taken in seconds to get the response,
            - A dictionary with token usage: 'prompt_tokens', 'completion_tokens', 'total_tokens'.
    """
    
    max_retries = 2
    backoff_secs = 10
    last_error = None
    
    for attempt in range(1, max_retries+1):
        start = datetime.now()
        completion = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        end = datetime.now()
        time_taken = (end - start).total_seconds()

        # 1) if OpenRouter reports an error payload
        err = getattr(completion, "error", None)
        if err is not None:
            code = err.get("code")
            msg  = err.get("message", "Unknown error")
            last_error = (code, msg)

            # on rate‑limit 429, retry
            if code == 429 and attempt < max_retries:
                wait = backoff_secs * attempt
                print(f"\033[91m❌❌❌❌❌ [WARN] rate‑limit hit, retry {attempt}/{max_retries} in {wait}s ❌❌❌❌❌\033[0m")
                time.sleep(wait)
                continue

            # non‑retryable or final retry: return the error as trajectory
            error_str = f"Error {code}: {msg}"
            return error_str, time_taken, {"prompt_tokens":0,"completion_tokens":0,"total_tokens":0}

        # 2) sanity‑check choices
        choices = getattr(completion, "choices", None)
        if not choices or not getattr(choices[0], "message", None):
            last_error = ("NoChoices", "No response from model")
            break

        # 3) pull out usage safely
        usage = getattr(completion, "usage", None) or {}
        def safe_int(x): return x or 0
        usage_dict = {
            "prompt_tokens":     safe_int(getattr(usage, "prompt_tokens", 0)),
            "completion_tokens": safe_int(getattr(usage, "completion_tokens", 0)),
            "total_tokens":      safe_int(getattr(usage, "total_tokens", 0)),
        }

        return (
            choices[0].message.content,
            time_taken,
            usage_dict
        )