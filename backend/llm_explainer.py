import requests

def call_openai(api_key, text_prompt):
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "system", "content": "You are a senior SOC analyst."},
                     {"role": "user", "content": text_prompt}],
        "temperature": 0.3
    }
    resp = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

def call_anthropic(api_key, text_prompt):
    headers = {
        "x-api-key": api_key, 
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    payload = {
        "model": "claude-3-haiku-20240307",
        "max_tokens": 300,
        "system": "You are a senior SOC analyst.",
        "messages": [{"role": "user", "content": text_prompt}]
    }
    resp = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()["content"][0]["text"]

def call_gemini(api_key, text_prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "system_instruction": {"parts": [{"text": "You are a senior SOC analyst."}]},
        "contents": [{"parts": [{"text": text_prompt}]}]
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()["candidates"][0]["content"]["parts"][0]["text"]

def get_deterministic_summary(user, subsystem, summary_parts):
    base = f"The ML ensemble flagged `{user}` interacting with `{subsystem.replace('_', ' ')}` because "
    if len(summary_parts) > 1:
        reasons = ", and ".join([", ".join(summary_parts[:-1]), summary_parts[-1]])
    else:
        reasons = summary_parts[0]
    return f"{base}{reasons}. Recommendation: Immediately verify user intent and consider enforcing a temporary session timeout on {user}."

def generate_ai_summary(anomaly_log, settings=None):
    signals = anomaly_log.get("detected_signals", [])
    user = anomaly_log["user_id"]
    subsystem = anomaly_log["subsystem"]
    
    if not signals:
        return "No significant anomalies detected."

    summary_parts = []
    
    if "off-hours" in signals:
        summary_parts.append(f"activity occurred outside standard business hours")
    if "data-exfil" in signals:
        summary_parts.append(f"an unusually large data transfer ({anomaly_log['bytes_transferred']} bytes) was executed")
    if "access-spike" in signals:
        summary_parts.append(f"a sudden burst of automated requests was detected ({anomaly_log['access_count']} actions)")
    if "privilege-escalation" in signals:
        summary_parts.append(f"elevated privilege tiers (Level {anomaly_log['privilege_level']}) were accessed unexpectedly")
    if "auth-burst" in signals:
        summary_parts.append(f"repeated rapid authentication failures were registered")

    # If no real API key is provided, use the deterministic fallback
    if not settings or not settings.get("api_key") or settings.get("provider") == "mock":
        return get_deterministic_summary(user, subsystem, summary_parts)

    provider = settings["provider"]
    api_key = settings["api_key"]

    prompt = (
        f"Analyze this security anomaly for user '{user}' on subsystem '{subsystem}'.\n"
        f"Anomaly Signals: {', '.join(signals)}\n"
        f"Metrics: Bytes={anomaly_log['bytes_transferred']}, Rate={anomaly_log['access_count']}, Privilege={anomaly_log['privilege_level']}.\n\n"
        "Provide a concise, 2-sentence tactical SOC incident summary explaining the risk and an immediate recommendation. Do not format with markdown, just return plain text."
    )

    try:
        if provider == "openai":
            return call_openai(api_key, prompt)
        elif provider == "anthropic":
            return call_anthropic(api_key, prompt)
        elif provider == "gemini":
            return call_gemini(api_key, prompt)
        else:
            return get_deterministic_summary(user, subsystem, summary_parts)
    except Exception as e:
        print(f"LLM API Error ({provider}): {e}")
        return f"[API CONNECT ERROR] " + get_deterministic_summary(user, subsystem, summary_parts)
