import json

_allowed_macs = set()


def normalize_mac(mac):
    if isinstance(mac, bytes):
        if len(mac) != 6:
            return None
        return ":".join("%02x" % byte for byte in mac)

    if not isinstance(mac, str):
        return None

    parts = mac.strip().lower().replace("-", ":").split(":")

    if len(parts) != 6:
        return None

    for part in parts:
        if len(part) != 2:
            return None
        if any(char not in "0123456789abcdef" for char in part):
            return None

    return ":".join(parts)


def reload_allowlist(path="allowed_macs.json"):
    global _allowed_macs
    _allowed_macs = set()

    try:
        with open(path) as file:
            entries = json.load(file)

        if not isinstance(entries, list):
            raise ValueError("Allow-list must be a JSON list")

        validated = set()

        for entry in entries:
            mac = normalize_mac(entry)
            if mac is None:
                raise ValueError("Invalid MAC address in allow-list")
            validated.add(mac)

        _allowed_macs = validated

    except (OSError, ValueError) as error:
        print("Allow-list not loaded:", error)

    return len(_allowed_macs)


def is_allowed(mac):
    normalized = normalize_mac(mac)
    return normalized is not None and normalized in _allowed_macs