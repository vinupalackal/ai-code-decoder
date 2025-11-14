
import os, httpx, json

def _prompt(code, detail, study, extra):
    return f"Explain code in {detail} detail, study={study}, extra={extra}:\n```python\n{code}\n```"

def ollama_health(url):
    try:
        with httpx.Client(timeout=5.0) as c:
            r=c.get(url+"/api/tags")
            return r.status_code==200
    except:
        return False

# -------- OpenAI call with quota detection --------
def call_openai(model, key, code, detail, study, extra, temp):
    try:
        from openai import OpenAI
    except:
        return {"error":True, "type":"import", "message":"OpenAI SDK missing"}

    key = key or os.getenv("OPENAI_API_KEY")
    if not key:
        return {"error":True, "type":"missing_key", "message":"No OpenAI key"}

    client = OpenAI(api_key=key)
    try:
        r = client.chat.completions.create(
            model=model,
            messages=[{"role":"user","content":_prompt(code,detail,study,extra)}],
            temperature=temp
        )
        return {"error":False, "content":r.choices[0].message.content}
    except Exception as ex:
        ex = str(ex)
        if "429" in ex or "insufficient_quota" in ex:
            return {"error":True,"type":"quota","message":ex}
        return {"error":True,"type":"other","message":ex}

# -------- Ollama call with safe parsing & fallback --------
def call_ollama(model, url, code, detail, study, extra, temp):
    url = url or "http://localhost:11434"

    # health check
    if not ollama_health(url):
        return "❌ Ollama is not running or unreachable."

    payload = {
        "model": model,
        "messages":[{"role":"user","content":_prompt(code,detail,study,extra)}],
        "options":{"temperature":temp},
        "stream": False
    }

    try:
        with httpx.Client(timeout=120.0) as c:
            r = c.post(url+"/api/chat", json=payload)
            text = r.text.strip()

            # take only last json block if multiple lines
            if "\n" in text:
                last = text.split("\n")[-1].strip()
            else:
                last = text

            # remove any pre-log text before real JSON
            if "{" in last:
                last = last[last.find("{"):]
            return json.loads(last)["message"]["content"]
    except Exception as ex:
        return f"Ollama error: {ex}"

# -------- Dispatcher with auto fallback --------
def get_explanation(provider, model, code, detail, study, extra="", temperature=0.2,
                    openai_api_key=None, anthropic_api_key=None, ollama_base_url=None):

    if provider=="openai":
        res = call_openai(model, openai_api_key, code, detail, study, extra, temperature)
        if not res.get("error"):
            return res["content"]

        # quota fallback
        if res.get("type")=="quota":
            return "⚠️ OpenAI quota exceeded → Auto-switching to local Ollama...\n\n" +                 call_ollama(os.getenv("OLLAMA_FALLBACK_MODEL","llama3.1"), ollama_base_url,
                            code, detail, study, extra, temperature)

        return "OpenAI error: "+res.get("message","unknown error")

    if provider=="ollama":
        return call_ollama(model, ollama_base_url, code, detail, study, extra, temperature)

    return "Provider not implemented"
