# Network and access control

- WPA2 AP and automatic phone IP assignment passed using CN-TeamTEST.
- Live device list shows the phone's MAC, IP and allowed status.
- Registered MAC allowed; unknown, missing and invalid MACs denied.
- IP lookup implemented; lookup checks, multi-client and HTTP 403 integration tests pending.
- Replace the temporary SSID when the team number is assigned.

Setup: copy allowed_macs.example.json to allowed_macs.json, add registered MACs, and upload it with access_control.py to the board root. Reload after edits with access_control.reload_allowlist().

Server: call start_ap(ssid, password), get_clients(), resolve_mac(peer_ip), then access_control.is_allowed(mac). Deny unresolved clients.
