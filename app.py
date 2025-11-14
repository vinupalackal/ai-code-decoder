import os
from pathlib import Path
from typing import Optional

import streamlit as st

from core.analysis_utils import analyze_code_structure
from core.ai_providers import get_explanation, ProviderName


def load_settings() -> dict:
    """Load optional settings from config/settings.toml if it exists."""
    settings_path = Path("config/settings.toml")
    if not settings_path.exists():
        # fall back to example if needed
        example_path = Path("config/settings_example.toml")
        if not example_path.exists():
            return {}
        settings_path = example_path

    try:
        import tomllib  # Python 3.11+
    except Exception:  # pragma: no cover
        try:
            import tomli as tomllib  # type: ignore
        except Exception:
            return {}

    try:
        with settings_path.open("rb") as f:
            return tomllib.load(f)
    except Exception:
        return {}


def get_setting(settings: dict, path: str, default=None):
    parts = path.split(".")
    cur = settings
    for p in parts:
        if not isinstance(cur, dict) or p not in cur:
            return default
        cur = cur[p]
    return cur


def main():
    st.set_page_config(
        page_title="AI Python Code Decoder",
        page_icon="🧠",
        layout="wide",
    )

    settings = load_settings()

    st.title("🧠 AI Python Code Decoder")
    st.caption("Study-focused code explainer with multiple AI providers and learning modes.")

    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Settings")

        provider: ProviderName = st.selectbox(
            "Provider",
            options=["openai", "anthropic", "ollama", "mock"],
            index=["openai", "anthropic", "ollama", "mock"].index(
                get_setting(settings, "ui.default_provider", "openai")
            ),
            help="Choose which backend model provider to use.",
        )

        if provider == "openai":
            default_model = get_setting(settings, "openai.default_model", "gpt-4o-mini")
        elif provider == "anthropic":
            default_model = get_setting(settings, "anthropic.default_model", "claude-3-5-sonnet-latest")
        elif provider == "ollama":
            default_model = get_setting(settings, "ollama.default_model", "llama3.1")
        else:
            default_model = "mock-model"

        model_name = st.text_input(
            "Model name",
            value=default_model,
            help=(
                "Model name for the selected provider.\n"
                "OpenAI example: gpt-4o-mini\n"
                "Anthropic example: claude-3-5-sonnet-latest\n"
                "Ollama example: llama3.1"
            ),
        )

        detail_level = st.selectbox(
            "Explanation detail level",
            options=["low", "medium", "high"],
            index=["low", "medium", "high"].index(
                get_setting(settings, "ui.default_detail_level", "high")
            ),
        )

        study_mode = st.selectbox(
            "Study mode",
            options=[
                "explanation_only",
                "explanation_plus_quiz",
                "quiz_only",
            ],
            index=[
                "explanation_only",
                "explanation_plus_quiz",
                "quiz_only",
            ].index(get_setting(settings, "ui.default_study_mode", "explanation_plus_quiz")),
            help=(
                "explanation_only: Just explain the code.\n"
                "explanation_plus_quiz: Explain + add study questions.\n"
                "quiz_only: Only output questions so you can test yourself."
            ),
        )

        temperature = st.slider(
            "Temperature (creativity)",
            min_value=0.0,
            max_value=1.0,
            value=float(get_setting(settings, "ui.default_temperature", 0.2)),
            step=0.05,
        )

        show_static_analysis = st.checkbox(
            "Show basic static analysis (functions, classes, etc.)",
            value=True,
        )

        st.markdown("---")
        st.subheader("🔑 API Keys (optional)")

        openai_api_key: Optional[str] = st.text_input(
            "OpenAI API key",
            type="password",
            help="If empty, the app will use the OPENAI_API_KEY environment variable.",
        ) or None

        anthropic_api_key: Optional[str] = st.text_input(
            "Anthropic API key",
            type="password",
            help="If empty, the app will use the ANTHROPIC_API_KEY environment variable.",
        ) or None

        ollama_base_url: Optional[str] = st.text_input(
            "Ollama base URL",
            value=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            help="Base URL for your Ollama instance.",
        ) or None

        st.markdown("---")
        extra_instructions = st.text_area(
            "Extra instructions to the AI (optional)",
            placeholder="E.g., explain this as if I'm a beginner, or focus on performance issues, etc.",
            height=100,
        )

    # Main input area
    st.subheader("1️⃣ Paste your Python code")
    code_input = st.text_area(
        "Python code",
        height=260,
        placeholder="# Paste your Python code here...",
        label_visibility="collapsed",
    )

    uploaded_file = st.file_uploader(
        "Or upload a .py file", type=["py"], help="Uploaded file content will replace the text above."
    )

    if uploaded_file is not None:
        try:
            content = uploaded_file.read().decode("utf-8")
        except UnicodeDecodeError:
            st.error("Could not decode file. Please upload a UTF-8 encoded .py file.")
        else:
            code_input = content
            st.info(f"Loaded code from: `{uploaded_file.name}`")

    # Static analysis section
    if show_static_analysis and code_input.strip():
        st.subheader("2️⃣ Quick code stats (static analysis)")
        stats = analyze_code_structure(code_input)
        if "error" in stats:
            st.warning(stats["error"])
        else:
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Lines of code", stats["num_lines"])
            col2.metric("Functions", stats["num_functions"])
            col3.metric("Classes", stats["num_classes"])
            col4.metric("Import statements", stats["num_imports"])

    # Explanation section
    st.subheader("3️⃣ AI output")

    explain_btn = st.button("🔍 Run AI decoder")

    if explain_btn:
        if not code_input.strip():
            st.warning("Please paste some code or upload a .py file first.")
            return

        with st.spinner("Asking the AI to decode your code..."):
            explanation = get_explanation(
                provider=provider,
                model=model_name,
                code=code_input,
                detail_level=detail_level,
                study_mode=study_mode,
                extra_instructions=extra_instructions,
                temperature=temperature,
                openai_api_key=openai_api_key,
                anthropic_api_key=anthropic_api_key,
                ollama_base_url=ollama_base_url,
            )

        st.markdown("---")
        st.markdown("### 📘 Result")
        st.markdown(explanation)


if __name__ == "__main__":
    main()
