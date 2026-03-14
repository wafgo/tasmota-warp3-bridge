#!/usr/bin/env bash
set -euo pipefail

WARP_HOST="192.168.0.100"
MQTT_HOST="192.168.0.141"
WARP_TOPIC_PREFIX="warp3/2hgV"
METER_SLOT="1"

echo "== Configure API meter in slot ${METER_SLOT} =="
curl -s "http://${WARP_HOST}/meters/${METER_SLOT}/config" \
  -d '[4,{"display_name":"Grid connection","location":4,"value_ids":[39,48,57,74]}]'
echo
echo

echo "== Verify meter config =="
curl -s "http://${WARP_HOST}/meters/${METER_SLOT}/config"
echo
curl -s "http://${WARP_HOST}/meters/${METER_SLOT}/value_ids"
echo
curl -s "http://${WARP_HOST}/meters/${METER_SLOT}/values"
echo
echo

echo "== Link legacy meter API to slot ${METER_SLOT} =="
curl -s "http://${WARP_HOST}/meters_legacy_api/config" \
  -d "{\"linked_meter_slot\":${METER_SLOT}}"
echo
curl -s "http://${WARP_HOST}/meters_legacy_api/config"
echo
echo

echo "== IMPORTANT =="
echo "Now reboot the WARP3 once so that meters/${METER_SLOT}/update gets registered."
echo "After the reboot, run the following test command:"
echo
echo "mosquitto_pub -h ${MQTT_HOST} -t '${WARP_TOPIC_PREFIX}/meters/${METER_SLOT}/update' -m '[86.38,2277.76,89.43,2453.59]'"
echo
echo "Then verify with:"
echo "curl -s http://${WARP_HOST}/meters/${METER_SLOT}/values ; echo"
echo
