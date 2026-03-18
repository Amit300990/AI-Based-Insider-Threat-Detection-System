import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from datetime import datetime

class ThreatDetector:
    def __init__(self):
        # Sliding window of features
        self.history = []
        # Max logs to keep in memory for real-time model training
        self.max_history = 500
        
        # Ensembles
        self.iso_forest = IsolationForest(contamination=0.05, random_state=42)
        self.scaler = StandardScaler()
        
        self.is_fitted = False
        self.train_counter = 0

    def _extract_features(self, log):
        dt = datetime.fromisoformat(log["timestamp"])
        hour = dt.hour
        return [
            hour,
            log["bytes_transferred"],
            log["access_count"],
            log["privilege_level"]
        ]

    def process_log(self, log):
        features = self._extract_features(log)
        self.history.append(features)
        
        if len(self.history) > self.max_history:
            self.history.pop(0)

        # We need an initial batch of normal data to establish baseline
        if len(self.history) < 50:
            log["risk_score"] = 0.0
            log["is_anomaly"] = False
            log["detected_signals"] = []
            log["model_signals"] = {"isolation_forest": 0, "dbscan": 0}
            return log

        # Retrain Isolation Forest periodically to adapt to new baselines
        self.train_counter += 1
        if self.train_counter >= 50 or not self.is_fitted:
            df = pd.DataFrame(self.history)
            self.X_scaled = self.scaler.fit_transform(df)
            self.iso_forest.fit(self.X_scaled)
            self.is_fitted = True
            self.train_counter = 0

        # Scale target log
        target_scaled = self.scaler.transform([features])
        
        # --- Isolation Forest Inference ---
        iso_pred = self.iso_forest.predict(target_scaled)
        # Returns 1 for inliers, -1 for outliers
        iso_anomaly = 1 if iso_pred[0] == -1 else 0

        # --- DBSCAN Inference ---
        # DBSCAN doesn't predict single new points out of the box, so we fit on a smaller recent window
        window = self.history[-100:]
        window_df = pd.DataFrame(window)
        window_scaled = self.scaler.transform(window_df)
        
        dbscan = DBSCAN(eps=1.5, min_samples=3)
        live_labels = dbscan.fit_predict(window_scaled)
        # Check if the most recent point is an anomaly (-1)
        dbscan_anomaly = 1 if live_labels[-1] == -1 else 0

        # Composite score
        composite_score = (iso_anomaly + dbscan_anomaly) / 2.0
        
        # Extract signal strings mathematically for the frontend dashboard
        dt = datetime.fromisoformat(log["timestamp"])
        signals = []
        if log["bytes_transferred"] >= 500000: signals.append("data-exfil")
        if log["access_count"] >= 100: signals.append("access-spike")
        if dt.hour < 5 or dt.hour > 22: signals.append("off-hours")
        if log["privilege_level"] > 1: signals.append("privilege-escalation")
        if log["action"] == "failed_login" and log["access_count"] >= 20: signals.append("auth-burst")

        log["risk_score"] = float(composite_score)
        log["is_anomaly"] = composite_score > 0
        log["detected_signals"] = signals
        log["model_signals"] = {
            "isolation_forest": iso_anomaly,
            "dbscan": dbscan_anomaly
        }
        
        return log
