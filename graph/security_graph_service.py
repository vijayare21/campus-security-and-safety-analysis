# security_graph_service.py
from langgraph.graph import StateGraph, END
from pymongo import MongoClient
import uuid, time, requests

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["campus_security"]
incidents = db["alerts"]

# ----- Nodes -----
def ingest_node(state: dict) -> dict:
    return {"sensor_data": state.get("sensor_data", {})}

def fusion_node(state: dict) -> dict:
    sensor = state["sensor_data"]
    return {"fused_data": {
        "sensor_id": sensor.get("id", "unknown"),
        "motion_count": sensor.get("motion", 0),
        "person_count": sensor.get("person", 0),
        "suspicious_flag": sensor.get("suspicious", False),
        "loc": {"building": "A", "zone": "GateA"}
    }}

def anomaly_node(state: dict) -> dict:
    fused = state["fused_data"]
    resp = requests.post("http://localhost:8100/predict", json={"features": fused})
    result = resp.json()
    # ✅ keep fused_data so notify_node can use it
    return {
        "fused_data": fused,
        "anomaly": result
    }

def notify_node(state: dict) -> dict:
    an = state["anomaly"]
    fused = state["fused_data"]

    if an.get("is_anomaly"):
        doc = {
            "incident_id": str(uuid.uuid4()),
            "timestamp": time.time(),
            "location": fused["loc"],
            "sensors": [{"sensor_id": fused["sensor_id"], "payload": fused}],
            "fused_features": fused,
            "anomaly": an,
            "status": "open",
            "assigned_to": None,
            "audit": [
                {"ts": time.time(), "action": "created", "by": "system"}
            ]
        }
        incidents.insert_one(doc)
        print("🚨 Incident saved:", doc["incident_id"])
        return {"alert": {"message": "ALERT", "severity": "high"}}

    return {"alert": {"message": "no_alert"}}

# ----- Graph -----
graph = StateGraph(dict)
graph.add_node("ingest", ingest_node)
graph.add_node("fusion", fusion_node)
graph.add_node("anomaly", anomaly_node)
graph.add_node("notify", notify_node)

graph.add_edge("ingest", "fusion")
graph.add_edge("fusion", "anomaly")
graph.add_edge("anomaly", "notify")
graph.add_edge("notify", END)

graph.set_entry_point("ingest")
app = graph.compile()

if __name__ == "__main__":
    test_input = {"sensor_data": {"id": "motion_1", "motion": 5, "person": 0, "suspicious": False}}
    result = app.invoke(test_input)
    print("Final result:", result)





# from typing import TypedDict
# from langgraph.graph import StateGraph, END
# from pymongo import MongoClient
# import uuid, time
# import httpx, asyncio

# ANOMALY_URL = "http://localhost:8100/predict"  # anomaly service

# class State(TypedDict, total=False):
#     raw_event: dict
#     fused_data: dict
#     anomaly: dict
#     enriched: dict
#     alert: dict

# def ingest_node(state: State) -> State:
#     print("Ingest node:", state.get("raw_event"))
#     return {"raw_event": state["raw_event"]}

# def fusion_node(state: State) -> State:
#     evt = state["raw_event"]
#     # Very simple fusion: add derived features
#     fused = {
#         "sensor_id": evt["sensor_id"],
#         "type": evt["type"],
#         "loc": evt["location"],
#         "motion_count": evt.get("payload", {}).get("count", 0),
#         "person_count": evt.get("payload", {}).get("person_count", 0),
#         "suspicious_flag": evt.get("payload", {}).get("suspicious", False),
#     }
#     print("Fused:", fused)
#     return {"fused_data": fused}

# async def anomaly_node(state: State) -> State:
#     fused = state["fused_data"]
#     async with httpx.AsyncClient(timeout=5) as client:
#         resp = await client.post(ANOMALY_URL, json={"features": fused})
#         res = resp.json()
#     print("Anomaly service:", res)
#     return {"anomaly": res}

# def enrich_node(state: State) -> State:
#     # Simple enrichment: query DB for recent access logs (mock)
#     # here we will just add static context
#     ctx = {"recent_access_violations": 0, "last_incident_hours": 48}
#     return {"enriched": ctx}
# client = MongoClient("mongodb://localhost:27017/")
# db = client["campus_security"]
# incidents = db["incidents"]

# def notify_node(state: dict) -> dict:
#     an = state["anomaly"]
#     fused = state["fused_data"]

#     if an.get("is_anomaly"):
#         # build alert object
#         alert = {
#             "message": f"ALERT at {fused['loc']} score={an['score']}",
#             "severity": "high" if an['score'] < 0.0 else "medium"
#         }

#         # incident document
#         doc = {
#             "incident_id": str(uuid.uuid4()),
#             "timestamp": time.time(),
#             "location": fused["loc"],
#             "sensors": [{"sensor_id": fused["sensor_id"], "payload": fused}],
#             "fused_features": fused,
#             "anomaly": an,
#             "status": "open",
#             "assigned_to": None,
#             "audit": [
#                 {"ts": time.time(), "action": "created", "by": "system"}
#             ]
#         }

#         # save to MongoDB
#         incidents.insert_one(doc)
#         print("Notifier -> saved incident:", doc["incident_id"])
#         return {"alert": alert}

#     # if no anomaly
#     return {"alert": {"message": "no_alert"}}
# # def notify_node(state: State) -> State:
# #     an = state["anomaly"]
# #     if an.get("is_anomaly"):
# #         alert = {
# #             "message": f"ALERT at {state['fused_data']['loc']} score={an['score']}",
# #             "severity": "high" if an['score'] < 0.0 else "medium"
# #         }
# #         print("Notifier ->", alert)
# #         # call notifier here (slack/email/mock)
# #         return {"alert": alert}
# #     return {"alert": {"message":"no_alert"}}

# # Build graph
# graph = StateGraph(State)
# graph.add_node("ingest", ingest_node)
# graph.add_node("fusion", fusion_node)
# graph.add_node("anomaly", anomaly_node)
# graph.add_node("enrich", enrich_node)
# graph.add_node("notify", notify_node)

# graph.set_entry_point("ingest")
# graph.add_edge("ingest", "fusion")
# graph.add_edge("fusion", "anomaly")
# graph.add_edge("anomaly", "enrich")
# graph.add_edge("enrich", "notify")
# graph.add_edge("notify", END)

# app = graph.compile()

# # Example direct run (for local tests)
# if __name__ == "__main__":
#     import asyncio
#     event = {"raw_event": {"timestamp": 0, "sensor_id":"motion_1", "type":"motion", "location":{"building":"A","zone":"GateA"}, "payload":{"count":2}}}
#     print(asyncio.run(app.invoke_async(event)))
