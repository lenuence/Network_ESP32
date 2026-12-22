# ESP32 Network Controller

Offline mobile dashboard served by the ESP32: LED control, touch counter,
device monitoring and MAC-based access control.

## Team

| Member | Work |
| --- | --- |
| Omar (`lenuence`) | Hardware, touch counter and dashboard |
| Eyad (`eyadsamer1`) | Wi-Fi, device mapping and allow-list |
| Ziad Sousa (`zizocantcode`) | TCP server, HTTP API and startup |

Configured team/network: **16 / CN-Team16**. Confirm this matches the assigned team number on CMS.

## Setup

You need an original ESP32-WROOM-32, USB data cable, GPIO 4 jumper wire,
MicroPython **1.29.0 or newer**, Thonny, two phones and a laptop with curl.

1. Clone the repository, or update your clean checkout:
   ```powershell
   git switch main
   git pull --ff-only origin main
   ```
2. Connect the board. Select MicroPython (ESP32) and its USB port in Thonny.
   Press Stop; check `import os; print(os.uname())` in the Shell.
3. On the computer, copy `firmware/ap_config.example.json` to
   `firmware/ap_config.json`. Use `CN-Team16` (or correct it if CMS assigns another number)
   and the placeholder password with 8-63 ASCII characters.
4. Copy `firmware/allowed_macs.example.json` to `firmware/allowed_macs.json`.
   Enter the actual network-specific Wi-Fi MACs of both phones **and the laptop**:
   ```json
   ["02:00:00:00:00:01", "02:00:00:00:00:02"]
   ```
   These addresses are examples. Use fixed/private Wi-Fi address on iPhone or
   device MAC on Android so the registration remains stable for this network.
5. In Thonny, View > Files: upload the following from the computer's `firmware`
   folder to the **device root**, without a surrounding `firmware` directory:
   ```text
   /hardware.py
   /wifi_ap.py
   /access_control.py
   /http_server.py
   /routes.py
   /main.py
   /ap_config.json
   /allowed_macs.json
   /www/index.html
   /www/style.css
   /www/app.js
   /www/latency.html
   ```
   Create/upload `www` as a directory. Alternatively use File > Save as >
   MicroPython device for each file, preserving these paths. Experimental
   `test.py`, `touch_test.py` and example files are not needed on the device.
6. Connect the jumper wire to GPIO 4, leaving its free end clear. Leave it
   untouched and reset the board. `main.py` calibrates touch and starts the AP
   and server. The console should print `Dashboard: http://192.168.4.1/`.
7. Join the configured network, stay connected when warned of no internet,
   then open **http://192.168.4.1/**. No external network is needed.
8. Complete [live verification](docs/demo-checklist.md) before submission.

The two real JSON files are ignored by Git. Keep a local backup. GPIO 2 is the
built-in LED; GPIO 4 is touch. Keep the free wire clear of other pins.

### Register a new device

An unregistered device may join WPA2 Wi-Fi but gets HTTP 403. Read its MAC from
the 403 page, add it to the computer copy of `allowed_macs.json`, stop the
program in Thonny, and upload the revised list to the device root. Reset with
the wire untouched and reload the page. A restart resets the touch counter.
Rehearse this procedure for the TA's phone.

If the MAC cannot be resolved, reconnect and inspect `wifi_ap.get_clients()`
after starting the AP. Never admit an unresolved identity. A wrong registration
or invalid/missing JSON list denies access. For missing config/page errors,
check filenames and root/`www` paths. If the phone leaves the offline network,
check mobile-data/VPN routing and use HTTP rather than HTTPS.

## Layer design

### Wi-Fi, IP and DHCP

`wifi_ap.py` starts WPA2 with four station slots (two phones, laptop, TA phone).
The ESP32 uses `192.168.4.1/24`; its AP DHCP service assigns client addresses.
Live station MAC/IP pairs resolve each requesting IP. Unknown or ambiguous
mappings are denied. WPA2 network admission and HTTP authorization are separate.

### TCP and hardware scheduling

`http_server.py` uses MicroPython sockets and non-blocking `select.poll()` on
port 80. Six TCP connections can be active; others wait in the listen backlog.
Each connection serves one request, then closes. The parser retains fragmented
headers/bodies, and writes retain unsent bytes. Files stream in 512-byte chunks.
Limits: 2048-byte headers, 256-byte bodies, 2 s reading and 3 s writing.
Duplicate Content-Length, ambiguous framing and chunked encoding are rejected.
Disconnect handling releases client resources while leaving the listener up.

`main.py` samples touch approximately every 100 ms and polls for at most 20 ms
per step. Calibration precedes serving. Touch thresholds are 70% of baseline
for press and 85% for release, with 30 ms debounce. At 100 ms sampling, a
transition normally needs a second sample. Held touches count once; the count
is in RAM and resets at restart. Hardware state is authoritative on the ESP32.

