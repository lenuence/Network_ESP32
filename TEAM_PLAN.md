# ESP32 Controller: Team Work Plan

Assign a name to each section before starting. Each member writes, tests, documents, and commits their own work. All three members participate in integration and understand the complete system for the oral defense.

| Member | Section | Main files |
| --- | --- | --- |
| 1: name to be assigned | Hardware and dashboard | `firmware/hardware.py`, `firmware/www/index.html`, `firmware/www/style.css`, `firmware/www/app.js` |
| 2: name to be assigned | Wi-Fi and access control | `firmware/wifi_ap.py`, `firmware/access_control.py` |
| 3: name to be assigned | TCP server and HTTP API | `firmware/http_server.py`, `firmware/routes.py`, `firmware/main.py` |

## Section 1: Hardware and dashboard

- Implement LED control and maintain its logical on/off state.
- Calibrate the touch input and increment the counter once per touch, including when a finger remains held on the wire.
- Make touch sampling a short operation that returns promptly so networking continues to run.
- Build the mobile HTML/CSS/JavaScript dashboard, stored on and served by the ESP32.
- Add Power ON/OFF buttons, LED state, touch count, connected-device table, and visible connection errors.
- Poll the API without accumulating overlapping requests; show changes on both phones within two seconds.
- Measure touch-to-display delay at least ten times, report the average, and compare it with the polling interval.
- Document hardware connections, calibration, dashboard behavior, and test results.

Touch testing is paused until a jumper wire is available. Dashboard development can use temporary sample data, which must be replaced with real data before final testing.

## Section 2: Wi-Fi and access control 
- My scope: implement/verify Wi-Fi connection flow plus access control rules. 
- Test: connect to project Wi-Fi and note required permissions.
- Create the WPA2 access point named `CN-TeamNN`, replacing NN with the team number.
- Verify that the ESP32 is reachable at `192.168.4.1` and that DHCP assigns client addresses.
- Support two phones and a laptop together, with capacity for the TA's phone during registration.
- Read current connected-device MAC/IP information and resolve a requesting client's IP to its MAC.
- Normalize MAC addresses and implement the allow-list; deny requests whose MAC cannot be resolved.
- Provide a reliable procedure to register a new device during the demonstration.
- Test reconnection and stable/private MAC settings on the team devices.
- Document Wi-Fi, WPA2, IP, DHCP, access-control behavior, and at least three limitations of MAC-based identification.

Unregistered devices must be able to join the Wi-Fi network so they can receive the HTTP 403 registration page. Member 2 supplies authorization decisions; Member 3 enforces them for pages and API requests.

## Section 3: TCP server and HTTP API

- Write the TCP server on port 80 using MicroPython's socket module.
- Parse HTTP requests across multiple reads, including Content-Length and request bodies.
- Bound input sizes and waiting time; handle partial writes, incomplete requests, and disconnects without stopping the server.
- Keep hardware sampling responsive while two phones and a laptop use the server.
- Serve the dashboard assets with appropriate content types.
- Enforce authorization before every page, asset, or API response.
- Return a 403 page showing the requesting device's own MAC when known; deny unresolved clients too.
- Log ALLOW or DENY, client IP, MAC, request path, and response status for each request.
- Coordinate startup and the main loop in `main.py`.
- Measure status-request latency from a phone at least ten times at 1 metre and ten times at the far end of the room; report averages and compare them.
- Document TCP handling, HTTP parsing, routes, errors, and measurements.

### Required HTTP contract

| Request | Successful response |
| --- | --- |
| `GET /api/status` | 200 JSON with `led` (`"on"` or `"off"`) and integer `touches` |
| `POST /api/led` with `{"state":"on"}` or `{"state":"off"}` | 200 JSON with the resulting `led` state |
| `GET /api/clients` | 200 JSON array of connected devices, each with `mac`, `ip`, and boolean `allowed` |

Return 400 for malformed JSON or invalid LED state, 403 for unauthorized clients, and 404 for unsupported paths or methods. Authorization takes priority for unauthorized clients.

## Shared module interfaces

Agree on these interfaces before integrating. Keep the hardware state authoritative on the ESP32.

| Owner | Function | Contract |
| --- | --- | --- |
| Member 1 | `set_led(state)` | Accept `"on"` or `"off"`; update the LED; reject other values |
| Member 1 | `get_led_state()` | Return `"on"` or `"off"` |
| Member 1 | `calibrate_touch()` | Establish the untouched baseline |
| Member 1 | `update_touch()` | Take one sample, update detection/counter state, and return promptly |
| Member 1 | `get_touch_count()` | Return the count since startup |
| Member 2 | `start_ap()` | Configure/start the access point and return its interface |
| Member 2 | `get_clients()` | Return the current connected devices with MAC, IP, and allowed fields |
| Member 2 | `resolve_mac(ip)` | Return the current MAC matching the peer IP, or `None` |
| Member 2 | `is_allowed(mac)` | Return whether the MAC is registered |

Member 2 owns the AP reference used by the client-information functions. Member 3 calls these functions from the server and schedules touch updates approximately every 100 ms. The dashboard uses the required HTTP endpoints above.

## Milestones

| Milestone | Member 1 | Member 2 | Member 3 |
| --- | --- | --- | --- |
| A: Independent foundations | LED module; dashboard draft | AP startup; inspect station information | Socket server serving a hello page |
| B: Connect components | Dashboard calls LED/status API | MAC lookup and allow-list | API routes and responsive server loop |
| C: Complete requirements | Real touch counting and device table | Registration and reconnect tests | Authorization, errors, logs, disconnect recovery |
| D: Validate and document | Touch-delay results | Network/access-control tests and explanations | Latency results and TCP/HTTP explanations |

Use temporary sample values only during development. Verify the final system using real hardware and station data.

## GitHub contribution workflow

1. Each member uses their own GitHub account and Git author identity.
2. Clone the repository and create the appropriate branch:
   - Member 1: `feature/hardware-dashboard`
   - Member 2: `feature/network-access`
   - Member 3: `feature/http-server`
3. Write and test a small, meaningful change.
4. Update the relevant notes or README with what changed, how it was tested, and the result.
5. Commit and push the branch, then open a pull request.
6. Another member reviews the change before it is merged.
7. Pull the latest shared changes before beginning the next task.

Each member writes the README explanation for their own section. Member 3 coordinates assembly of the final README and design/results PDF; all members review them. Commit history should record real contributions rather than attributing one person's work to another.

## Shared integration and demo checks

- Both phones and the laptop join the WPA2 network and receive addresses through DHCP.
- Dashboard loads from `http://192.168.4.1/` without internet access.
- ON/OFF actions change the physical LED and appear on the other phone.
- Each separate touch adds exactly one, with visible updates within two seconds.
- Device list correctly shows MAC, IP, and allowed state.
- Unregistered devices receive 403 for both the page and API; unresolved MACs are denied.
- Register the TA's phone during a rehearsal and verify access afterwards.
- Valid API calls return 200; malformed JSON/invalid states return 400; unsupported paths/methods return 404 for allowed clients.
- Disconnect a client mid-request and confirm other clients and touch sampling continue.
- Power-cycle the board and verify automatic startup.
- Preserve raw performance measurements and report actual averages and comparisons.
- Rehearse the grading checklist with the board, two phones, and laptop together.
- Every member explains the complete request flow and can point to their own code and commits.
