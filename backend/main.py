import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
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

LLM_SETTINGS = {
    "provider": "mock",
    "api_key": ""
}

class LLMPayload(BaseModel):
    provider: str
    api_key: str

@app.post("/api/settings")
async def update_settings(payload: LLMPayload):
    LLM_SETTINGS["provider"] = payload.provider
    LLM_SETTINGS["api_key"] = payload.api_key
    print(f"Update: LLM Configuration set to {payload.provider}")
    return {"status": "success"}

detector = ThreatDetector()

@app.websocket("/ws/alerts")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    print("Warming up ML models with 50 logs...")
    generator = generate_log_stream()
    for _ in range(50):
        log = next(generator)
        log["bytes_transferred"] = min(log["bytes_transferred"], 5000)
        log["access_count"] = min(log["access_count"], 5)
        log["privilege_level"] = 1
        detector.process_log(log)
    print("Warmup complete. Streaming anomalies and logs...")

    try:
        while True:
            raw_log = next(generator)
            processed_log = detector.process_log(raw_log)
            
            if processed_log.get("is_anomaly"):
                # Run the blocking LLM request in a threadpool to prevent websocket freezing
                processed_log["ai_summary"] = await asyncio.to_thread(generate_ai_summary, processed_log, LLM_SETTINGS)
                processed_log["cef_log"] = log_to_cef(processed_log)
                
            await websocket.send_json(processed_log)
            await asyncio.sleep(0.5)
    except Exception as e:
        print(f"WebSocket Error: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
