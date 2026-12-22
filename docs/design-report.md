# Team 16 - ESP32 Controller

Design and verification report. Configured network: CN-Team16.

Both required performance metrics are reported below. Touch timing uses visual
contact estimates with explicitly stated uncertainty.

Members: Omar (lenuence), Eyad (eyadsamer1), Ziad Sousa (zizocantcode).
Repository: https://github.com/lenuence/Network_ESP32

## System and responsibilities

One original ESP32-WROOM-32 serves an offline phone dashboard. GPIO 2 drives
the LED; a wire on GPIO 4 is the touch pad. MicroPython 1.29.0 provides the
station MAC/IP information used for authorization. Omar implemented hardware
and dashboard, Eyad implemented networking and registration, and Ziad implemented
the socket server, routes and main loop. Their commits remain in GitHub history.

## Wi-Fi, WPA2, IP and DHCP

The ESP32 creates CN-Team16 using WPA2 and a private password. Four station
slots accommodate two phones, a laptop and the TA phone. The AP interface is
192.168.4.1/24; its DHCP service supplies client addresses. Devices do not need
internet or a university network. The dashboard is http://192.168.4.1/.

Live station information maps each TCP peer IP to a MAC address. A missing or
ambiguous mapping is refused. Network membership alone does not grant HTTP
access: an unregistered device can join Wi-Fi and read a 403 registration page.

## TCP server and scheduling

The server is written with MicroPython sockets and select.poll on port 80,
without a web-server framework. Non-blocking polling keeps a slow client from
holding up other clients. Six TCP connections may be active; further connections
wait in the listen backlog. Each connection serves one request, then closes.

The parser retains headers/bodies across reads. Limits are 2048 header bytes,
256 body bytes, two seconds reading and three seconds writing. Duplicate
Content-Length, oversized bodies and chunked transfer encoding are rejected.
Unsent response bytes are retained for partial writes. Static files stream in
512-byte chunks to avoid loading all assets into memory. Disconnects close the
individual connection while the listener remains available.

The main loop samples GPIO 4 about every 100 ms and waits at most 20 ms per
poll call. Startup calibration uses 20 untouched readings and their median.
A press falls below 70% of baseline; release rises to 85%. Hysteresis and 30 ms
debounce suppress noise and repeats. At 100 ms sampling, confirmation normally
needs a second sample. The count is in RAM and resets on board restart.

## HTTP and JSON API

GET /api/status returns 200 with led (on/off) and integer touches. POST /api/led
accepts exactly a state of on or off and returns 200 with the resulting led.
GET /api/clients returns 200 with a list of mac, ip and boolean allowed fields.
The server checks registration before every route, including static assets.

Invalid JSON or LED state returns 400. Unauthorized or unresolved identities
receive 403. Unsupported paths/methods return 404 for authorized clients.
Responses carry content type, content length and Connection: close. Serial
logs include ALLOW/DENY, peer IP, MAC, path and status. Unknown identity is not
silently admitted when station lookup fails.

The HTML/CSS/JavaScript files live on the ESP32. Status polling starts 500 ms
after each completed request; device polling uses 3 seconds. These intervals
include no overlapping backlog, but network time adds to refresh delay.
Revision tracking stops an old status response overwriting a newer LED command.
The page displays connection and access errors.

## MAC access control and limitations

The registration list is a JSON array, normalized to colon-separated lowercase
MAC addresses. Only a unique live IP-to-registered-MAC mapping grants service.
Invalid/missing lists deny everyone. A 403 page shows the requesting MAC when
known, enabling registration without bypassing the check.

- MAC addresses can be copied; they are not strong proof of identity.
- Private/random addresses can change, invalidating a registration.
- An address identifies an interface, not a person.

Keep WPA2 enabled and configure stable network-specific MAC settings. An extra
unregistered phone is intentionally left denied, per the operator. The demo
still requires two registered phones and a laptop together.

## Setup and demonstration

Create ap_config.json from the example using CN-Team16 and a private password;
create allowed_macs.json containing the actual team-device Wi-Fi addresses.
Upload hardware.py, wifi_ap.py, access_control.py, http_server.py, routes.py,
main.py and both real JSON files to the device root. Upload index.html,
style.css, app.js and latency.html under /www. Both real configuration files
are excluded from the public repository and source archive.

Reset with the GPIO 4 wire untouched. main.py calibrates and starts the network
and server automatically. Join the AP, stay connected without internet, and
open http://192.168.4.1/. To add the TA phone, read its MAC from the 403 page,
add it to the saved list, stop/upload/reset, then reload. Restarting resets the
counter. README contains exact Thonny steps, API commands and troubleshooting.

