# sensor_publisher.py
import paho.mqtt.client as mqtt
import json, time, random
BROKER="localhost"
TOPIC="campus/events"

client = mqtt.Client()
client.connect(BROKER, 1883, 60)

def make_event(sensor_type):
    base = {
      "timestamp": time.time(),
      "sensor_id": f"{sensor_type}_{random.randint(1,5)}",
      "type": sensor_type,
      "location": {"building":"A","zone":random.choice(["GateA","GateB","Lobby","Parking"])},
    }
    if sensor_type == "motion":
        base["payload"] = {"motion": random.choice([True, False]), "count": random.randint(0,5)}
    if sensor_type == "access":
        base["payload"] = {"card_id": f"card{random.randint(1000,9999)}", "action": random.choice(["enter","exit"])}
    if sensor_type == "camera":
        base["payload"] = {"person_count": random.randint(0,3), "suspicious": random.random() < 0.05}
    return base

while True:
    evt = make_event(random.choice(["motion","access","camera"]))
    client.publish(TOPIC, json.dumps(evt))
    print("Published", evt)
    time.sleep(1)
