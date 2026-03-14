# Tasmota → WARP3 Bridge

MQTT bridge that forwards power meter readings from a **Tasmota** smart meter to a **TinkerForge WARP3** wallbox — enabling the WARP3 to use grid power data for surplus/PV charging.

## How It Works

```
Tasmota Smart Meter ──MQTT──▶ wbridge.py ──MQTT──▶ WARP3 Charger
  (tele/.../SENSOR)              │              (warp3/.../meters/1/update)
                                 │
                            extracts power,
                            power_L1/L2/L3
```

The bridge subscribes to the Tasmota `SENSOR` topic, extracts grid power values (`power`, `power_L1`, `power_L2`, `power_L3`), and publishes them as a JSON array to the WARP3 API meter update topic. A 500 ms throttle prevents excessive updates.

## Prerequisites

- Python 3 with `paho-mqtt`
- An MQTT broker (e.g. Mosquitto) reachable by both Tasmota and WARP3
- A Tasmota device publishing smart meter data
- A WARP3 charger with API meter slot configured

## Setup

### 1. Configure the WARP3 API Meter

Run the setup script to create an API meter in slot 1 on the WARP3:

```bash
bash setup.sh
```

This configures the meter with value IDs for `power_L1`, `power_L2`, `power_L3`, and total `power`. **Reboot the WARP3 after running the script** so the MQTT update topic gets registered.

### 2. Install Dependencies

```bash
pip install paho-mqtt
```

### 3. Configure

Edit the constants at the top of `wbridge.py`:

| Variable | Description | Default |
|---|---|---|
| `BROKER` | MQTT broker address | `192.168.0.141` |
| `TASMOTA_TOPIC` | Tasmota SENSOR topic | `tele/tasmota_385B38/SENSOR` |
| `WARP_UPDATE_TOPIC` | WARP3 meter update topic | `warp3/2hgV/meters/1/update` |

### 4. Run

```bash
python3 wbridge.py
```

### 5. Install as systemd Service (optional)

```bash
sudo cp warp3-bridge.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now warp3-bridge
```

> **Note:** The service file expects the script at `/home/root/warp3-bridge/wbridge.py`. Adjust `WorkingDirectory` and `ExecStart` in the service file if your path differs.

## Verify

After setup, test with:

```bash
# Publish a test reading
mosquitto_pub -h 192.168.0.141 -t 'warp3/2hgV/meters/1/update' -m '[86.38,2277.76,89.43,2453.59]'

# Check if the WARP3 received it
curl -s http://192.168.0.100/meters/1/values
```

## License

MIT
