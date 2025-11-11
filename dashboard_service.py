# dashboard_service.py
from fastapi import FastAPI,Request
from pydantic import BaseModel
import requests
from datetime import datetime
from fastapi.responses import HTMLResponse
from pymongo import MongoClient
from bson import ObjectId

app = FastAPI()

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["campus_security"]
alerts_collection = db["alerts"]

class IngestRequest(BaseModel):
    motion: float
    person: int
    suspicious: bool
    location: str


def clean_doc(doc):
    doc["_id"] = str(doc["_id"])
    return doc

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    with open("static/dashboard.html") as f:
        return HTMLResponse(f.read())

@app.get("/alerts")
def get_alerts():
    return list(alerts_collection.find({}, {"_id": 0}))

@app.post("/ingest")
def ingest_event(event: IngestRequest):
    try:
        r = requests.post("http://localhost:8100/predict", json=event.dict())
        r.raise_for_status()
        result = r.json()
    except Exception as e:
        return {"error": "Could not reach model service", "details": str(e)}

    if result.get("is_anomaly"):
        alert = {
            "type": "Anomaly",
            "severity": "High" if event.suspicious else "Medium",
            "location": event.location,
            "timestamp": datetime.utcnow().isoformat(),
            "score": result.get("score")
        }
        alerts_collection.insert_one(alert)  # store permanently
        return {"message": "Anomaly detected", "alert": alert}

    return {"message": "No anomaly", "anomaly": result}

    # except Exception as e:
    #         import traceback
    #         traceback.print_exc()
    #         return JSONResponse(status_code=500, content={"error": str(e)})



@app.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str):
    alerts_collection.update_one({"_id": ObjectId(alert_id)}, {"$set": {"status": "resolved"}})
    return {"message": f"Alert {alert_id} resolved"}

@app.post("/alerts/{alert_id}/assign")
async def assign_alert(alert_id: str, request: Request):
    body = await request.json()
    assignee = body.get("assignee", "unknown")
    alerts_collection.update_one({"_id": ObjectId(alert_id)}, {"$set": {"assigned_to": assignee}})
    return {"message": f"Alert {alert_id} assigned to {assignee}"}













# from fastapi import FastAPI, Request
# from fastapi.responses import HTMLResponse, JSONResponse
# from fastapi.staticfiles import StaticFiles
# from pymongo import MongoClient
# from pydantic import BaseModel
# import datetime
# import httpx
# import requests
# import uuid, time
# from fastapi import Body

# app = FastAPI()

# # MongoDB setup
# client = MongoClient("mongodb://localhost:27017/")
# db = client["campus_security"]
# alerts_collection = db["alerts"]

# # Serve static frontend (html, css, js)
# app.mount("/static", StaticFiles(directory="static"), name="static")


# class Features(BaseModel):
#     motion: int
#     person: int
#     suspicious: bool


# class PredictRequest(BaseModel):
#     features: Features


# class Alert(BaseModel):
#     type: str
#     severity: str
#     location: str


# @app.get("/", response_class=HTMLResponse)
# async def serve_dashboard():
#     with open("static/dashboard.html") as f:
#         return HTMLResponse(f.read())


# @app.get("/alerts")
# async def get_alerts():
#     alerts = list(alerts_collection.find({}, {"_id": 0}))
#     return {"alerts": alerts}


# @app.post("/alerts")
# async def create_alert(alert: Alert):
#     alert_doc = {
#         "type": alert.type,
#         "severity": alert.severity,
#         "location": alert.location,
#         "timestamp": datetime.datetime.utcnow(),
#         "status": "new"
#     }
#     alerts_collection.insert_one(alert_doc)
#     return {"message": "Alert created", "alert": alert_doc}


# # @app.post("/predict")
# # async def predict_and_log(request: PredictRequest):
# #     async with httpx.AsyncClient() as client:
# #         resp = await client.post("http://localhost:8100/predict", json=request.dict())
# #         result = resp.json()

# #     if result.get("is_anomaly", False):
# #         alert_doc = {
# #             "type": "Anomaly",
# #             "severity": "High" if request.features.suspicious else "Medium",
# #             "location": "Unknown",  # you can adjust based on your event
# #             "timestamp": datetime.datetime.utcnow(),
# #             "status": "new"
# #         }
# #         alerts_collection.insert_one(alert_doc)
# #         return {"anomaly": True, "alert": alert_doc, "score": result["score"]}

