"""Copy to the ESP32 root as main.py for automatic startup."""
import json
from time import ticks_ms, ticks_diff, ticks_add
import hardware
import wifi_ap
from http_server import Server

SAMPLE_MS = 100


def run(server):
    due = ticks_ms()
    while True:
        now = ticks_ms()
        if ticks_diff(now, due) >= 0:
            hardware.update_touch()
            due = ticks_add(due, SAMPLE_MS)
            if ticks_diff(now, due) >= 0:
                # After a long pause, never fake missed samples in a burst.
                due = ticks_add(now, SAMPLE_MS)
        wait = max(0, ticks_diff(due, ticks_ms()))
        server.step(min(wait, 20))


def main():
    # Keep team credentials on the device, outside version control.
    with open("ap_config.json") as config_file:
        config = json.load(config_file)
    print("Keep GPIO 4 untouched during calibration")
    hardware.calibrate_touch()
    ap = wifi_ap.start_ap(config["ssid"], config["password"])
    host = ap.ifconfig()[0]
    server = Server(host, 80)
    print("Dashboard: http://%s/" % host)
    try:
        run(server)
    finally:
        server.close()


if __name__ == "__main__":
    main()

