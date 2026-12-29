import time
import litellm
from app.config import settings

litellm.drop_params = True

_MIN_INTERVAL = 4.5  # seconds between calls → ~13 req/min (under 15 RPM)
_last_call_ts = 0.0


def _pace():
    global _last_call_ts
    now = time.time()
    wait = _MIN_INTERVAL - (now - _last_call_ts)
    if wait > 0:
        time.sleep(wait)
    _last_call_ts = time.time()


def call_llm(system: str, user: str, model: str | None = None, max_retries: int = 5) -> tuple[str, float]:
    model = model or settings.CHEAP_MODEL
    last_err = None

    for attempt in range(1, max_retries + 1):
        _pace()
        start = time.perf_counter()
        try:
            resp = litellm.completion(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                api_key=settings.GEMINI_API_KEY,
                timeout=30,
            )
            elapsed_ms = (time.perf_counter() - start) * 1000
            text = (resp.choices[0].message.content or "").strip()
            return text, elapsed_ms
        except Exception as e:
            last_err = e
            msg = str(e)
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg or "503" in msg or "UNAVAILABLE" in msg:
                wait = 20 * attempt
                print(f"[LLM retry {attempt}/{max_retries}] transient error, waiting {wait}s")
                time.sleep(wait)
            else:
                raise

    raise RuntimeError(f"LLM failed after retries: {last_err}")