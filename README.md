# 🧠 AI Python Code Decoder (Streamlit)

# 🔄 Build Status

![Python CI](https://github.com/<username>/<repo>/actions/workflows/python-ci.yml/badge.svg)
![Code Quality](https://github.com/<username>/<repo>/actions/workflows/code-quality.yml/badge.svg)
![Full CI](https://github.com/<username>/<repo>/actions/workflows/full-ci.yml/badge.svg)
![Streamlit Deploy](https://github.com/<username>/<repo>/actions/workflows/deploy-streamlit.yml/badge.svg)
![HF Deploy](https://github.com/<username>/<repo>/actions/workflows/hf-deploy.yml/badge.svg)



This is a **study-focused Streamlit app** that lets you:

- Paste Python code or upload a `.py` file
- Choose an AI provider (OpenAI / Anthropic / Ollama / Local mock)
- Control model, temperature, and explanation detail level
- Get:
  - A structured explanation of the code
  - Optional quiz questions / flashcards for study
- See basic static analysis (functions, classes, imports, LOC)

Perfect for self-study, teaching, or exploring unfamiliar codebases.

---

## 🚀 Quick Start

### 1. Clone or download this repo

If you got this as a ZIP, unzip it and `cd` into the folder:

```bash
cd ai-code-decoder
```

### 2. Create a virtual environment (optional but recommended)

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set API keys (as needed)

You can either:

- Set environment variables, **or**
- Enter keys directly in the app sidebar

#### OpenAI

```bash
export OPENAI_API_KEY="sk-..."
```

#### Anthropic

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

#### Ollama (local)

Install and run [Ollama](https://ollama.com/), then pull a model, e.g.:

```bash
ollama pull llama3.1
```

By default, the app assumes Ollama is at:

- `http://localhost:11434`

You can change this with the `OLLAMA_BASE_URL` env var if needed.

### 5. Run the Streamlit app

```bash
streamlit run app.py
```

Then open the URL printed in the terminal (usually http://localhost:8501).

---

## 🧩 Features

- **Multi-provider support**
  - OpenAI Chat Completions
  - Anthropic Messages API
  - Ollama local models (via HTTP)
  - A "Mock" provider if you just want to try the UI without any API

- **Study / learning modes**
  - **Explanation only** – structured overview, walkthrough, and notes
  - **Explanation + quiz** – plus flashcard-style Q&A
  - **Quiz only** – just questions so you can test your understanding

- **Static analysis (no AI required)**
  - Number of lines of code
  - Function count
  - Class count
  - Import count
  - Syntax error detection

- **Configurable options**
  - Provider
  - Model name
  - Detail level (`low`, `medium`, `high`)
  - Temperature
  - Study mode
  - Toggle static analysis

---

## 📁 Project Structure

```text
ai-code-decoder/
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
├── core/
│   ├── __init__.py
│   ├── ai_providers.py
│   └── analysis_utils.py
└── config/
    └── settings_example.toml
```

You can copy `config/settings_example.toml` to `config/settings.toml` and adapt it if you want to centralize defaults (provider, model, etc.). This is optional.

---

## 🧪 Customization Ideas

- Add **more study modes** (e.g., "Ask me 5 random questions about this code")
- Integrate with a **database** to save your code snippets and explanations
- Add **syntax highlighting themes**
- Extend static analysis with:
  - Cyclomatic complexity
  - Dependency graphs
  - Code smells / style issues

---

## 📜 License

Use this freely for personal or educational purposes. You can host it on your own GitHub, extend it, and adapt it to your learning workflow.
