import time
import random
from datetime import datetime, timedelta

# Core Subsystems defined by architecture
SUBSYSTEMS = ["auth_service", "database", "file_server", "admin_panel"]

def generate_normal_log():
    return {
        "timestamp": datetime.now().isoformat(),
        "user_id": f"user_{random.randint(100, 999)}",
        "action": "login" if random.random() > 0.5 else "read",
        "subsystem": random.choice(SUBSYSTEMS),
        "bytes_transferred": random.randint(100, 5000),
        "access_count": random.randint(1, 5),
        "privilege_level": 1
    }

def inject_anomaly(log_type):
    base_log = generate_normal_log()
    
    # 5 Detection Signals
    if log_type == "off-hours":
        # Simulate log at 3 AM
        base_log["timestamp"] = (datetime.now().replace(hour=3, minute=15)).isoformat()
    elif log_type == "data-exfil":
        base_log["bytes_transferred"] = random.randint(500000, 1000000)
    elif log_type == "access-spike":
        base_log["access_count"] = random.randint(200, 500)
    elif log_type == "privilege-escalation":
        base_log["privilege_level"] = 10
    elif log_type == "auth-burst":
        base_log["action"] = "failed_login"
        base_log["access_count"] = random.randint(20, 50)
    
    return base_log

def generate_log_stream():
    """Yields an infinite stream of logs with occasional anomalies."""
    anomaly_types = ["off-hours", "data-exfil", "access-spike", "privilege-escalation", "auth-burst"]
    while True:
        # 5% chance to generate an anomaly
        if random.random() < 0.05:
            anomaly_type = random.choice(anomaly_types)
            yield inject_anomaly(anomaly_type)
        else:
            yield generate_normal_log()
