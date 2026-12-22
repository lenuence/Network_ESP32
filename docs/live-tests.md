# Combined firmware: live checks

Actual ESP32, MicroPython 1.29.0, CN-Team16, port 80. The firmware deployed for
these checks corresponds to main at f0f2b53; local registration/configuration
files are excluded from Git. Raw automated results:
`results/live-api.json` and `results/live-access-control.json`.

## Automated from the laptop

- 20 API/TCP checks passed: status/client JSON, LED API commands, four dashboard
  assets, four invalid-body cases, unknown route/method, fragmented request,
  invalid framing/size, interrupted connection, stalled-client timeout,
  concurrent connections and restoration of the initial LED state.
- Concurrency means three laptop worker connections and 15 successful status
  requests. It is not proof of three independent Wi-Fi stations being served.
- 43 serial request lines had ALLOW, IP, MAC, path and status fields.
- Temporarily removed only the laptop from the on-board allow-list. Dashboard,
  app.js, status API, clients API, LED POST and an unknown path all returned
  403 and showed the requesting laptop's MAC. Restored the original list byte
  for byte; registered access returned 200 again. Seven access-control checks
  passed including restoration. No unregistered-phone observation is claimed.
- Firmware startup was observed after restart. A physical power-cycle rehearsal
  remains pending. The server was left running and the laptop's previous Wi-Fi
  connection restored after the checks.

The first fragmented-request test used the wrong Content-Length in the test
script. Correcting it produced 200; no firmware change was needed.

## User-reported physical/phone checks

The operator reported that LED ON/OFF worked physically and on the phone;
five touches counted once each, including a held touch; both phones synchronized
LED and count; laptop status matched the phones; and the client list matched.
These are operator reports, not automated visual observations or filmed timing.

The later automated client-list snapshot showed **three stations, two allowed**.
The operator chose to leave the extra phone unregistered. It remains denied;
no address was added automatically. The complete demo still needs two
registered phones and the laptop present together.

## Still pending

- Rehearse two registered phones and the laptop together; leave the extra phone denied.
- Demonstrate 403 and registration on an actual unregistered phone (TA rehearsal).
- Unresolved-identity denial has host coverage, not a separate live identity test.
- Physical power-cycle/reconnection rehearsal, final PDF/results and CMS checks.

Re-run laptop checks while connected to CN-Team16 with:
`python tools/live_api_check.py`. It briefly changes the LED and restores the
original logical state. It does not change registrations or switch Wi-Fi.

## Performance measurements added

Ten near and ten room-end phone replies averaged 105.95 and 109.05 ms.
Ten filmed direct-GPIO-4 visual contact estimates averaged about 529 ms
(range 348-918 ms). Contact partly obscured; actual video timestamps used.
See docs/latency-results.md and docs/touch-delay-results.md for sources/methods.
