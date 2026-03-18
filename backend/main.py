import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from cef_exporter import log_to_cef
from llm_explainer import generate_ai_summary
from log_generator import generate_log_stream
from ml_models import ThreatDetector

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

detector = ThreatDetector()

@app.websocket("/ws/alerts")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    print("Warming up ML models with 50 baseline logs...")
    generator = generate_log_stream()
    # Feed 50 normal logs to baseline the ML models BEFORE streaming
    for _ in range(50):
        log = next(generator)
        # ensure it's normal for baseline
        log["bytes_transferred"] = min(log["bytes_transferred"], 5000)
        log["access_count"] = min(log["access_count"], 5)
        log["privilege_level"] = 1
        detector.process_log(log)
    print("Warmup complete. Streaming anomalies and logs...")

    try:
        while True:
            # Generate one log
            raw_log = next(generator)
            # Evaluate log with our ensemble
            processed_log = detector.process_log(raw_log)
            
            if processed_log.get("is_anomaly"):
                processed_log["ai_summary"] = generate_ai_summary(processed_log)
                processed_log["cef_log"] = log_to_cef(processed_log)
                
            # Send result
            await websocket.send_json(processed_log)
            
            # Send ~2 logs per second
            await asyncio.sleep(0.5)
    except Exception as e:
        print(f"WebSocket Error: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
