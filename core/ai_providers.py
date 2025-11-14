import os
from typing import Literal, Optional

import httpx

ProviderName = Literal["openai", "anthropic", "ollama", "mock"]


def _build_prompt(code: str, detail_level: str, study_mode: str, extra_instructions: str) -> str:
    detail_instructions = {
        "low": "Give a short overview and only the most important details.",
        "medium": "Explain each logical block, but keep paragraphs concise.",
        "high": "Explain line by line or block by block in depth, as a tutor.",
    }

    study_instructions = {
        "explanation_only": "Focus on explaining the code clearly. Do not include quiz questions.",
        "explanation_plus_quiz": (
            "First, explain the code. Then add a section 'Study Questions' with 5–10 quiz-style questions."
        ),
        "quiz_only": (
            "Do not explain the code. Only output a section 'Study Questions' with 8–12 quiz-style questions "
            "about what the code does and how it works."
        ),
    }

    base_prompt = f"""You are a senior software engineer and programming tutor.
Your job is to help a student understand Python code.

Always respond in **GitHub-flavored Markdown** and structure the response like this
(omit sections that don't apply):

1. High-level overview
2. Step-by-step walkthrough
3. Key functions, classes, and data structures
4. Important libraries / APIs and what they do
5. Complexity & performance notes (if relevant)
6. Potential bugs, edge cases, or improvements
7. Study Questions (if requested)

Detail level requested: {detail_level.upper()}
Detail instructions: {detail_instructions.get(detail_level, detail_instructions["high"])}

Study mode requested: {study_mode}
Study mode instructions: {study_instructions.get(study_mode, study_instructions["explanation_plus_quiz"])}

{extra_instructions.strip() if extra_instructions else ""}

Now, analyze and respond about the following Python code:

```python
{code}
```"""

    return base_prompt


def call_openai_chat(
    model: str,
    api_key: Optional[str],
    code: str,
    detail_level: str,
    study_mode: str,
    extra_instructions: str,
    temperature: float = 0.2,
) -> str:
    try:
        from openai import OpenAI  # type: ignore
    except ImportError:
        return (
            "❌ The 'openai' Python package is not installed.\n"
            "Install it with: `pip install openai`"
        )

    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "❌ No OpenAI API key provided. Set OPENAI_API_KEY or enter it in the sidebar."

    client = OpenAI(api_key=api_key)
    prompt = _build_prompt(code, detail_level, study_mode, extra_instructions)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful AI coding tutor."},
                {"role": "user", "content": prompt},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content or "⚠️ Empty response from OpenAI."
    except Exception as e:
        return f"❌ Error calling OpenAI: `{e}`"


def call_anthropic_chat(
    model: str,
    api_key: Optional[str],
    code: str,
    detail_level: str,
    study_mode: str,
    extra_instructions: str,
    temperature: float = 0.2,
) -> str:
    try:
        import anthropic  # type: ignore
    except ImportError:
        return (
            "❌ The 'anthropic' Python package is not installed.\n"
            "Install it with: `pip install anthropic`"
        )

    api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return "❌ No Anthropic API key provided. Set ANTHROPIC_API_KEY or enter it in the sidebar."

    client = anthropic.Anthropic(api_key=api_key)
    prompt = _build_prompt(code, detail_level, study_mode, extra_instructions)

    try:
        message = client.messages.create(
            model=model,
            max_tokens=3000,
            temperature=temperature,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )
        if not message.content:
            return "⚠️ Empty response from Anthropic."
        # content is a list of blocks; we join their text parts
        parts = []
        for block in message.content:
            text = getattr(block, "text", None) or getattr(block, "content", None)
            if text:
                parts.append(str(text))
        return "\n".join(parts).strip()
    except Exception as e:
        return f"❌ Error calling Anthropic: `{e}`"


def call_ollama_chat(
    model: str,
    base_url: Optional[str],
    code: str,
    detail_level: str,
    study_mode: str,
    extra_instructions: str,
    temperature: float = 0.2,
) -> str:
    base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    prompt = _build_prompt(code, detail_level, study_mode, extra_instructions)

    url = base_url.rstrip("/") + "/api/chat"
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful AI coding tutor."},
            {"role": "user", "content": prompt},
        ],
        "options": {
            "temperature": temperature,
        },
        "stream": False,
    }

    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
    except Exception as e:
        return (
            "❌ Error calling Ollama at "
            f"`{url}`: `{e}`\n"
            "Make sure Ollama is running and the model is pulled (e.g., `ollama pull llama3.1`)."
        )

    try:
        message = data.get("message") or {}
        content = message.get("content")
        if not content:
            return "⚠️ Empty response from Ollama."
        return content
    except Exception as e:
        return f"❌ Failed to parse Ollama response: `{e}`"


def mock_explanation(
    code: str,
    detail_level: str,
    study_mode: str,
    extra_instructions: str,
) -> str:
    prompt_preview = code.strip().splitlines()[:8]
    preview = "\n".join(prompt_preview)
    return f"""⚠️ Mock provider selected

No real LLM call was made. This is a **fake explanation** so you can test the UI
without any API keys or network access.

---

### What would normally happen?

The app would send a prompt like this to the selected provider:

```text
Detail level: {detail_level}
Study mode: {study_mode}
Extra instructions: {extra_instructions or "(none)"}
```

With your code:

```python
{preview}
# ... (truncated)
```

Try switching to **OpenAI**, **Anthropic**, or **Ollama** in the sidebar when you're
ready to use a real model.
"""


def get_explanation(
    provider: ProviderName,
    model: str,
    code: str,
    detail_level: str,
    study_mode: str,
    extra_instructions: str = "",
    temperature: float = 0.2,
    openai_api_key: Optional[str] = None,
    anthropic_api_key: Optional[str] = None,
    ollama_base_url: Optional[str] = None,
) -> str:
    """Dispatch call to the selected provider."""

    if provider == "openai":
        return call_openai_chat(
            model=model,
            api_key=openai_api_key,
            code=code,
            detail_level=detail_level,
            study_mode=study_mode,
            extra_instructions=extra_instructions,
            temperature=temperature,
        )
    elif provider == "anthropic":
        return call_anthropic_chat(
            model=model,
            api_key=anthropic_api_key,
            code=code,
            detail_level=detail_level,
            study_mode=study_mode,
            extra_instructions=extra_instructions,
            temperature=temperature,
        )
    elif provider == "ollama":
        return call_ollama_chat(
            model=model,
            base_url=ollama_base_url,
            code=code,
            detail_level=detail_level,
            study_mode=study_mode,
            extra_instructions=extra_instructions,
            temperature=temperature,
        )
    else:
        return mock_explanation(
            code=code,
            detail_level=detail_level,
            study_mode=study_mode,
            extra_instructions=extra_instructions,
        )
