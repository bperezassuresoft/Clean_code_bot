"""LLM provider wrapper abstractions.

Currently provides an OpenAI wrapper (openai>=1.0.0); Groq adapter is a stub.
"""
import os
import time

try:
    import openai
except ImportError:
    openai = None  # type: ignore[assignment]


def send_prompt(system: str, user: str, provider: str = "openai", timeout: int = 60) -> str:
    """Send system and user prompts to the selected provider and return the raw text response.

    Requires OPENAI_API_KEY in the environment for the openai provider.
    Retries up to 3 times on transient API/rate-limit errors (delays: 2, 4, 8 s).
    Groq is not yet implemented.
    """
    provider = provider.lower()
    if provider == "openai":
        if openai is None:
            raise RuntimeError("openai package not installed. Add 'openai' to requirements.txt")
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set in environment; set it to call OpenAI.")

        client = openai.OpenAI(api_key=api_key)
        delays = [2, 4, 8]
        last_exc = None
        for attempt, delay in enumerate(delays, start=1):
            try:
                resp = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    temperature=0.2,
                    max_tokens=3000,
                    timeout=timeout,
                )
                return resp.choices[0].message.content
            except openai.RateLimitError as e:
                last_exc = e
                if attempt < len(delays):
                    time.sleep(delay)
            except openai.APIError as e:
                last_exc = e
                if attempt < len(delays):
                    time.sleep(delay)
        raise RuntimeError(f"OpenAI API failed after {len(delays)} attempts: {last_exc}")
    elif provider == "groq":
        raise NotImplementedError("Groq provider adapter not implemented yet")
    else:
        raise ValueError(f"Unknown provider: {provider}")
