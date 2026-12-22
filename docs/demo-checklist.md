# Live verification

Completed laptop checks are marked below; details and operator-reported phone
observations are in `docs/live-tests.md`. Record firmware commit, devices and
observations for the remaining checks; do not infer results from code review.

- [ ] Assigned `CN-TeamNN`, WPA2, DHCP: two phones and laptop together.
- [x] Dashboard/assets served by the ESP32; phone operation reported by operator.
- [x] Physical LED and two-phone ON/OFF synchronization: operator reported pass.
- [ ] Ten separate touches each add one; held touches do not repeat.
- [x] Two-phone touch updates within about 2 seconds: operator reported pass, not filmed.
- [x] Client table/API checked; extra unregistered phone intentionally left denied.
- [x] Registered laptop: three API endpoints return 200 and correct JSON.
- [x] Invalid JSON and unknown LED state return 400.
- [x] Unknown path and unsupported method return 404 for registered client.
- [ ] Unregistered phone: page, assets and API return 403; page shows its MAC.
- [ ] Unknown/unresolved identity denied.
- [ ] Register a new phone using README steps and verify access.
- [x] Disconnect mid-request: server continues handling laptop requests.
- [ ] Observe touch sampling and both phones during a client disconnection.
- [ ] Power-cycle: automatic startup, untouched calibration and count reset.
- [ ] Reconnect devices with fixed MAC settings; registration still works.
- [ ] Logs include ALLOW/DENY, IP, MAC, path and status.
- [x] 10 near + 10 far phone latency samples and means/comparison recorded.
- [x] 10 filmed direct-pin visual touch estimates and mean/polling comparison recorded; uncertainty documented.

## Laptop API checks

Register the laptop first. Run these in PowerShell. Body files avoid shell
quote differences. Expected statuses: 200, 200, 200, 200, 400, 400, 404, 404.

```powershell
curl.exe -i http://192.168.4.1/api/status
curl.exe -i http://192.168.4.1/api/clients
Set-Content -LiteralPath "$env:TEMP/esp32-led-on.json" -Value '{"state":"on"}' -Encoding ascii
Set-Content -LiteralPath "$env:TEMP/esp32-led-off.json" -Value '{"state":"off"}' -Encoding ascii
Set-Content -LiteralPath "$env:TEMP/esp32-led-bad.json" -Value '{"state":"invalid"}' -Encoding ascii
curl.exe -i -H "Content-Type: application/json" --data-binary "@$env:TEMP/esp32-led-on.json" http://192.168.4.1/api/led
curl.exe -i -H "Content-Type: application/json" --data-binary "@$env:TEMP/esp32-led-off.json" http://192.168.4.1/api/led
curl.exe -i -H "Content-Type: application/json" --data-binary "@$env:TEMP/esp32-led-bad.json" http://192.168.4.1/api/led
curl.exe -i -H "Content-Type: application/json" --data-binary hello http://192.168.4.1/api/led
curl.exe -i http://192.168.4.1/nothing-here
curl.exe -i -X DELETE http://192.168.4.1/api/status
```

Repeat page/API access on an unregistered device; expect 403.
Using `nc 192.168.4.1 80`, type `GET /`, then Ctrl+C before finishing headers.
Verify a different client's dashboard still responds afterwards.

## Submission administration

- [ ] Team form submitted; complete names/team number confirmed.
- [ ] TA appointment booked via CMS; all three attend.
- [x] README and PDF contain both metrics, comparisons and measurement limitations.
- [ ] TA has repository URL; final code on `main`.
- [ ] Board, USB cable, wire, two phones and curl laptop ready beforehand.
- [ ] All three can explain the full request flow and their own implementation.
