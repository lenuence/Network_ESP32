"""HTTP decisions. All paths, including errors and files, pass through handle()."""
import json
import os
import hardware
import wifi_ap
import access_control

HTML = "text/html; charset=utf-8"
JSON = "application/json"
ASSETS = {
    "/": ("www/index.html", HTML),
    "/index.html": ("www/index.html", HTML),
    "/style.css": ("www/style.css", "text/css; charset=utf-8"),
    "/app.js": ("www/app.js", "text/javascript; charset=utf-8"),
    "/latency.html": ("www/latency.html", HTML),
}


def reply(status, content_type, data):
    # Responses carry length and either bytes or an open file, never both.
    return status, content_type, len(data), data, None


def error(status):
    return reply(status, JSON, ('{"error":%d}' % status).encode())


def as_json(value):
    return reply(200, JSON, json.dumps(value).encode())


def forbidden(mac):
    # normalize_mac produces only hexadecimal digits and colons.
    identity = ("Your Wi-Fi MAC: <strong>%s</strong>" % mac if mac else
                "Your MAC could not be resolved. Reconnect to Wi-Fi and retry.")
    page = ('<!doctype html><meta name="viewport" content="width=device-width">'
            '<title>403 Forbidden</title><h1>403 Forbidden</h1><p>%s</p>'
            '<p>Ask the team to register this device, then reload.</p>' % identity)
    return reply(403, HTML, page.encode())


def led_state(body):
    # Some MicroPython JSON decoders accept trailing commas. Check the
    # one-field string grammar too, including whitespace and Unicode escapes.
    # All permitted literal characters are ASCII. Reject invalid UTF-8 even
    # on builds that do not validate bytes during decode().
    for c in body:
        if c > 127:
            return None
    text = body.decode().strip(" \r\n\t")
    if len(text) < 2 or text[0] != "{" or text[-1] != "}":
        return None
    pair = text[1:-1].split(":", 2)
    if len(pair) != 2:
        return None
    for token in pair:
        token = token.strip(" \r\n\t")
        if len(token) < 2 or token[0] != '"' or token[-1] != '"':
            return None
        # The only escape that can produce letters in state/on/off is \uXXXX.
        i = 1
        while i < len(token) - 1:
            if token[i] == "\\":
                if token[i+1:i+4] != "u00" or i + 6 >= len(token):
                    return None
                for c in token[i+4:i+6]:
                    if c not in "0123456789abcdefABCDEF":
                        return None
                i += 6
            elif "a" <= token[i] <= "z":
                i += 1
            else:
                return None
    state = json.loads(text).get("state")
    if state in ("on", "off"):
        return state
    return None


def dispatch(method, path, body):
    if method == "GET":
        if path == "/api/status":
            return as_json({"led": hardware.get_led_state(),
                            "touches": hardware.get_touch_count()})
        if path == "/api/clients":
            return as_json(wifi_ap.get_clients())
        if path in ASSETS:
            filename, mime = ASSETS[path]  # Never open a client-supplied path.
            try:
                size = os.stat(filename)[6]
                return 200, mime, size, None, open(filename, "rb")
            except OSError:
                return error(404)
    if method == "POST" and path == "/api/led":
        try:
            state = led_state(body)
        except ValueError:
            state = None
        if state is None:
            return error(400)
        hardware.set_led(state)
        return as_json({"led": hardware.get_led_state()})
    return error(404)


def handle(ip, method, path, body, bad_request=False):
    mac = None
    try:
        mac = access_control.normalize_mac(wifi_ap.resolve_mac(ip))
        allowed = mac is not None and access_control.is_allowed(mac)
    except Exception:
        allowed = False  # A station lookup failure must never grant access.
    if not allowed:
        return "DENY", mac, forbidden(mac)
    try:
        result = error(400) if bad_request else dispatch(method, path, body)
    except Exception as exc:
        print("Route failure:", exc)
        result = error(500)
    return "ALLOW", mac, result

