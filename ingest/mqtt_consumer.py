import paho.mqtt.client as mqtt
import requests, json
FASTAPI_URL = "http://localhost:8000/v1/events"

def on_connect(client, userdata, flags, rc):
    client.subscribe("campus/events")

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload)
    requests.post(FASTAPI_URL, json=payload, timeout=2)

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883)
client.loop_forever()
