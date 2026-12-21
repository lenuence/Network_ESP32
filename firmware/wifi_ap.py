import network


def start_ap(ssid, password):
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

    print("Wi-Fi network:", ap.config("ssid"))
    print("ESP32 IP:", ap.ifconfig()[0])
    print("Access point active:", ap.active())

    return ap


if __name__ == "__main__":
    password = input("Enter a test Wi-Fi password (8-63 characters): ")
    ap = start_ap("CN-TeamTEST", password)
