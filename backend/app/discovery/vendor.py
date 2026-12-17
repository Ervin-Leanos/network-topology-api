
import json
from pathlib import Path

VENDOR_FILE = Path("/app/data/vendors.json")


def load_vendors() -> dict:
    """Load MAC prefix-to-manufacturer mappings."""

    if not VENDOR_FILE.is_file():
        return {}

    try:
        with VENDOR_FILE.open("r") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}


def identify_vendor(mac_address: str | None, vendors: dict) -> str | None:
    """Identify a manufacturer using the MAC's first three bytes."""

    if not mac_address:
        return None

    normalized = mac_address.lower().replace(":", "").replace("-", "")

    if len(normalized) != 12:
        return None

    try:
        first_byte = int(normalized[:2], 16)
        int(normalized, 16)
    except ValueError:
        return None

    # Locally administered MACs may be randomized or virtual.
    if first_byte & 0x02:
        return None

    prefix = normalized[:6]

    return vendors.get(prefix)
