#!/usr/bin/env python3
import json
import time
import paho.mqtt.client as mqtt

BROKER = "192.168.0.141"
TASMOTA_TOPIC = "tele/tasmota_385B38/SENSOR"
WARP_UPDATE_TOPIC = "warp3/2hgV/meters/1/update"

state = {
    "power": None,
    "power_L1": None,
    "power_L2": None,
    "power_L3": None,
}

last_publish = 0.0

def maybe_publish(client: mqtt.Client) -> None:
    global last_publish

    if all(state[k] is not None for k in ("power_L1", "power_L2", "power_L3", "power")):
        payload = json.dumps([
            state["power_L1"],
            state["power_L2"],
            state["power_L3"],
            state["power"],
        ])
        now = time.time()

        # Optional: throttle a bit
        if now - last_publish >= 0.5:
            client.publish(WARP_UPDATE_TOPIC, payload, qos=0, retain=False)
            last_publish = now

def on_connect(client: mqtt.Client, userdata, flags, reason_code, properties=None) -> None:
    client.subscribe(TASMOTA_TOPIC)

def on_message(client: mqtt.Client, userdata, msg: mqtt.MQTTMessage) -> None:
    try:
        payload = json.loads(msg.payload.decode("utf-8"))
    except Exception:
        return

    grid = payload.get("grid")
    if not isinstance(grid, dict):
        return

    changed = False
    for key in ("power", "power_L1", "power_L2", "power_L3"):
        if key in grid:
            try:
                state[key] = float(grid[key])
                changed = True
            except (TypeError, ValueError):
                pass

    if changed:
        maybe_publish(client)

def main() -> None:
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, 1883, 60)
    client.loop_forever()

if __name__ == "__main__":
    main()