## Verified results

- Physical touch accuracy: 10 separate touches produced 10 counts; holds did
  not repeat. Raw data: results/touch-count.csv. This is not touch-delay data.
- Layout emulation passed at 320/360/390/430 px; it is not a physical phone test.
  Raw data: results/phone-layout.csv.
- Single-phone WPA2/DHCP, station mapping and allow-list checks passed.
- Fourteen firmware host regressions passed using simulated hardware/sockets.
  Separate calculator tests use synthetic numbers, never project measurements.
- Twenty live laptop API/TCP checks passed: JSON, LED commands, assets, invalid
  bodies, error codes, fragmented input, malformed framing, timeouts,
  disconnect recovery and concurrent requests. Data: results/live-api.json.
- Three laptop workers completed 15 status requests. This is TCP concurrency
  on one laptop, not proof of three independent Wi-Fi stations being served.
- Six live unauthorized path/API checks returned 403 with the laptop MAC after
  temporarily unregistering it. Restoring the original list byte for byte
  restored HTTP 200: seven checks total. Data: results/live-access-control.json.
- Forty-three serial request lines contained the required ALLOW/IP/MAC/path/status
  fields. Restart startup was observed. Physical unplug/replug remains pending.
- The operator reported physical LED control, five touches including a held
  touch, two-phone synchronization, matching laptop counts and device listing.
  These are operator reports, not automated visual observations or filmed timing.

See docs/live-tests.md for test scope. A later snapshot had three stations but
two allowed; the extra phone is intentionally left unregistered. Final demo
rehearsal must still have the required two registered phones plus laptop.

## Performance evaluation

Phone status latency: ten successful samples at 1 metre averaged 105.95 ms;
ten at the far end of the room averaged 109.05 ms. The far-end mean was
3.10 ms (2.93%) higher in this run. All 20 visible attempts succeeded. Values
were transcribed from the operator's photo; the operator confirmed the two
positions. Exact far distance, phone model and measurement time were not
supplied. CSV and photo: results/status-latency.csv and status-latency-source.png.
The page measures fetch through receipt of the response body. These samples
do not isolate distance as the cause of the small observed difference.

Filmed touch delay: ten direct GPIO 4 presses were paired with phone counter
changes from 20 to 30. The operator confirmed direct pin contact; the wire's
free end was not used. The visible contact-to-display estimates averaged
528.83 ms (approximately 529 ms), ranging from 348.33 to 918.33 ms. The ten
estimates, in order, were 918.3, 411.7, 348.3, 380.0, 570.0, 601.7, 443.3,
570.0, 633.3 and 411.7 ms. All ten visual estimates were below 2 seconds.

The mean was 28.83 ms above the configured 500 ms polling interval. Poll phase
allows individual delays below 500 ms; sampling/debounce, HTTP round trips and
rendering also contribute. The experiment does not isolate those components.
The dashboard waits 500 ms after completion, so request time also affects cadence.

Timing used actual presentation timestamps: delay = (display PTS - contact PTS)
* 1000. The WhatsApp file contains 948 frames over 31.603 seconds, about 30 fps
on average, with gaps of 19/600 or 38/600 seconds. The selected camera setting
of 60 fps cannot be used to time this received file. All zero-based selected
frame indices and timestamps are preserved in results/touch-delay.csv and
results/touch-video-frames.csv; the source video and hash are included.

A thumb partly hides exact electrical contact. Manual apparent-contact frames
are visual estimates; shifting a contact selection by roughly three frames
changes a delay by about 0.1 seconds. This is a sensitivity guide, not a
calibrated confidence interval. A screen transition also lies between the
previous and first changed frame, approximately 32-63 ms apart. Arithmetic
precision is not equivalent to millisecond measurement accuracy. A stationary
board and visible wire-end contact in the original camera file would improve
precision and follow the wire-end protocol more closely.

See docs/touch-delay-results.md, the ten four-panel evidence sheets under
results/touch-evidence, and docs/performance-results.md for reproducible details.
The calculator supports variable-frame-rate timestamps and has regression tests
that distinguish them from constant-fps frame arithmetic.

## Remaining rehearsal and administration

Rehearse with two registered phones and laptop, including actual phone
registration, a physical power cycle/reconnection, and touch responsiveness
while another client disconnects. Confirm assigned team number, team form and
TA appointment through CMS. All members must attend and explain the complete
request flow and their own code. No CMS submission or booking is claimed.
