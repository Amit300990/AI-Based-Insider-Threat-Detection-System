def generate_ai_summary(anomaly_log):
    """
    In a real-world scenario, this would call the OpenAI/Gemini API.
    For this portfolio project, we use a deterministic contextual template
    to simulate high-quality AI incident response insights.
    """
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

    base = f"The ML ensemble flagged `{user}` interacting with `{subsystem.replace('_', ' ')}` because "
    
    if len(summary_parts) > 1:
        reasons = ", and ".join([", ".join(summary_parts[:-1]), summary_parts[-1]])
    else:
        reasons = summary_parts[0]
        
    ai_insight = f"{base}{reasons}. Recommendation: Immediately verify user intent and consider enforcing a temporary session timeout on {user}."
    
    return ai_insight
