import time
import random
import psutil
from datetime import datetime

# Core Subsystems defined by architecture
SUBSYSTEMS = ["auth_service", "database", "file_server", "admin_panel"]

# Toggle for Phase 3 ingestion via actual OS metrics
USE_REAL_OS_METRICS = True
_last_net_io = None

def get_real_os_metrics():
    global _last_net_io
    
    current_net_io = psutil.net_io_counters()
    if _last_net_io is None:
        _last_net_io = current_net_io
        time.sleep(0.5)
        current_net_io = psutil.net_io_counters()

    # Calculate differential metric bandwidth over loop interval
    bytes_transferred = (current_net_io.bytes_sent + current_net_io.bytes_recv) - \
                        (_last_net_io.bytes_sent + _last_net_io.bytes_recv)
    _last_net_io = current_net_io

    # Process connection count via psutil
    try:
        conns = len(psutil.net_connections(kind='inet'))
    except (psutil.AccessDenied, PermissionError):
        conns = random.randint(10, 50)
        
    num_users = len(psutil.users()) if psutil.users() else 1

    return {
        "timestamp": datetime.now().isoformat(),
        "user_id": f"os_sys_{num_users}",
        "action": "network_poll" if bytes_transferred > 0 else "process_poll",
        "subsystem": "file_server" if bytes_transferred > 500000 else random.choice(SUBSYSTEMS),
        "bytes_transferred": max(0, bytes_transferred),
        "access_count": conns,
        "privilege_level": num_users
    }

def generate_normal_log():
    if USE_REAL_OS_METRICS:
        return get_real_os_metrics()
        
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
    
    # 5 Detection Signals mapping
    if log_type == "off-hours":
        base_log["timestamp"] = (datetime.now().replace(hour=3, minute=15)).isoformat()
    elif log_type == "data-exfil":
        base_log["bytes_transferred"] = base_log["bytes_transferred"] + random.randint(500000, 1000000)
        base_log["subsystem"] = "file_server"
    elif log_type == "access-spike":
        base_log["access_count"] = base_log["access_count"] + random.randint(200, 500)
    elif log_type == "privilege-escalation":
        base_log["privilege_level"] = 10
    elif log_type == "auth-burst":
        base_log["action"] = "failed_login"
        base_log["access_count"] = base_log["access_count"] + random.randint(20, 50)
        base_log["subsystem"] = "auth_service"
    
    return base_log

def generate_log_stream():
    """Yields an infinite stream of live OS telemetry with occasional injected attacks."""
    anomaly_types = ["off-hours", "data-exfil", "access-spike", "privilege-escalation", "auth-burst"]
    while True:
        # 5% chance to overlay an attack template onto live traffic for ML capability demonstration
        if random.random() < 0.05:
            anomaly_type = random.choice(anomaly_types)
            yield inject_anomaly(anomaly_type)
        else:
            yield generate_normal_log()
        
        # Throttled live event frequency
        if USE_REAL_OS_METRICS:
            time.sleep(0.5)
