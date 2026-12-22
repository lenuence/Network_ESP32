# Network and access control

- WPA2 AP and automatic phone IP assignment passed using CN-TeamTEST.
- Live device list shows the phone's MAC, IP and allowed status.
- Registered MAC allowed; unknown, missing and invalid MACs denied.
- Eyad verified live IP lookup: registered phone matched; unknown and missing IPs returned None.
- Ten host-side checks passed using simulated stations: normalization, list loading, fail-closed behavior, IP lookup, ambiguity and inactive AP. Live laptop HTTP 403 checks passed; phone-registration and final multi-device rehearsal remain.
- Deployed SSID: CN-Team16; confirm assigned team number on CMS.

Setup: copy allowed_macs.example.json to allowed_macs.json, add registered MACs, and upload it with access_control.py to the board root. Reload after edits with access_control.reload_allowlist().

Server: call start_ap(ssid, password), get_clients(), resolve_mac(peer_ip), then access_control.is_allowed(mac). Deny unresolved clients.

MAC limits: addresses can be copied, private addresses can change, and a MAC identifies an interface rather than a person. Keep WPA2 enabled; the allow-list adds a separate service-access check.