# #     return {"anomaly": False, "score": result["score"]}

# @app.post("/ingest")
# async def ingest_event(request: Request):
#     try:
#         body = await request.json()
#         motion = body.get("motion", 0)
#         person = body.get("person", 0)
#         suspicious = body.get("suspicious", False)
#         location = body.get("location", "Unknown")

#         # Call prediction service
#         async with httpx.AsyncClient() as client_http:
#             resp = await client_http.post(
#                 "http://localhost:8100/predict",
#                 json={"features": {"motion": motion, "person": person, "suspicious": suspicious}}
#             )
#             anomaly_result = resp.json()

#         # Insert into MongoDB only if anomaly
#         if anomaly_result.get("is_anomaly", False):
#             alert_doc = {
#             "incident_id": str(uuid.uuid4()),
#             "timestamp": time.time(),
#             "location": {
#                 "building": location.split()[0] if " " in location else location,
#                 "zone": location
#             },
#             "sensors": [
#                 {
#                     "sensor_id": "motion_1",
#                     "payload": {
#                         "motion_count": motion,
#                         "person_count": person,
#                         "suspicious_flag": suspicious,
#                         "loc": {
#                             "building": location.split()[0] if " " in location else location,
#                             "zone": location
#                         }
#                     }
#                 }
#             ],
#             "fused_features": {
#                 "motion_count": motion,
#                 "person_count": person,
#                 "suspicious_flag": suspicious,
#                 "loc": {
#                     "building": location.split()[0] if " " in location else location,
#                     "zone": location
#                 }
#             },
#             "anomaly": anomaly_result,
#             "status": "new",
#             "assigned_to": None,
#             "audit": [
#                 {"ts": time.time(), "action": "created", "by": "system"}
#             ]
#         }

#             alerts_collection.insert_one(alert_doc)
#             return {"message": "Anomaly detected, alert created", "alert": alert_doc}

#         return {"message": "No anomaly", "anomaly": anomaly_result}

#     except Exception as e:
#         import traceback
#         traceback.print_exc()
#         return JSONResponse(status_code=500, content={"error": str(e)})


# **************************************************
# from fastapi import FastAPI
# from fastapi.responses import FileResponse
# from fastapi.staticfiles import StaticFiles
# from motor.motor_asyncio import AsyncIOMotorClient
# import os

# app = FastAPI()

# # ================================
# # MongoDB Connection
# # ================================
# MONGO_URI = "mongodb://localhost:27017"
# client = AsyncIOMotorClient(MONGO_URI)
# db = client["campus_security"]            # your DB name
# alerts_collection = db["incidents"]    # your collection name

# # ================================
# # Serve static files (CSS + JS)
# # ================================
# app.mount("/static", StaticFiles(directory="static"), name="static")

# # ================================
# # Serve HTML dashboard
# # ================================
# @app.get("/")
# async def dashboard():
#     return FileResponse(os.path.join("static", "dashboard.html"))

# # ================================
# # Alerts endpoint (dynamic from MongoDB)
# # ================================
# @app.get("/alerts")
# async def get_alerts():
#     alerts = []
#     async for doc in alerts_collection.find().sort("timestamp", -1):  # newest first
#         doc["_id"] = str(doc["_id"])  # convert ObjectId to string for JSON
#         alerts.append(doc)
#     return {"alerts": alerts}

# *************************************************************************


















# from fastapi import FastAPI
# from pymongo import MongoClient
# from bson import ObjectId
# import uvicorn

# app = FastAPI()

# # MongoDB connection
# client = MongoClient("mongodb://localhost:27017/")
# db = client["campus_security"]
# incidents = db["incidents"]

# @app.get("/")
# def home():
#     return {"message": "Campus Security Dashboard Running"}

# @app.get("/alerts")
# def get_alerts():
#     data = []
#     for doc in incidents.find().sort("timestamp", -1):
#         doc["_id"] = str(doc["_id"])
#         data.append(doc)
#     return {"alerts": data}

# @app.get("/alerts/{incident_id}")
# def get_alert(incident_id: str):
#     doc = incidents.find_one({"incident_id": incident_id})
#     if doc:
#         doc["_id"] = str(doc["_id"])
#         return doc
#     return {"error": "Incident not found"}

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8300)
