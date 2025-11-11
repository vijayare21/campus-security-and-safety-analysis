# backend_api.py
from fastapi import FastAPI
from pydantic import BaseModel
from graph.security_graph_service import app as graph_app
import uvicorn

# Input schema
class SensorInput(BaseModel):
    id: str
    motion: int
    person: int
    suspicious: bool

api = FastAPI()

@api.post("/process")
def process_event(event: SensorInput):
    # Call the LangGraph pipeline
    result = graph_app.invoke({"sensor_data": event.dict()})
    return result

if __name__ == "__main__":
    uvicorn.run(api, host="0.0.0.0", port=8200)
