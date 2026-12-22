# ESP32 Controller - draft design and results report

**Draft: final hardware tests and performance measurements are pending.**

Team number: pending. Members: Omar, Eyad, Ziad Sousa. Confirm complete
submission names and student IDs before final PDF export.

## Design

The ESP32 hosts WPA2 Wi-Fi and DHCP at 192.168.4.1. Phones use an offline
HTML/CSS/JavaScript dashboard stored on the board. Live station MAC/IP pairs
map each requesting TCP peer IP to a registration entry. Unknown, ambiguous
or unregistered identities receive HTTP 403 before route dispatch.

The socket server uses non-blocking polling, bounded input/deadlines, partial
reads/writes and streamed files. One HTTP request is served per connection.
The main loop samples GPIO 4 about every 100 ms while serving clients.
Hysteresis/debounce prevent repeated counts from a held touch. Status polling
occurs 500 ms after completion; device polling every 3 s. GPIO 2 is LED output.

The JSON API supplies status, LED commands and the device list. Codes: 200
success, 400 invalid LED request, 403 denied client, 404 unsupported route/method.
Serial logs contain the decision, IP, MAC, path and status. See README for the
API table, design limits, deployment and registration procedure.

MAC identification has limitations: addresses can be copied, private addresses
can change, and an interface identity is not a person. WPA2 remains enabled;
missing/invalid registration data denies service access.

## Evidence so far

- Physical GPIO 4: 10 separate touches produced 10 counts without held repeats.
  Data: `results/touch-count.csv`.
- Browser layout emulation passed at 320/360/390/430 px; not a physical phone
  test. Data: `results/phone-layout.csv`.
- Single-phone WPA2/DHCP, live station mapping and allow-list checks passed.
- Host regressions simulate devices/sockets; they are not final ESP32 evidence.
  See `tests/test_firmware.py`.
- Combined live laptop checks: 20 API/TCP and seven access/restoration checks
  passed; partial requests, timeout, disconnection and concurrency were covered.
  See `docs/live-tests.md` for limits and operator-reported phone observations.
  Three stations were seen, only two allowed; resolve this before the demo.

## Performance results - pending

Status latency: collect 10 valid phone samples at 1 m and 10 at the room end
using `/latency.html`. Record actual distance, phone, conditions, both means,
absolute/percentage difference and preserve the CSV.

Touch delay: film wire and phone together for 10 touches. For each, compute
`(display_frame - touch_frame) * 1000 / fps`. Report the mean and compare with
500 ms polling plus sampling/network time. Record frame rate and frame-selection
uncertainty. Preserve frame references and the raw data.

No numerical performance claim is made before measurements exist. Replace
this section with actual summaries before final export.

## Final validation - pending

Complete `docs/demo-checklist.md`; record firmware commit and test devices;
summarize observed pass/fail results. All members rehearse and explain the full
system in the oral defense. Export the completed report as PDF for submission.
