"""
Thin wrapper so the experiments work with either provider.

Set ONE of these in your environment or in a local .env file (never commit it):
    ANTHROPIC_API_KEY=...        -> uses the Anthropic API  (default model claude-haiku-5-5)
    OPENAI_API_KEY=...           -> uses an OpenAI-compatible API (default model gpt-4o-mini)
                                    set OPENAI_BASE_URL too if your trainer gives you an endpoint
Optional: MODEL=<model name> overrides the default.
"""
import os

try:  # optional convenience; fine if python-dotenv is missing
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class NoAPIKey(RuntimeError):
    """Raised when no provider key is configured."""


def provider():
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    raise NoAPIKey("Set ANTHROPIC_API_KEY or OPENAI_API_KEY (see .env.example).")


def model_name():
    default = {"anthropic": "claude-haiku-5-5", "openai": "gpt-4o-mini"}[provider()]
    return os.getenv("MODEL", default)


def generate(prompt, temperature, max_tokens=150):
    """Return the model's text reply for one prompt at the given temperature."""
    if provider() == "anthropic":
        import anthropic
        resp = anthropic.Anthropic().messages.create(
            model=model_name(), max_tokens=max_tokens, temperature=temperature,
            messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in resp.content if b.type == "text").strip()
    from openai import OpenAI
    resp = OpenAI().chat.completions.create(
        model=model_name(), max_tokens=max_tokens, temperature=temperature,
        messages=[{"role": "user", "content": prompt}])
    return resp.choices[0].message.content.strip()
