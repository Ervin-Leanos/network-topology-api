
import ipaddress
import json
from pathlib import Path

NEIGHBOR_FILE = Path("/app/data/neighbors.json")


def load_mac_addresses() -> dict:
    """
    Load IP-to-MAC mappings from the host's
    read-only neighbor table snapshot.
    """

    if not NEIGHBOR_FILE.is_file():
        return {}

    try:
        with NEIGHBOR_FILE.open("r") as file:
            neighbors = json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}

    mac_addresses = {}

    for neighbor in neighbors:
        ip = neighbor.get("dst")
        mac = neighbor.get("lladdr")
        state = neighbor.get("state", [])

        if not ip or not mac:
            continue

        if "FAILED" in state or "INCOMPLETE" in state:
            continue

        try:
            ipaddress.IPv4Address(ip)
        except ValueError:
            continue

        mac_addresses[ip] = mac.lower()

    return mac_addresses
