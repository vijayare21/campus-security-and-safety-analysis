from typing import TypedDict
from langgraph.graph import StateGraph, END

# --- Define the shared state between nodes ---
class State(TypedDict):
    sensor_data: str
    fused_data: str
    anomaly: bool
    alert: str

# --- Node 1: Sensor Input ---
def sensor_input(state: State) -> State:
    print("📡 Collecting sensor data...")
    # Simulate motion sensor, camera feed, etc.
    return {"sensor_data": "motion detected at Gate A"}

# --- Node 2: Data Fusion ---
def data_fusion(state: State) -> State:
    print("🔗 Fusing sensor data...")
    fused = f"Fused Data: [{state['sensor_data']}]"
    return {"fused_data": fused}

# --- Node 3: Anomaly Detection ---
def anomaly_detection(state: State) -> State:
    print("🧠 Running anomaly detection...")
    # Very simple rule: if motion is detected, flag anomaly
    anomaly = "motion" in state.get("fused_data", "").lower()
    return {"anomaly": anomaly}

# --- Node 4: Alert ---
def alert_node(state: State) -> State:
    print("🚨 Generating alert...")
    if state["anomaly"]:
        msg = "ALERT: Suspicious motion detected! 🚔"
    else:
        msg = "All safe ✅"
    print(msg)
    return {"alert": msg}

# --- Build Graph ---
graph = StateGraph(State)
graph.add_node("sensor", sensor_input)
graph.add_node("fusion", data_fusion)
graph.add_node("detect", anomaly_detection)
graph.add_node("alert", alert_node)

# Define flow: sensor → fusion → detect → alert → END
graph.set_entry_point("sensor")
graph.add_edge("sensor", "fusion")
graph.add_edge("fusion", "detect")
graph.add_edge("detect", "alert")
graph.add_edge("alert", END)

# Compile graph
app = graph.compile()

if __name__ == "__main__":
    # Start with empty state
    result = app.invoke({})
    print("\n✅ Final State:", result)
