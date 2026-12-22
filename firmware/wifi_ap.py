import network
import access_control

_ap = None


def start_ap(ssid, password):
    global _ap

    if not 8 <= len(password.encode("utf-8")) <= 63:
        raise ValueError("Password must be 8 to 63 bytes long")

    ap = network.WLAN(network.WLAN.IF_AP)
    ap.active(False)

    ap.config(
        ssid=ssid,
        key=password,
        security=network.WLAN.SEC_WPA2,
        max_clients=4
    )

    ap.active(True)
    ap.ifconfig((
        "192.168.4.1",
        "255.255.255.0",
        "192.168.4.1",
        "192.168.4.1"
    ))

    _ap = ap
    access_control.reload_allowlist()

    print("Wi-Fi network:", ap.config("ssid"))
    print("ESP32 IP:", ap.ifconfig()[0])
    return ap


def get_clients():
    if _ap is None or not _ap.active():
        return []

    clients = []

    for raw_mac, ip in _ap.status("stations"):
        mac = access_control.normalize_mac(raw_mac)

        if mac is not None:
            clients.append({
                "mac": mac,
                "ip": ip or "",
                "allowed": access_control.is_allowed(mac)
            })

    return clients


def resolve_mac(ip):
    if not isinstance(ip, str) or not ip:
        return None

    matches = {
        client["mac"]
        for client in get_clients()
        if client["ip"] == ip
    }

    if len(matches) == 1:
        return matches.pop()

    return None


if __name__ == "__main__":
    password = input("Enter a test Wi-Fi password (8-63 characters): ")
    ap = start_ap("CN-TeamTEST", password)