### HTTP and dashboard

`routes.py` authorizes before serving any route, asset or error. Static paths
are explicitly mapped and have content types. The dashboard polls status 500 ms
after a request finishes and devices every 3 s, without accumulating polls.
Network time adds to those intervals. Command revision tracking prevents old
status responses overwriting newer commands. Connection/403 errors are visible.

| Request | Successful reply |
| --- | --- |
| `GET /api/status` | 200, `{"led":"off","touches":0}` |
| `POST /api/led` with `{"state":"on"}` or `{"state":"off"}` | 200, resulting `led` state |
| `GET /api/clients` | 200, JSON list with `mac`, `ip`, `allowed` |

Invalid LED JSON/state returns 400. Unsupported paths/methods return 404.
Unauthorized or unresolved clients receive 403 before dispatch. The 403 page
shows their MAC when known. Logs include ALLOW/DENY, IP, MAC, path and status;
transport failures may add a reason. Responses carry length, type and close.

### MAC access control

`access_control.py` normalizes addresses and loads the registration JSON.
Invalid/missing lists deny everyone. Only a unique live IP-to-registered-MAC
mapping grants service access. Limitations:

1. MAC addresses can be copied; they are not strong proof of identity.
2. Private addresses may change and invalidate registrations.
3. An address identifies an interface, not a person.

## Evidence and performance

- [Physical accuracy data](results/touch-count.csv): 10 touches = 10 counts,
  without repeats during holds.
- [Phone layout emulation](results/phone-layout.csv): 320/360/390/430 px passed.
- [Section 1 notes](docs/section1.md): dashboard checks used a local USB bridge
  and fixture device rows, not final Wi-Fi integration.
- [Network notes](docs/network-access.md): single-phone WPA2/DHCP, station
  mapping and allow-list checks passed.
- [Combined live checks](docs/live-tests.md): 20 laptop API/TCP checks and seven
  access-control/restoration checks passed on the ESP32. Phone measurements are now recorded below. An extra unregistered station is intentionally left denied.

Run the host regression suite from the repository root with Python 3:
```powershell
python -m unittest discover -s tests -v
```
It simulates hardware/network data and sockets. It does not establish actual
MicroPython compatibility, Wi-Fi performance or physical timing.
The submission-preparation run passed 14 firmware tests and four measurement-calculator
tests, Python compilation and
dashboard JavaScript syntax checks. GitHub Actions repeats these software checks.

Phone latency is recorded in [the results note](docs/latency-results.md):
**105.95 ms** at 1 metre and **109.05 ms** at the room end (10 replies each),
a difference of **3.10 ms / 2.93%**. The CSV was transcribed from the operator's
photo. Ten filmed direct-GPIO-4 contact estimates averaged **528.83 ms**
(about **529 ms**, range **348-918 ms**), approximately **29 ms above** the
500 ms polling interval. The thumb partly obscures contact, so allow roughly
0.1 s selection sensitivity. See [touch measurement method and frames](docs/touch-delay-results.md)
and [both metric summaries](docs/performance-results.md).

| Metric | Measurement | Report |
| --- | --- | --- |
| Status round-trip time | Registered phone: `/latency.html`, 10 valid replies at 1 m and 10 at the room end; save CSV before closing | Both averages, conditions/distance and near/far comparison |
| Touch-to-phone delay | Film the wire and phone together for 10 touches; use [frame timing](docs/touch-delay.md) | Average and comparison with 500 ms polling plus sampling/network overhead |

Save actual latency output as `results/status-latency.csv`. Fill the header-only
`results/touch-delay.template.csv` with measured frame numbers and save as
`results/touch-delay.csv`. Accuracy data is not touch-delay data. Both measured datasets and comparisons
are now recorded; `python tools/summarize_results.py` recalculates the summaries.

## Before submission

Complete the remaining [rehearsal and administration checks](docs/demo-checklist.md).
Both performance datasets and comparisons are included in the
[design/results report](docs/design-report.md) and [PDF](docs/design-report.pdf).
The touch results use visible direct pin contact and video timestamps, with
uncertainty explicitly stated. Confirm the team form and TA appointment on CMS.
Regenerate the PDF with `python tools/export_report.py` after installing `reportlab`.
All three members must understand the complete design and their own commits.
Contributions should be real; equal commit counts alone do not prove equal work.

## Submission package

See [submission status](docs/submission-status.md) for the exact completed and
missing items. Build the public source archive from a committed revision with
`python tools/package_submission.py`. Private Wi-Fi settings and registrations
are omitted; keep the two real JSON files on the board and in your local backup.
