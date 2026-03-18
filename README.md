# PRISM·EDGE: Insider Threat Detection Platform

> *Every employee. Every signal. One risk score.*

An unsupervised Machine Learning platform designed to detect anomalous insider threats from system logs in real time. It uses a dual-engine ensemble of **Isolation Forest** and **DBSCAN** to eliminate the need for labeled training data, making it deployable in diverse enterprise environments instantly.

## Features & Architecture

* **High-Speed Log Generator**: A simulated data ingestion layer mimicking a SIEM, producing live events across 4 subsystems (Auth Service, Database, File Server, Admin Panel).
* **Machine Learning Pipeline (FastAPI / Scikit-Learn)**:
  * Uses an **Isolation Forest** to identify novel outliers in multivariate numeric boundaries (bytes, time, access counts).
  * Uses **DBSCAN** spatial clustering to cross-validate density-based anomalies.
  * Continuously learns via sliding windows natively inside the Python backend.
* **5 Core Detection Signals**:
  * Off-Hours Logins
  * Data Exfiltration (High Volume)
  * Access Spikes (Rate Limiting)
  * Privilege Escalation
  * Authentication Bursts (Brute Force)
* **AI Architect Explainer**: Simulates advanced AI reasoning, parsing the anomaly metrics securely and generating SOC-ready natural language incident summaries.
* **SIEM / CEF Export**: Native local exporter generating universally-compatible Common Event Format strings specifically meant for Splunk or QRadar integrations.
* **Live React Dashboard**: A modern, responsive interface built with Vite, React, and Tailwind CSS v4 logging real-time anomaly alerts via WebSockets.

## Setup Instructions

### 1. Requirements
- Python 3.10+
- Node.js v18+

### 2. Running the Backend
From the root directory:
```bash
cd backend
python -m venv venv
# On Windows: .\venv\Scripts\activate | On Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python main.py
```
*The backend will initialize, warm up the ML models with 50 logs, and immediately boot the WebSocket server on `ws://localhost:8000/ws/alerts`. Detected anomalies will be written to `backend/cef_alerts.log`.*

### 3. Running the Frontend
From the root directory:
```bash
cd frontend
npm install
npm run dev
```
*Open your browser to the local Vite URL (typically `http://localhost:5173`) to view the live dashboard and threat feed.*
