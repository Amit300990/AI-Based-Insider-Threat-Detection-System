import logging
from datetime import datetime

# Setup standard python logger to write to a log file
cef_logger = logging.getLogger("CEF_Exporter")
cef_logger.setLevel(logging.INFO)
file_handler = logging.FileHandler("cef_alerts.log")
formatter = logging.Formatter('%(message)s')
file_handler.setFormatter(formatter)
cef_logger.addHandler(file_handler)

def log_to_cef(anomaly_log):
    """
    Format: CEF:Version|Device Vendor|Device Product|Device Version|Signature ID|Name|Severity|Extension
    Example: CEF:0|PRISM_EDGE|ML-Engine|1.0|100|Anomaly Detected|8|src=192.168.1.1 msg=Data Exfil
    """
    version = "CEF:0"
    vendor = "PRISM_EDGE"
    product = "ML-Engine"
    p_version = "1.0"
    sig_id = "100"
    name = "Anomaly Detected"
    
    # Severity 1-10
    severity = int(anomaly_log.get("risk_score", 0.5) * 10)
    
    # Extensions
    dt = datetime.fromisoformat(anomaly_log["timestamp"]).strftime("%b %d %H:%M:%S")
    user = anomaly_log["user_id"]
    action = anomaly_log["action"]
    subsystem = anomaly_log["subsystem"]
    signals = ",".join(anomaly_log.get("detected_signals", []))
    
    extension = f"rt={dt} suser={user} act={action} cat={subsystem} msg=Anomaly signals: {signals} cs1={anomaly_log['bytes_transferred']} cs1Label=BytesTransferred"
    
    cef_string = f"{version}|{vendor}|{product}|{p_version}|{sig_id}|{name}|{severity}|{extension}"
    
    cef_logger.info(cef_string)
    return cef_string
