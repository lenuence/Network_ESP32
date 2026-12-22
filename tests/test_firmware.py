"""Host regressions. Simulated hardware/sockets; no claims about real Wi-Fi."""
import errno
import importlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "firmware"))
clock = [0]
host_time = importlib.import_module("time")
micro_time = types.ModuleType("time")
micro_time.__dict__.update(host_time.__dict__)
micro_time.ticks_ms = lambda: clock[0]
micro_time.ticks_diff = lambda a, b: a - b
micro_time.ticks_add = lambda a, b: a + b
micro_time.sleep_ms = lambda ms: None


class Pin:
    OUT = 1

    def __init__(self, number, mode=None, value=0):
        self.state = value

    def value(self, state=None):
        if state is not None:
            self.state = state
        return self.state


machine = types.ModuleType("machine")
machine.Pin = Pin
machine.TouchPad = lambda pin: types.SimpleNamespace(read=lambda: 750)
network = types.ModuleType("network")

with patch.dict(sys.modules, time=micro_time, machine=machine, network=network):
    import hardware
    import access_control
    import wifi_ap
    import routes
    import http_server
    import main

if not hasattr(http_server.select, "POLLIN"):
    http_server.select = types.SimpleNamespace(POLLIN=1, POLLOUT=4)

MAC = "02:00:00:00:00:01"
RAW_MAC = bytes.fromhex(MAC.replace(":", ""))


class Socket:
    def __init__(self, incoming=(), write_limit=7):
        self.incoming = list(incoming)
        self.output = bytearray()
        self.limit = write_limit
        self.closed = False

    def recv(self, size):
        if not self.incoming:
            raise OSError(errno.EAGAIN)
        return self.incoming.pop(0)

    def send(self, data):
        size = min(self.limit, len(data))
        self.output.extend(data[:size])
        return size

    def close(self):
        self.closed = True


