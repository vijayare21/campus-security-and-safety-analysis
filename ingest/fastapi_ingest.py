# fastapi_ingest.py
from fastapi import FastAPI
from pydantic import BaseModel
import random

app = FastAPI()

# Input schema
class InputData(BaseModel):
    motion: float
    person: int
    suspicious: bool
    location: str

@app.post("/predict")
def predict(data: InputData):
    """
    Dummy anomaly detection model.
    Replace with real ML/DL logic later.
    """
    # Example scoring logic
    score = random.random()
    is_anomaly = data.suspicious or (score > 0.7)

    return {
        "is_anomaly": is_anomaly,
        "score": score,
        "location": data.location
    }


















# from fastapi import FastAPI, Request, BackgroundTasks
# from pydantic import BaseModel
# import uvicorn
# import httpx
# import asyncio

# app = FastAPI()

# LANGGRAPH_RUN_ENDPOINT = "http://localhost:9000/run_graph"  # replace with your LangGraph runner endpoint

# class Features(BaseModel):
#     motion: int
#     person: int
#     suspicious: bool

# @app.post("/predict")
# async def predict(features: Features):
#     # Mock scoring logic (replace with real anomaly model)
#     score = features.motion * 0.5 + features.person * 1.2 + (5 if features.suspicious else 0)
#     is_anomaly = score > 5
#     return {"is_anomaly": is_anomaly, "score": score}

# @app.post("/v1/events")
# async def ingest(request: Request, background_tasks: BackgroundTasks):
#     ev = await request.json()
#     event = {
#         "timestamp": ev.get("timestamp"),
#         "sensor_id": ev.get("sensor_id"),
#         "type": ev.get("type"),
#         "location": ev.get("location"),
#         "payload": ev.get("payload")
#     }
#     background_tasks.add_task(trigger_langgraph, event)
#     return {"status": "queued"}

# async def trigger_langgraph(event):
#     async with httpx.AsyncClient() as client:
#         await client.post(LANGGRAPH_RUN_ENDPOINT, json={"raw_event": event})

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8100)  # run this on 8100 to match your 8300 app
