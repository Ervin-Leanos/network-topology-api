import re

PATTERNS = {
    "server": [
        r"(^|[-_])(server|proxmox|pve|nas)([-_]|$)",
        r"^ubuntu-docker$",
    ],
    "computer": [
        r"(^|[-_])(desktop|laptop|macbook|imac|workstation)([-_]|$)",
    ],
    "printer": [
        r"(^|[-_])(printer|laserjet|deskjet)([-_]|$)",
    ],
    "network_device": [
        r"(^|[-_])(router|gateway|switch|accesspoint|access-point)([-_]|$)",
    ],
    "smart_light": [
        r"(^|[-_])(hue-bridge|huebridge|smartbulb|smart-bulb)([-_]|$)",
    ],
    "smart_tv": [
        r"(^|[-_])(smarttv|smart-tv|androidtv|android-tv)([-_]|$)",
    ],
}


def classify_device(
    hostname: str | None,
    manufacturer: str | None = None
) -> dict:
    """Classify a device using hostname evidence."""

    name = (hostname or "").lower().rstrip(".").split(".")[0]

    for device_type, patterns in PATTERNS.items():
        if any(re.search(pattern, name) for pattern in patterns):
            return {
                "device_type": device_type,
                "classification_source": "hostname_heuristic",
                "classification_confidence": "low"
            }

    return {
        "device_type": "unknown",
        "classification_source": "insufficient_evidence",
        "classification_confidence": "unknown"
    }