class FirmwareTests(unittest.TestCase):
    def setUp(self):
        clock[0] = 0
        hardware.set_led("off")
        hardware._counter = None
        access_control._allowed_macs = {MAC}
        wifi_ap._ap = types.SimpleNamespace(
            active=lambda: True,
            status=lambda name: [(RAW_MAC, "192.168.4.2")])

    def response(self, method="GET", path="/api/status", body=b"", ip="192.168.4.2"):
        return routes.handle(ip, method, path, body)

    def test_mac_validation_and_mapping(self):
        self.assertEqual(access_control.normalize_mac(RAW_MAC), MAC)
        self.assertEqual(access_control.normalize_mac(MAC.replace(":", "-").upper()), MAC)
        for invalid in [None, "bad", "gg:00:00:00:00:01", b"short"]:
            self.assertFalse(access_control.is_allowed(invalid))
        self.assertEqual(wifi_ap.resolve_mac("192.168.4.2"), MAC)
        self.assertIsNone(wifi_ap.resolve_mac(None))
        self.assertIsNone(wifi_ap.resolve_mac("192.168.4.99"))

    def test_ambiguous_ip_and_station_failure_denied(self):
        wifi_ap._ap.status = lambda name: [(RAW_MAC, "192.168.4.2"),
                                          (b"\x02\x00\x00\x00\x00\x02", "192.168.4.2")]
        self.assertIsNone(wifi_ap.resolve_mac("192.168.4.2"))
        self.assertEqual(self.response()[2][0], 403)
        def broken(name):
            raise OSError("station lookup")
        wifi_ap._ap.status = broken
        self.assertEqual(self.response()[2][0], 403)

    def test_allowlist_reload_fails_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "list.json"
            path.write_text(json.dumps([MAC]))
            self.assertEqual(access_control.reload_allowlist(str(path)), 1)
            for content in ['["bad"]', '{}', '[']:
                path.write_text(content)
                self.assertEqual(access_control.reload_allowlist(str(path)), 0)
                self.assertFalse(access_control.is_allowed(MAC))
            self.assertEqual(access_control.reload_allowlist(str(path) + ".missing"), 0)

    def test_status_clients_and_led(self):
        result = self.response()[2]
        self.assertEqual(json.loads(result[3]), {"led": "off", "touches": 0})
        clients = json.loads(self.response(path="/api/clients")[2][3])
        self.assertEqual(clients, [{"mac": MAC, "ip": "192.168.4.2", "allowed": True}])
        for state in ["on", "off"]:
            result = self.response("POST", "/api/led", json.dumps({"state": state}).encode())[2]
            self.assertEqual(result[0], 200)
            self.assertEqual(json.loads(result[3])["led"], state)
            self.assertEqual(hardware.led.value(), int(state == "on"))

    def test_bad_led_requests_and_unknown_routes(self):
        for body in [b'hello', b'[]', b'null', b'{}', b'{"state":"bad"}',
                     b'{"state":"on",}', b'{"state":true}', b'{"state":"on","x":1}']:
            with self.subTest(body=body):
                self.assertEqual(self.response("POST", "/api/led", body)[2][0], 400)
        self.assertEqual(self.response(path="/nothing")[2][0], 404)
        self.assertEqual(self.response(method="DELETE")[2][0], 404)

    def test_authorization_precedes_routes_and_assets(self):
        for ip in ["192.168.4.99", "192.168.4.2"]:
            access_control._allowed_macs = set()
            for path in ["/", "/app.js", "/api/status", "/api/clients", "/api/led", "/nothing"]:
                decision, mac, result = self.response("POST", path, b'bad', ip)
                self.assertEqual((decision, result[0]), ("DENY", 403))
                if ip == "192.168.4.2":
                    self.assertIn(MAC.encode(), result[3])

    def test_assets_and_response_lengths(self):
        with patch.object(routes.os, "stat", wraps=os.stat):
            # Firmware paths are relative to the device root.
            previous = os.getcwd()
            try:
                os.chdir(ROOT / "firmware")
                for path, (filename, mime) in routes.ASSETS.items():
                    result = self.response(path=path)[2]
                    self.assertEqual(result[:2], (200, mime))
                    with result[4] as stream:
                        self.assertEqual(len(stream.read()), result[2])
                self.assertEqual(self.response(path="/../README.md")[2][0], 404)
            finally:
                os.chdir(previous)

    def test_fragmented_request_and_query(self):
        req = http_server.Request()
        raw = b'POST /api/led?x=1 HTTP/1.1\r\nContent-Length: 14\r\n\r\n{"state":"on"}'
        for byte in raw[:-1]:
            self.assertFalse(req.feed(bytes([byte])))
        self.assertTrue(req.feed(raw[-1:]))
        self.assertEqual(req.path, "/api/led")
        self.assertEqual(req.buffer, b'{"state":"on"}')

    def test_malformed_framing_and_input_limits(self):
        for raw in [b'GET / HTTP/2.0\r\n\r\n',
                    b'POST / HTTP/1.1\r\nContent-Length: 1\r\nContent-Length: 1\r\n\r\n',
                    b'POST / HTTP/1.1\r\nContent-Length: 257\r\n\r\n',
                    b'POST / HTTP/1.1\r\nContent-Length: -1\r\n\r\n',
                    b'POST / HTTP/1.1\r\nTransfer-Encoding: chunked\r\n\r\n',
                    b'GET / HTTP/1.1\r\nX: a\nb\r\n\r\n',
                    b'GET / HTTP/1.1\r\nX: ' + b'a' * 2048]:
            with self.subTest(raw=raw[:90]):
                with self.assertRaises(ValueError):
                    http_server.Request().feed(raw)

    def test_partial_writes_stream_file_without_losing_bytes(self):
        sock = Socket()
        client = http_server.Client(sock, "192.168.4.2")
        payload = b'0123456789' * 200
        client.pending = memoryview(b'header')
        client.file = io.BytesIO(payload)
        for _ in range(1000):
            if client.write():
                break
        else:
            self.fail("file did not finish")
        self.assertEqual(sock.output, b'header' + payload)
        client.close()
        self.assertTrue(sock.closed)

    def test_interrupted_request_returns_bad_request(self):
        sock = Socket([b'GET /', b''])
        client = http_server.Client(sock, "192.168.4.2")
        client.read()
        client.read()
        self.assertIsNone(client.request)
        self.assertIn(b'400 Bad Request', bytes(client.pending))
        self.assertIn('path=/ status=400', client.log_line)

    def test_timeout_and_other_client_progress(self):
        class Poll:
            def poll(self, wait):
                return [(fast, http_server.select.POLLIN)] if fast in server.clients and server.clients[fast].request else []
            def modify(self, *args):
                pass
            def unregister(self, *args):
                pass
        server = http_server.Server.__new__(http_server.Server)
        server.listener = object()
        slow = Socket([b'GET /'])
        fast = Socket([b'GET /api/status HTTP/1.1\r\n\r\n'])
        server.clients = {s: http_server.Client(s, "192.168.4.2") for s in [slow, fast]}
        server.poll = Poll()
        server.clients[slow].read()
        server.step(0)
        self.assertIn(b'200 OK', bytes(server.clients[fast].pending))
        clock[0] = 2001
        server.step(0)
        self.assertIn(b'400 Bad Request', bytes(server.clients[slow].pending))
        clock[0] = 6000
        server.step(0)
        self.assertFalse(server.clients)
        self.assertTrue(slow.closed and fast.closed)

    def test_touch_hold_noise_release_and_next_press(self):
        counter = hardware.TouchCounter(750)
        for value, stamp in [(750, 0), (50, 100), (750, 110), (50, 200), (50, 300),
                             (50, 400), (50, 1000), (750, 1100), (750, 1200)]:
            counter.update(value, stamp)
        self.assertEqual(counter.count, 1)
        self.assertFalse(counter.pressed)
        counter.update(50, 1300)
        self.assertEqual(counter.update(50, 1400), 2)

    def test_startup_wires_config_calibration_ap_and_server(self):
        config = io.StringIO('{"ssid":"CN-Team12","password":"testpass123"}')
        ap = types.SimpleNamespace(ifconfig=lambda: ("192.168.4.1",))
        with patch("builtins.open", return_value=config), \
             patch.object(hardware, "calibrate_touch") as calibrate, \
             patch.object(wifi_ap, "start_ap", return_value=ap) as start, \
             patch.object(main, "Server") as server, \
             patch.object(main, "run") as run:
            main.main()
            calibrate.assert_called_once()
            start.assert_called_once_with("CN-Team12", "testpass123")
            server.assert_called_once_with("192.168.4.1", 80)
            run.assert_called_once_with(server.return_value)
            server.return_value.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
