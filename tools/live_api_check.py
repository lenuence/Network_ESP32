"""Laptop-to-ESP32 checks; not phone latency or physical-touch measurements."""
import concurrent.futures
from datetime import datetime, timezone
import http.client
import json
from pathlib import Path
import socket
import time

HOST = "192.168.4.1"
ROOT = Path(__file__).resolve().parents[1]


def request(method, path, body=None):
    conn = http.client.HTTPConnection(HOST, timeout=5)
    try:
        conn.request(method, path, body=body,
                     headers={"Content-Type": "application/json"} if body is not None else {})
        response = conn.getresponse()
        data = response.read()
        return response.status, dict(response.getheaders()), data
    finally:
        conn.close()


def raw_request(parts, pause=0.03):
    with socket.create_connection((HOST, 80), timeout=5) as conn:
        for part in parts:
            conn.sendall(part)
            time.sleep(pause)
        data = b""
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                return data
            data += chunk


def run():
    rows = []
    def check(name, test):
        try:
            detail = test()
            rows.append({"test": name, "result": "pass", "detail": detail})
        except Exception as exc:
            rows.append({"test": name, "result": "fail", "detail": str(exc)})
        print(name + ": " + rows[-1]["result"], flush=True)

    def status():
        code, headers, body = request("GET", "/api/status")
        assert code == 200, "status HTTP " + str(code)
        data = json.loads(body)
        assert data["led"] in ("on", "off") and type(data["touches"]) is int
        assert data["touches"] >= 0
        assert int(headers["Content-Length"]) == len(body)
        return data

    initial = status()
    def led(state):
        code, _, body = request("POST", "/api/led", json.dumps({"state": state}))
        assert code == 200 and json.loads(body)["led"] == state
        assert status()["led"] == state
        return "API state confirmed; physical LED not observed by this script"

    def clients():
        code, _, body = request("GET", "/api/clients")
        assert code == 200
        data = json.loads(body)
        assert isinstance(data, list)
        for client in data:
            assert isinstance(client["mac"], str) and isinstance(client["ip"], str)
            assert type(client["allowed"]) is bool
        return {"connected": len(data), "allowed": sum(c["allowed"] for c in data)}

    def expect(method, path, body, expected):
        code, _, _ = request(method, path, body)
        assert code == expected, "expected %s, got %s" % (expected, code)
        return "HTTP " + str(code)

    def asset(path, expected_type):
        code, headers, body = request("GET", path)
        assert code == 200 and expected_type in headers["Content-Type"]
        assert len(body) == int(headers["Content-Length"]) and body
        return {"bytes": len(body)}

    def fragmented():
        reply = raw_request([b'POST /api/led HTTP/1.1\r\nCont',
                             b'ent-Length: 15\r\n\r\n{"sta', b'te":"off"}'])
        assert reply.startswith(b'HTTP/1.1 200 '), reply[:80]
        assert json.loads(reply.split(b'\r\n\r\n', 1)[1])["led"] == "off"
        return "fragmented headers/body accepted"

    def malformed():
        for raw in [b'POST /api/led HTTP/1.1\r\nContent-Length: 1\r\nContent-Length: 1\r\n\r\nx',
                    b'POST /api/led HTTP/1.1\r\nContent-Length: 257\r\n\r\n',
                    b'POST /api/led HTTP/1.1\r\nTransfer-Encoding: chunked\r\n\r\n']:
            reply = raw_request([raw])
            assert reply.startswith(b'HTTP/1.1 400 '), reply[:80]
        return "duplicate length, oversized body and chunked framing rejected"

    def disconnect():
        with socket.create_connection((HOST, 80), timeout=5) as conn:
            conn.sendall(b'GET /')
            time.sleep(.1)
        time.sleep(.2)
        return status()

    def timeout():
        with socket.create_connection((HOST, 80), timeout=5) as conn:
            conn.sendall(b'GET /api/status HTTP/1.1\r\n')
            status()  # A stalled connection must not block a different client.
            data = conn.recv(4096)
            assert data.startswith(b'HTTP/1.1 400 '), data[:80]
        return status()

    def concurrent_clients():
        # Three simultaneous TCP clients on one laptop, not three Wi-Fi stations.
        def worker(n):
            for _ in range(5):
                status()
            return True
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            assert all(pool.map(worker, range(3)))
        return "15 status replies across three laptop worker connections"

    try:
        check("status_json", status)
        check("client_list", clients)
        check("led_on", lambda: led("on"))
        check("led_off", lambda: led("off"))
        for path, mime in [("/", "text/html"), ("/style.css", "text/css"),
                           ("/app.js", "javascript"), ("/latency.html", "text/html")]:
            check("asset " + path, lambda p=path, m=mime: asset(p, m))
        for name, body in [("non_json", "hello"), ("invalid_state", '{"state":"invalid"}'),
                           ("missing_state", "{}"), ("null_body", "null")]:
            check(name, lambda b=body: expect("POST", "/api/led", b, 400))
        check("unknown_path", lambda: expect("GET", "/nothing-here", None, 404))
        check("unsupported_method", lambda: expect("DELETE", "/api/status", None, 404))
        check("fragmented_request", fragmented)
        check("bad_framing", malformed)
        check("disconnect_recovery", disconnect)
        check("stalled_client_timeout", timeout)
        check("concurrent_laptop_connections", concurrent_clients)
    finally:
        check("restore_led_state", lambda: led(initial["led"]))
        report = {"run_utc": datetime.now(timezone.utc).isoformat(),
                  "scope": "Actual ESP32 HTTP/TCP from one laptop; not phone performance or physical observation",
                  "checks": rows}
        target = ROOT / "results/live-api.json"
        target.write_text(json.dumps(report, indent=2) + "\n")
        print("Saved " + str(target), flush=True)
    return all(row["result"] == "pass" for row in rows)


if __name__ == "__main__":
    raise SystemExit(0 if run() else 1)
